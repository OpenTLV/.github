"""Exercise the standalone release notes command against a pinned Git checkout."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml

from scripts.release_notes import SEMVER, release_notes


BASE = "https://github.com/OpenTLV/consumer"
SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "release_notes.py"


class ReleaseNotesTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.changelog = self.root / "CHANGELOG.md"
        self.output = self.root / "notes.md"

        environment = patch.dict(os.environ, {"GITHUB_REPOSITORY": "OpenTLV/consumer",
                                              "GITHUB_SERVER_URL": "https://github.com"})
        environment.start()
        self.addCleanup(environment.stop)

    def changelog_text(self, body, version="1.2.3", *, older=None, base=BASE):
        history = f"## [{version}] - 2024-02-29\n\n{body}"
        footer = f"[Unreleased]: {base}/compare/v{version}...HEAD\n"
        if older:
            history += f"\n## [{older}] - 2024-01-12\n\n- Earlier release.\n"
            footer += f"[{version}]: {base}/compare/v{older}...v{version}\n"
            footer += f"[{older}]: {base}/releases/tag/v{older}\n"
        else:
            footer += f"[{version}]: {base}/releases/tag/v{version}\n"
        return f"# Changelog\n\n## [Unreleased]\n\n{history}\n{footer}"

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-C", str(self.root), *args], text=True,
        ).strip()

    def commit(self):
        self.git("init", "--quiet")
        self.git("add", ".")
        self.git("-c", "user.name=Tester", "-c", "user.email=tester@example.org",
                 "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "candidate")
        return self.git("rev-parse", "HEAD")

    def test_full_versions(self):
        for version in ("0.0.0", "1.2.99999", "10.0.0-1",
                        "1.0.0-0.01alpha.-+2024.007", "1.2.3+build-with-hyphens"):
            with self.subTest(version=version):
                self.assertIsNotNone(SEMVER.fullmatch(version))
        for version in ("01.2.3", "1.2.03", "1.2", "v1.2.3", " 1.2.3",
                        "1.2.3-a.02", "1.0.0+", "1.0.0-a+", "1.2.3-",
                        "1.2.3-a_b", "١.2.3", "1.2.3+build..2", "1.2.3\n"):
            with self.subTest(version=version):
                self.assertIsNone(SEMVER.fullmatch(version))

    def test_unreleased_must_be_first_unique_and_empty(self):
        valid = self.changelog_text("- Notes.\n", older="1.2.2")
        heading = "## [Unreleased]"
        for wrong in ("", "## Introduction\n\n" + heading, heading + "\n- Pending.",
                      heading + "\n### Added", heading + "\n\n" + heading):
            with self.subTest(wrong=wrong):
                self.changelog.write_text(valid.replace(heading, wrong), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "Unreleased"):
                    release_notes(self.changelog, "1.2.3")
        self.changelog.write_text(valid + "\n" + heading, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate Unreleased"):
            release_notes(self.changelog, "1.2.3")

    def test_invalid_first_versioned_heading_fails_even_when_later_heading_matches(self):
        matching = "## [1.2.3] - 2024-02-29\n\n- Matching release.\n"
        for heading in ("##", "## [2.0.0] - 2024-03-01", "## 1.2.3 - 2024-02-29",
                        "## [1.2.3-rc.1] - 2024-02-29", "## [1.2.3+build] - 2024-02-29",
                        "## [1.2.3] - 2025-02-29", "## [1.2.3] - 2024-2-29"):
            with self.subTest(heading=heading):
                self.changelog.write_text(f"## [Unreleased]\n\n{heading}\n\n{matching}", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, r"expected release heading: ## \[1\.2\.3\] - YYYY-MM-DD"):
                    release_notes(self.changelog, "1.2.3")

    def test_release_history_and_footer(self):
        body = "### Added\n\n- Released.\n"
        for version in ("1.2.3", "1.2.3-rc.1", "1.2.3+build.007", "1.2.3-RC.1+Build.007"):
            for older in (None, "1.2.2"):
                with self.subTest(version=version, older=older):
                    self.changelog.write_text(self.changelog_text(body, version, older=older), encoding="utf-8")
                    self.assertEqual(release_notes(self.changelog, version), body)

    def test_incorrect_or_misplaced_version_references(self):
        valid = self.changelog_text("- Released.\n", older="1.2.2")
        prefix, footer = valid.split("[Unreleased]:")
        footer = "[Unreleased]:" + footer
        for line in footer.splitlines(keepends=True):
            for bad in (valid.replace(line, ""), valid + line, line + valid.replace(line, ""),
                        valid.replace(line, line.replace(BASE, "https://github.com/elsewhere/repo"))):
                with self.subTest(line=line, bad=bad):
                    self.changelog.write_text(bad, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "reference|link to"):
                        release_notes(self.changelog, "1.2.3")
        for bad in (footer.replace("v1.2.3...HEAD", "v1.2.2...HEAD"),
                    footer.replace("v1.2.2...v1.2.3", "v1.2.3...v1.2.2"),
                    footer.replace("releases/tag/v1.2.2", "compare/v1.2.2...HEAD"),
                    footer + "- Content after the footer.\n",
                    footer + f"[9.9.9]: {BASE}/releases/tag/v9.9.9\n"):
            with self.subTest(footer=bad):
                self.changelog.write_text(prefix + bad, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "reference|link to"):
                    release_notes(self.changelog, "1.2.3")

    def test_invalid_release_history(self):
        valid = self.changelog_text("- Released.\n", older="1.2.2")
        for bad in (valid.replace("2024-01-12", "2024-03-01"),
                    valid.replace("## [1.2.2]", "## [1.2.3]"),
                    valid.replace("## [1.2.2]", "## [01.2.2]"),
                    valid.replace("## [1.2.2]", "## [invalid]"),
                    valid.replace("## [1.2.2]", "## 1.2.2")):
            with self.subTest(bad=bad):
                self.changelog.write_text(bad, encoding="utf-8")
                with self.assertRaises(ValueError):
                    release_notes(self.changelog, "1.2.3")

    def test_setext_level_two_headings_cannot_hide_a_section(self):
        valid = self.changelog_text("- Notes.\n")
        for candidate in ("Introduction\n---\n\n" + valid,
                          "Introduction\n2. Still part of the title\n---\n\n" + valid,
                          "Introduction\non two lines\n  --\t\n\n" + valid,
                          valid.replace("## [Unreleased]", "[Unreleased]\n---"),
                          valid.replace("## [1.2.3] - 2024-02-29", "[1.2.3] - 2024-02-29\n-"),
                          valid.replace("- Notes.", "[Unreleased]\n----")):
            with self.subTest(candidate=candidate):
                self.changelog.write_text(candidate, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "Setext"):
                    release_notes(self.changelog, "1.2.3")

    def test_literal_underlines_and_thematic_breaks_are_preserved(self):
        body = ("Example.\n\n---\n\n~~~md\nTitle\n---\n~~~\n\n"
                "    Title\n    ---\n\n> Title\n> ---\n\n- Title\n  ---\n\n"
                "- Last item.\n---\n\n<!--\nTitle\n---\n-->\n")
        self.changelog.write_text(self.changelog_text(body), encoding="utf-8")
        self.assertEqual(release_notes(self.changelog, "1.2.3"), body)

    def test_footer_definitions_cannot_interrupt_a_paragraph(self):
        valid = self.changelog_text("- Notes.\n")
        for paragraph in ("Ordinary text.", "- Last item.", "> Quoted text.",
                          "Text.\n[lookalike]: https://example.org", "[lookalike]: unbalanced(",
                          "Text.\u2028\u2028More text."):
            with self.subTest(paragraph=paragraph):
                self.changelog.write_text(valid.replace("\n\n[Unreleased]:", f"\n\n{paragraph}\n[Unreleased]:"),
                                          encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "reference"):
                    release_notes(self.changelog, "1.2.3")

    def test_definitions_can_follow_a_closed_block(self):
        for body in ("A title\n=======\n", "### Added\n", "~~~\ncode\n~~~\n",
                     "Paragraph.\n\n---\n", "<!-- a block comment -->\n"):
            with self.subTest(body=body):
                candidate = self.changelog_text(body).replace("\n\n[Unreleased]:", "\n[Unreleased]:")
                self.changelog.write_text(candidate, encoding="utf-8")
                self.assertEqual(release_notes(self.changelog, "1.2.3"), body)

    def test_definition_lookalike_in_prose_stays_in_the_notes(self):
        body = "An example follows\n[guide]: https://example.org\n\nSee [guide].\n"
        self.changelog.write_text(self.changelog_text(body), encoding="utf-8")
        self.assertEqual(release_notes(self.changelog, "1.2.3"), body)

    def test_nested_version_definition_cannot_override_the_footer(self):
        for label in ("> [Unreleased]", "- [Unreleased]", "> - [Unreleased]",
                      "- Item.\n\n    [Unreleased]", "> [\n> Unreleased\n> ]"):
            with self.subTest(label=label):
                body = f"- Notes.\n\n{label}: https://example.org/wrong\n"
                self.changelog.write_text(self.changelog_text(body), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "reference"):
                    release_notes(self.changelog, "1.2.3")

    def test_preserve_markdown_and_inline_references(self):
        body = (
            "### Added\n\n- See [guide][  User   Guide ], [spec][], or [faq].\n"
            "- Leave `[code]` and \\[escaped] unchanged.\n\n"
            "~~~md\n## [2.0.0] - 2024-01-01\n[code](missing.md)\n~~~\n\n"
            "## More details\n\nRead [the website](https://example.org).\n"
        )
        definitions = (
            "[User guide]: https://example.org/guide \"Guide\"\n"
            "[spec]:\n  <https://example.org/spec>\n  'The specification'\n"
            "[faq]: https://example.org/faq\n"
        )
        self.changelog.write_text(
            "[silly]: https://unused.org\n\n" + self.changelog_text(body, "1.2.3-rc.1+build.007", older="1.0.0")
            + definitions + "[code]: ignored.md\n[escaped]: ignored.md\n",
            encoding="utf-8",
        )
        subprocess.run([sys.executable, str(SCRIPT), "--version", "1.2.3-rc.1+build.007",
                        "--changelog", str(self.changelog), "--output", str(self.output)],
                       check=True)
        self.assertEqual(self.output.read_bytes().decode(), body.replace("[  User   Guide ]", '(https://example.org/guide "Guide")')
                         .replace("[spec][]", "[spec](<https://example.org/spec> 'The specification')")
                         .replace("[faq]", "[faq](https://example.org/faq)"))

    def test_eof_notes_and_pinned_links_in_consuming_repository(self):
        (self.root / "docs").mkdir()
        self.changelog = self.root / "docs" / "history.md"
        self.changelog.write_text(self.changelog_text(
            "- Read [notes](guide(v2).md?choice=1#top \"Title\") or [this](#added).\n"
            "- See [a file][file] or ![map][img].\n"
            "- Open [the readme](</README.md>) or [the notes](<my notes.md>).\n"
            "- ``[example](keep.me) and ` [other]``\n\n"
            "[unused]: unrelated.md\n[file]: <../old notes.md> 'Notes'\n"
            "[img]: ../img/map.png\n"
        ), encoding="utf-8")
        sha = self.commit()
        with patch.dict(os.environ, {"GITHUB_REPOSITORY": "OpenTLV/consumer",
                                     "GITHUB_SERVER_URL": "https://github.com",
                                     "GITHUB_SHA": "f" * 40}):
            notes = release_notes(self.changelog, "1.2.3")
        blob = f"https://github.com/OpenTLV/consumer/blob/{sha}"
        raw = f"https://github.com/OpenTLV/consumer/raw/{sha}"
        self.assertEqual(notes, (
            f'- Read [notes]({blob}/docs/guide%28v2%29.md?choice=1#top "Title") or '
            f'[this]({blob}/docs/history.md#added).\n'
            f"- See [a file](<{blob}/old%20notes.md> 'Notes') or ![map]({raw}/img/map.png).\n"
            f"- Open [the readme](<{blob}/README.md>) or [the notes](<{blob}/docs/my%20notes.md>).\n"
            "- ``[example](keep.me) and ` [other]``\n"
        ))

    def test_repeated_labels_and_code_blocks(self):
        self.changelog.write_text(self.changelog_text(
            "Use [link].\n\n[Link]: https://first.org\n\n"
            "```md\n[link]: https://inside.code\n```\n\n"
            "[link]: https://later.org\n"
        ), encoding="utf-8")
        notes = release_notes(self.changelog, "1.2.3")
        self.assertEqual(notes.count("https://first.org"), 1)
        self.assertNotIn("https://later.org", notes)
        self.assertIn("```md\n[link]: https://inside.code\n```", notes)

    def test_indented_and_quoted_code_and_nested_list_links(self):
        body = (
            "    [code](missing.md)\n    [example][unused]\n\n"
            "> ~~~markdown\n> [ignored](missing.md)\n> ~~~\n\n"
            "- Outer item\n  - Nested item\n    See [link](docs/help.md).\n"
            "    ```\n    [sample](leave.me)\n    ```\n"
        )
        self.changelog.write_text(self.changelog_text(body, base="https://github.com/another/repo"), encoding="utf-8")
        revision = self.commit()
        self.git("remote", "add", "origin", "git@github.com:another/repo.git")
        with patch.dict(os.environ, {"GITHUB_REPOSITORY": ""}):
            self.assertEqual(release_notes(self.changelog, "1.2.3"),
                             body.replace("(docs/help.md)",
                                          f"(https://github.com/another/repo/blob/{revision}/docs/help.md)"))

    def test_section_boundaries_ignore_nested_headings_and_comments(self):
        examples = (
            "- List item\n  ## [9.0.0] - 2026-01-01\n  Continued item.\n\n"
            "<!--\n## [8.0.0] - 2026-01-01\n[example](example.md)\n-->\n\n"
            "Inline `<!--` and ``[relative](example.md)`` remain literal.\n"
        )
        self.changelog.write_text("<!--\nSPDX-License-Identifier: MIT\n-->\n\n"
                                  + self.changelog_text(examples, older="0.0.1"), encoding="utf-8")
        self.assertEqual(release_notes(self.changelog, "1.2.3"), examples)

    def test_raw_html_fails_closed_anywhere_in_changelog(self):
        for html in ("<pre>\n## [8.0.0] - 2026-01-01\n</pre>", "<div>", "</div>", "<br>",
                     "<br/>", '<a href="/README.md">Readme</a>', "Use Option<T>.",
                     "<div\n## [7.0.0] - 2026-01-01", "<pre", '<img alt="<" src="map.png">',
                     "<!DOCTYPE html>", "<?php ?>"):
            for changelog in (f"{html}\n\n" + self.changelog_text("- Notes.\n"),
                              self.changelog_text(f"- Notes.\n\n{html}\n"),
                              self.changelog_text("- Notes.\n\n## [1.0.0] - 2020-01-01\n\n"
                                                  f"{html}\n")):
                with self.subTest(changelog=changelog):
                    self.changelog.write_text(changelog, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "raw HTML is not supported"):
                        release_notes(self.changelog, "1.2.3")
        body = ("- Keep \\<b>, `<b>`, <https://example.org>, <team@example.org>,\n"
                "  <opentlv/tlv.h>, <my_tag>, <svg:rect>, a <- b and x < y as text.\n")
        self.changelog.write_text(self.changelog_text(body), encoding="utf-8")
        self.assertEqual(release_notes(self.changelog, "1.2.3"), body)

    def test_link_outside_repository_or_empty_notes(self):
        self.changelog.write_text(self.changelog_text("- Notes.\n"), encoding="utf-8")
        self.commit()
        for body, error in (("- [Up](../outside.md)\n", "leaves the candidate repository"),
                            ("[unused]: https://example.org\n", "has no notes")):
            with self.subTest(body=body):
                self.changelog.write_text(self.changelog_text(body), encoding="utf-8")
                with (patch.dict(os.environ, {"GITHUB_REPOSITORY": "OpenTLV/consumer"}),
                      self.assertRaisesRegex(ValueError, error)):
                    release_notes(self.changelog, "1.2.3")

    def test_cli_invalid_input_does_not_write_output(self):
        self.changelog.write_text("# Changelog\n\n## [Unreleased]\n"
                                  "## [2.0.0] - 2024-02-29\n\n- Wrong version.\n", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--version", "1.0.0", "--changelog",
             str(self.changelog), "--output", str(self.output)], capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        # Downstream release rehearsals assert this text.
        self.assertIn("expected release heading: ## [1.0.0] - YYYY-MM-DD", result.stderr)
        self.assertFalse(self.output.exists())

    @unittest.skipUnless(os.name == "posix", "release workflow runs on Ubuntu")
    def test_workflow_commands_stop_before_tag_creation(self):
        workflow = SCRIPT.parents[1] / ".github/workflows/release.yml"
        jobs = yaml.safe_load(workflow.read_text(encoding="utf-8"))["jobs"]
        (self.root / "scripts").mkdir()
        (self.root / "scripts/release_notes.py").write_bytes(SCRIPT.read_bytes())
        valid = self.changelog_text("- Release notes.\n")
        for job in ("prepare", "publish"):
            gate, = (s for s in jobs[job]["steps"] if "scripts/release_notes.py" in s.get("run", ""))
            # A local lightweight tag records whether the next step was reached.
            command = gate["run"] + '\ngit tag "v$VERSION"'
            cases = ((valid.replace("...HEAD", "...wrong"), "...HEAD"),
                     ("Introduction\n---\n\n" + valid, "Setext"),
                     (valid.replace("notes.\n\n[Unreleased]:", "notes.\n[Unreleased]:"), "reference"),
                     (valid, None))
            for candidate, error in cases:
                with self.subTest(job=job, error=error):
                    self.changelog.write_text(candidate, encoding="utf-8")
                    env = dict(os.environ, GITHUB_SHA=self.commit(), VERSION="1.2.3", RUNNER_TEMP=str(self.root))
                    result = subprocess.run(["bash", "-ec", command], cwd=self.root, env=env,
                                            capture_output=True, text=True)
                    if error is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(self.git("rev-parse", "v1.2.3"), env["GITHUB_SHA"])
                        self.git("tag", "-d", "v1.2.3")
                    else:
                        self.assertNotEqual(result.returncode, 0)
                        self.assertIn(error, result.stderr)
                        self.assertEqual(self.git("tag", "--list"), "")

    def test_release_workflow_gates_full_ci_and_tag_creation(self):
        workflow = SCRIPT.parents[1] / ".github/workflows/release.yml"
        jobs = yaml.safe_load(workflow.read_text(encoding="utf-8"))["jobs"]
        self.assertEqual(jobs["full-ci"]["needs"], "prepare")
        self.assertEqual(jobs["publish"]["needs"], "full-ci")
        for job in ("prepare", "publish"):
            with self.subTest(job=job):
                steps = jobs[job]["steps"]
                checkout, = (s for s in steps if s.get("uses", "").startswith("actions/checkout@"))
                gate, = (s for s in steps if "scripts/release_notes.py" in s.get("run", ""))
                self.assertLess(steps.index(checkout), steps.index(gate))
                self.assertEqual(checkout["with"]["ref"], "${{ github.sha }}")
                self.assertEqual(gate["env"]["VERSION"], "${{ inputs.version }}")
                self.assertNotIn("if", gate)
                self.assertFalse(gate.get("continue-on-error"))
                self.assertIn('test "$(git rev-parse HEAD)" = "$GITHUB_SHA"', gate["run"])
                self.assertIn('scripts/release_notes.py --changelog CHANGELOG.md --version "$VERSION"',
                              gate["run"])
                if job == "publish":
                    sign, = (s for s in steps if "scripts.publish_release" in s.get("run", ""))
                    self.assertLess(steps.index(gate), steps.index(sign))
                    self.assertNotIn("if", sign)

# Developing the community repository

This guide applies only to OpenTLV/.github. Read the shared
[contribution rules](../CONTRIBUTING.md) for branch names, commits, pull requests,
and changelogs. Other OpenTLV repositories define their own development setup.

## Setup and checks

Use Git and the CPython version in [`.python-version`](../.python-version) with
pip and venv on Ubuntu 24.04 x86-64. CI uses the same version and platform. On
Windows, use Ubuntu 24.04 in WSL 2 and run the commands in its Linux shell.
See the [dependency integrity policy](dependencies.md).
From a fresh checkout:

```sh
git clone https://github.com/OpenTLV/.github.git
cd .github
"python$(cat .python-version)" -m venv .venv
```

Activate the environment and install the locked development dependencies:

```sh
. .venv/bin/activate
python -m pip install --require-hashes --only-binary=:all: -r requirements-build.txt
python -m pip install --require-hashes --no-build-isolation --only-binary=:all: --no-binary=reuse -r requirements-dev.txt
python -m pip check
gpg --version
gpgconf --version
pre-commit install
pre-commit run --all-files
```

`pip check` reports incompatible or missing installed dependencies. If either
GnuPG command is missing from `PATH`, unittest skips the signing tests in
`PublishTests` and the hook can pass with skips. To identify them, run
`python -m unittest discover -s tests -p test_publish_release.py -v` and
look for `skipped 'requires GnuPG'`. Install GnuPG and rerun the checks for
full publisher coverage. CI requires both commands before it runs pre-commit.

Pre-commit runs Markdown lint, the community checker, regression tests, and
REUSE licensing checks. Separate REUSE and unittest runs are not required for
normal validation. To isolate a failure, run `pre-commit run reuse --all-files`
or `pre-commit run community-check-tests --all-files`.

Stage new files with `git add <path>` before the full run: Markdown lint checks
only tracked and staged files. The community checker and REUSE also scan
untracked files that Git does not ignore, and the tests always run; these hooks
ignore pre-commit's file selection. Files in ignored directories such as
`.cache/` and `.venv/` are not scanned. PyMarkdown reads `.pymarkdown`, which
disables line-length limits for tables and URLs and does not require a
top-level heading, because the PR template starts at level two.

Changes to workflows must also pass actionlint and zizmor; see
[GitHub Actions checks](actions-checks.md) for local commands. CI runs the same
pre-commit checks in `quality` and the analyzers in `workflow-analyzers`.

### Community checker

`scripts/check_community.py` requires each scanned file to be UTF-8 text
without NUL bytes, with LF line endings, no trailing whitespace, a final
newline, no conflict markers, and a size of at most 1 MiB. It also rejects
symbolic links and checks YAML/JSON syntax, issue-form options, and local
Markdown links. The regression tests in `tests/test_check_community.py` define
the exact behavior. Local checks cannot show how GitHub renders or submits
forms; verify that after deployment when needed.

Issue-form fields use the types `markdown`, `input`, `textarea`, `dropdown`,
`checkboxes`, or `upload`. Dropdown and checkbox fields need a non-empty `attributes.options`
list with unique, nonblank labels. A checkbox's optional `required` value must
be a YAML boolean. Quote dropdown choices that YAML would read as numbers or
booleans. Follow GitHub's [form schema](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-githubs-form-schema)
for all other attributes.

Links are resolved against the working tree, without network requests. The
checker covers Markdown links and images, including reference definitions,
autolinks, HTML `href` attributes, `https://github.com/OpenTLV/.github/blob/main/<path>`
URLs, contact links in `.github/ISSUE_TEMPLATE/config.yml`, and Markdown blocks
in issue forms. A fragment must match an HTML `id` or a heading anchor built by
GitHub's [section-link rules](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#section-links).
Target paths are case-sensitive, and paths that escape the checkout are
rejected. Percent-encode spaces and parentheses in paths, or wrap the
destination in angle brackets. Links in code fences and inline code are
ignored. Multiline headings, line-range fragments, and fragments on
non-Markdown files are not checked.

In Markdown, a line of equals signs directly below text is a setext heading,
not a conflict separator. Full conflicts are still detected by their opening
and closing markers.

### Binary assets

No binary asset paths or types are approved. The checker rejects common binary
extensions and any content that is not UTF-8 text, whatever the file's name or
location, including under `profile/`. It enforces a text policy and does not
detect file formats, so review text-encoded payloads as well. Keep screenshots
and other verification artifacts in the ignored `.cache/` directory. Do not add
an ignored directory to hide an asset that belongs in the repository.

If a genuine need arises, such as an organization profile image, propose the
asset and a narrow checker exception in one reviewed PR. Name each exact path
and format, and document the asset's purpose, source, redistribution rights,
and [licensing](licensing.md). The exception must verify the content rather
than the extension, keep the 1 MiB limit and the symlink and path checks, and
include positive and negative tests. Directory-wide and suffix-only exceptions
are not allowed.

### Interfaces used by other repositories

Other OpenTLV repositories import `without_fences`, `without_code_spans`,
`markdown_links`, `check_link_targets`, and `REPOSITORY_FILES` from a pinned
checkout of this repository to check their own documentation.
`SupportedHelperTests` in `tests/test_check_community.py` covers these helpers.
Keep them compatible, or migrate the consumers before they move their pins.

The release publisher's supported interface is its
[command line](releases.md#run-the-publisher-in-another-repository).
`CommandLineContractTests` and `test_command_line_reports_outcomes` in
`tests/test_publish_release.py` cover it. Release rehearsals in other OpenTLV
repositories also subclass `PublishTests` in that file. They use its `command`
helper and `publisher` import, and its `fingerprint`, `notes`, `releases`, and
`creates` attributes. They also rely on its setup: a temporary signing key,
the `work` checkout as the current directory with origin `../remote.git`, and
patched `run` and `sleep`. This fixture is not a supported interface. Keep it
compatible until those rehearsals use their own fixtures, and check them at
both the old and the new pin when they move.

### Writing documentation

Keep Markdown readable as plain text and use descriptive link text. Use
relative links within this repository. In inherited files, link to central
policies with absolute GitHub URLs so the links also work in other
repositories. Verify claims and public project links against the current
repositories, and do not announce planned capabilities as available.

Record user-visible policy and configuration changes under Unreleased in
CHANGELOG.md, following the shared [changelog rules](../CONTRIBUTING.md#changelogs).
Record deployment evidence and pending checks in the
[adoption guide](adoption.md), not in the changelog. Follow the
[licensing instructions](licensing.md).

## Tooling and updates

Every pre-commit hook runs a tool from the hash-locked development environment,
including PyMarkdown 0.9.42 for Markdown lint. Hooks install nothing and need no
network access once that environment is installed.

- Dependabot checks SHA-pinned workflow actions monthly for releases at least
  seven days old. GitHub generates Dependabot alerts only for actions referenced
  by semantic version, so these SHA pins receive no alert-driven security PRs.
  See [Dependabot cooldown](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference#cooldown)
  and [GitHub's alert coverage](https://docs.github.com/en/code-security/reference/supply-chain-security/dependency-graph-supported-package-ecosystems).
- Review online zizmor findings from pushes to `main` and weekly runs. When a
  published advisory affects a pin, verify the fixed upstream release and update
  the full SHA and its version comment promptly.
  See [zizmor's advisory check](https://docs.zizmor.sh/audits/#known-vulnerable-actions).
- Maintain direct Python pins in `requirements-dev.in` and regenerate
  `requirements-dev.txt` using the [dependency integrity policy](dependencies.md).
- Review analyzer releases monthly and when relevant security fixes appear.
  Follow the [analyzer integrity and update policy](actions-checks.md#suppressions-and-updates)
  for paired versions, artifact URLs, and hashes.
- During monthly tooling review, check the scheduled `Community quality` runs
  for lockfile drift warnings before deciding whether to regenerate the lock.

The full Python development graph is pinned and hash-checked, including
transitive dependencies. The analyzer and lock-generator wheel requirements are
separate hash-checked files. The [dependency integrity policy](dependencies.md)
describes regeneration, supported environments, and the remaining bootstrap
limitations. Run the documented checks after updates.

Scheduled updates do not enable the dependency graph, Dependabot alerts, or
security updates. Maintainers configure these settings separately; follow the
[adoption guide](adoption.md).

## Workspace integration

This directory is a standalone Git repository, even when opened in a multi-root
workspace beside other OpenTLV projects. Run setup and checks from this directory
with its own `.venv`; install hooks here only. From the parent workspace, use
`git -C .github status` to inspect this repository and select its interpreter in
your editor. Editor tasks must set their working directory to this repository.

The shared policies are GitHub defaults; these development dependencies, hooks,
lint rules, and CI are local to OpenTLV/.github. Other repositories maintain
their own tooling and adopt changes explicitly through their own review process.

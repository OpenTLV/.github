"""Extract Markdown release notes from a candidate's Keep a Changelog file."""

import argparse
from datetime import date
from functools import cached_property
import html
from io import StringIO
import os
from pathlib import Path
import posixpath
import re
import subprocess
from urllib.parse import quote, unquote, urlsplit, urlunsplit


NUMBER = r"(?:0|[1-9][0-9]*)"
IDENTIFIER = r"(?:0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*)"
SEMVER = re.compile(
    rf"{NUMBER}\.{NUMBER}\.{NUMBER}(?:-{IDENTIFIER}(?:\.{IDENTIFIER})*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
)
HEADING = re.compile(r"^ {0,3}##(?:[ \t]+(.*?))?[ \t]*$", re.MULTILINE)
ATX = re.compile(r"^ {0,3}#{1,6}(?:[ \t]|$)")
SETEXT = re.compile(r"^ {0,3}(-+|=+)[ \t]*$")
THEMATIC_BREAK = re.compile(r"^ {0,3}(?:(?:-[ \t]*){3,}|(?:\*[ \t]*){3,}|(?:_[ \t]*){3,})$")
CONTAINER_PREFIX = re.compile(r"^(?: {0,3}(?:>[ \t]?|(?:[-+*]|[0-9]{1,9}[.)])[ \t]+))+")
DATED = re.compile(r"## \[([^\]]+)\] - ([0-9]{4}-[0-9]{2}-[0-9]{2})")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
ESCAPE = r"\\[!-/:-@\[-`{-~]"
LABEL = r"\[((?:\\.|[^\[\]\\])+)\]"
ANGLE_URL = r"<(?:\\.|[^<>\\\n])*>"
TITLE = r'''(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\((?:\\.|[^()\\])*\))'''
DEFINITION = re.compile(
    rf" {{0,3}}(?!\[\^){LABEL}:[ \t]*(?:\n[ \t]*)?"
    rf"(?P<url>{ANGLE_URL}|(?:\\.|[^\s<>\\])+)"
    rf"(?:(?:[ \t]+|\n[ \t]*)(?P<title>{TITLE}))?[ \t]*$",
    re.MULTILINE,
)
LINK_TOKEN = re.compile(rf"{ESCAPE}|\[|\]")
INLINE_END = re.compile(rf"(?:\s+{TITLE})?\s*\)")
COMMENT = re.compile(r"(?P<block>^ {0,3})?<!--.*?(?:-->|\Z)", re.DOTALL | re.MULTILINE)
BLOCK_LITERAL = "\x01"  # Distinguish a code/comment block from inline code in a paragraph.
# Escapes and angle-bracket link destinations such as <my notes.md> are not HTML.
NOT_HTML = re.compile(rf"{ESCAPE}|(?<=\]\(|\]:)\s*{ANGLE_URL}")
# Match where a tag starts, even if it is unclosed or spans lines, as HTML blocks
# such as "<div" do. CommonMark tag names contain only letters, digits and
# hyphens, so text such as <my_tag> or <svg:rect> stays literal.
RAW_HTML = re.compile(r"</?[A-Za-z][A-Za-z0-9-]*(?=\s|/?>|\Z)|<[!?]")


def blank(text, marker="\x00"):
    """Keep offsets and lines intact while hiding a Markdown literal."""
    return re.sub(r"[^\n]", marker, text)


def block_mask(text):
    """Hide code blocks, including those nested inside lists and blockquotes."""
    result = []
    containers = {}
    fence = None
    list_indents = []
    quote_depth = 0
    after_break = True
    for number, line in enumerate(StringIO(text), 1):
        quotes = re.match(r"(?: {0,3}> ?)*", line)
        depth = quotes[0].count(">")
        if depth != quote_depth:
            fence = None
            list_indents.clear()
            after_break = True
            quote_depth = depth
        content = line[quotes.end():].expandtabs(4)
        indent = len(content) - len(content.lstrip(" "))
        in_list = bool(list_indents)
        if content.strip():
            while list_indents and indent < list_indents[-1]:
                list_indents.pop()
        content = content[list_indents[-1]:] if list_indents else content
        item = None
        rule = THEMATIC_BREAK.fullmatch(content.rstrip("\n"))
        if fence is None and not rule:
            item = re.match(r" {0,3}(?:[-+*]|([0-9]{1,9})[.)]) {1,4}(?! )", content)
            # Only an ordered list starting at 1 can interrupt a paragraph.
            if item and item[1] and int(item[1]) != 1 and not (after_break or in_list):
                item = None
            if item:
                list_indents.append((list_indents[-1] if list_indents else 0) + item.end())
                content = content[item.end():]
        match = FENCE.match(content)
        if depth or list_indents:
            containers[number] = ((depth, tuple(list_indents)), bool(item))
        if fence is not None:
            result.append(blank(line, BLOCK_LITERAL))
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = None
        elif match and not (match[1][0] == "`" and "`" in match[2]):
            fence = match[1]
            result.append(blank(line, BLOCK_LITERAL))
        elif after_break and content.startswith("    "):
            result.append(blank(line, BLOCK_LITERAL))
            continue
        else:
            result.append(line)
        after_break = not content.strip() or bool(ATX.match(content) or rule or match)
    return "".join(result), containers


def inline_mask(text):
    """Hide matched backtick spans, including spans that wrap within a paragraph."""
    def mask_paragraph(paragraph):
        runs = list(re.finditer(r"`+", paragraph))
        next_run = {}
        closers = {}
        for run in reversed(runs):
            closers[run.start()] = next_run.get(len(run[0]))
            next_run[len(run[0])] = run.end()
        pieces = []
        end = 0
        for run in runs:
            if run.start() < end:
                continue
            opener = run.start()
            while opener and paragraph[opener - 1] == "\\":
                opener -= 1
            if (run.start() - opener) % 2:
                continue
            close = closers[run.start()]
            if close:
                pieces.append(paragraph[end:run.start()])
                pieces.append(blank(paragraph[run.start():close]))
                end = close
        return "".join(pieces) + paragraph[end:]

    blocks = re.split(r"(^ {0,3}(?:#{1,6}[ \t][^\n]*|(?:-+|=+)[ \t]*$)(?:\n|$)|\n[ \t]*\n)",
                      text, flags=re.MULTILINE)
    return "".join(mask_paragraph(block) for block in blocks)


def reject_raw_html(mask):
    """Fail closed: raw HTML could hide headings and links from this parser."""
    tag = RAW_HTML.search(NOT_HTML.sub(lambda m: blank(m[0]), mask))
    if tag:
        line = mask.count("\n", 0, tag.start()) + 1
        raise ValueError(f"line {line}: raw HTML is not supported; "
                         "use Markdown, a code span or a backslash escape")


def section(mask, version, headings):
    if not SEMVER.fullmatch(version):
        raise ValueError(f"invalid SemVer version: {version!r}")
    headings = iter(headings)
    unreleased = next(headings, None)
    if unreleased is None or unreleased[0] != "## [Unreleased]":
        raise ValueError("expected first heading: ## [Unreleased]")
    latest = next(headings, None)
    expected = f"expected release heading: ## [{version}] - YYYY-MM-DD"
    if latest is None:
        raise ValueError(expected)
    if mask[unreleased.end():latest.start()].strip():
        raise ValueError("Unreleased must be empty on a release candidate")
    dated = DATED.fullmatch(latest[0])
    if not dated or dated[1] != version:
        raise ValueError(f"{expected}; found {latest[0]}")
    try:
        previous_date = date.fromisoformat(dated[2])
    except ValueError:
        raise ValueError(f"{expected}; found invalid date {dated[2]}") from None

    versions = [version]
    end = len(mask)
    for heading in headings:
        title = heading[1] or ""
        if title.casefold() == "[unreleased]":
            raise ValueError("duplicate Unreleased heading")
        if not re.match(r"\[?v?[0-9]+\.[0-9]+|\[[^\]]+\] - ", title):
            continue  # An ordinary Markdown subheading in the notes.
        dated = DATED.fullmatch(heading[0])
        if not dated or not SEMVER.fullmatch(dated[1]):
            raise ValueError(f"invalid version heading: {heading[0]}")
        released = date.fromisoformat(dated[2])
        if released > previous_date:
            raise ValueError(f"release dates must be newest first: {heading[0]}")
        if len(versions) == 1:
            end = heading.start()
        versions.append(dated[1])
        previous_date = released
    return latest.end(), end, versions


def reference_definition(mask, start):
    match = DEFINITION.match(mask, start)
    if not match or not match[1].strip() or len(match[1]) > 999 or re.search(r"\n[ \t]*\n", match[0]):
        return None
    # A malformed destination leaves this line (and adjacent lines) in prose.
    # Apply the same escape and balanced-parenthesis rules as an inline link.
    destination = "(" + match["url"] + ")"
    parsed = inline_url(destination, 0)
    return match if parsed and parsed[2] == len(destination) else None


def changelog_blocks(mask, containers):
    """Find top-level sections and reference definitions at Markdown block boundaries."""
    headings = []
    definitions = []
    paragraph = None  # None at a block boundary, () in top-level prose.
    # Keep offsets into the source even for labels or destinations that continue
    # on another quoted line. Container markers are not part of a reference.
    lines = StringIO(mask).readlines()
    reference_mask = "".join(CONTAINER_PREFIX.sub(lambda m: " " * len(m[0]), line)
                             if number in containers else line
                             for number, line in enumerate(lines, 1))
    offset = 0
    for number, line in enumerate(lines, 1):
        start = offset
        offset += len(line)
        if definitions and start < definitions[-1].end():
            continue  # Destination or title on a continuation line.
        line = line.removesuffix("\n")
        container, new_item = containers.get(number, ((), False))
        if container:
            content = CONTAINER_PREFIX.sub("", line).lstrip(" \t")
            start += len(line) - len(content)
            line = content
            if new_item or paragraph != container:
                paragraph = None
        if not line.strip(" \t") or not line.strip(BLOCK_LITERAL):
            paragraph = None
        elif paragraph == container and (underline := SETEXT.fullmatch(line)):
            if not container and underline[1].startswith("-"):
                raise ValueError(f"line {number}: use ## for a level-two Setext heading")
            paragraph = None
        elif ATX.match(line) or THEMATIC_BREAK.fullmatch(line):
            if not container and (heading := HEADING.match(mask, start)):
                headings.append(heading)
            paragraph = None
        elif paragraph is None and (definition := reference_definition(reference_mask, start)):
            # A reference defined in a quote or list can bind a top-level heading.
            key = label_key(definition[1])
            if container and (key == "unreleased" or SEMVER.fullmatch(key)):
                raise ValueError(f"put version reference [{definition[1]}] in the top-level footer")
            definitions.append(definition)
        elif paragraph is None:
            paragraph = container
    return headings, definitions


def validate_version_links(text, definitions, versions, base):
    expected = {"unreleased": f"{base}/compare/v{versions[0]}...HEAD"}
    older = None
    for version in reversed(versions):
        key = label_key(version)
        if key in expected:
            raise ValueError(f"duplicate version heading or ambiguous Markdown label: [{version}]")
        expected[key] = (f"{base}/compare/v{older}...v{version}" if older
                         else f"{base}/releases/tag/v{version}")
        older = version

    # Only definitions and whitespace may follow a version reference.
    footer = len(text)
    for definition in reversed(definitions):
        if text[definition.end():footer].strip():
            break
        footer = definition.start()
    seen = set()
    for definition in definitions:
        key = label_key(definition[1])
        if key not in expected:
            if SEMVER.fullmatch(key):
                raise ValueError(f"reference has no version heading: [{key}]")
            continue
        if key in seen:
            raise ValueError(f"duplicate reference: [{key}]")
        if definition.start() < footer:
            raise ValueError(f"reference [{key}] must be at the end of the changelog")
        url = definition["url"]
        if url.startswith("<"):
            url = url[1:-1]
        if url != expected[key]:
            raise ValueError(f"expected [{definition[1]}] to link to {expected[key]}")
        seen.add(key)
    for key in expected:
        if key not in seen:
            raise ValueError(f"missing changelog reference: [{key}]")


class SourceLinks:
    """Resolve local URLs against the Git checkout containing the changelog."""

    def __init__(self, changelog):
        self.changelog = changelog.resolve()

    def git(self, *args):
        result = subprocess.run(
            ["git", "-C", str(self.changelog.parent), *args],
            capture_output=True, text=True, check=True,
        )
        return result.stdout.strip()

    @cached_property
    def base(self):
        repository = os.environ.get("GITHUB_REPOSITORY")
        if repository:
            server = os.environ.get("GITHUB_SERVER_URL", "https://github.com").rstrip("/")
            return f"{server}/{repository}"
        remote = self.git("remote", "get-url", "origin").removesuffix(".git")
        match = re.fullmatch(r"(?:https://|git@|ssh://git@)([\w.-]+)[:/]([\w.-]+/[\w.-]+)", remote)
        if not match:
            raise ValueError("cannot identify repository: set GITHUB_REPOSITORY and GITHUB_SERVER_URL")
        return f"https://{match[1]}/{match[2]}"

    @cached_property
    def source(self):
        revision = self.git("rev-parse", "--verify", "HEAD^{commit}")
        path = self.git("rev-parse", "--show-prefix") + self.changelog.name
        return self.base, revision, path

    def resolve(self, target, image=False):
        destination = html.unescape(re.sub(ESCAPE, lambda m: m[0][1], target))
        url = urlsplit(destination)
        if url.scheme or url.netloc:
            return target
        base, revision, changelog_path = self.source
        path = changelog_path
        if url.path:
            path = posixpath.normpath(posixpath.join(posixpath.dirname(path), unquote(url.path))).lstrip("/")
            if path == ".." or path.startswith("../"):
                raise ValueError(f"link leaves the candidate repository: {target}")
        route = "raw" if image else "blob"
        path = quote(path, safe="/")
        query = quote(url.query, safe="%=&+/?:,@")
        fragment = quote(url.fragment, safe="/%")
        return urlunsplit(("", "", f"{base}/{route}/{revision}/{path}", query, fragment))


def label_key(label):
    return " ".join(label.split()).casefold()


def inline_url(text, start):
    """Return the destination span and end of a Markdown inline link."""
    opening = re.match(r"\(\s*", text[start:])
    if not opening:
        return None
    left = start + opening.end()
    if text.startswith("<", left):
        angle = re.compile(ANGLE_URL).match(text, left)
        if not angle:
            return None
        right = angle.end()
    else:
        right = left
        depth = 0
        while right < len(text) and not text[right].isspace():
            char = text[right]
            if char == "\\" and right + 1 < len(text):
                right += 2
                continue
            if char == "(":
                depth += 1
            elif char == ")":
                if not depth:
                    break
                depth -= 1
            right += 1
        if depth:
            return None
    ending = INLINE_END.match(text, right)
    return (left, right, ending.end()) if ending else None


def replace_spans(text, edits):
    parts = []
    previous = 0
    for start, end, replacement in sorted(edits):
        parts.extend((text[previous:start], replacement))
        previous = end
    return "".join(parts) + text[previous:]


def rewrite_body(body, mask, definitions, links):
    edits = []
    stack = []
    skip = 0
    for token in LINK_TOKEN.finditer(mask):
        if token.start() < skip or token[0].startswith("\\"):
            continue
        if token[0] == "[":
            stack.append(token.start())
            continue
        if not stack:
            continue
        opener = stack.pop()
        image = mask[opener - 1:opener] == "!"
        after = token.end()
        inline = inline_url(body, after) if mask.startswith("(", after) else None
        if inline:
            left, right, skip = inline
            if body.startswith("<", left):
                left += 1
                right -= 1
            edits.append((left, right, links.resolve(body[left:right], image)))
            continue
        skip = after
        label = body[opener + 1:token.start()]
        explicit = re.compile(LABEL).match(mask, after)
        if explicit and label_key(explicit[1]) in definitions:
            label = explicit[1]
            skip = explicit.end()
        elif mask.startswith("[]", after):
            skip = after + 2
        key = label_key(label)
        if key in definitions:
            definition = definitions[key]
            url = definition["url"]
            if url.startswith("<"):
                url = "<" + links.resolve(url[1:-1], image) + ">"
            else:
                url = links.resolve(url, image)
            title = definition["title"]
            target = f"{url} {title}" if title else url
            edits.append((after, skip, f"({target})"))
    return replace_spans(body, edits)


def release_notes(changelog: Path, version: str) -> str:
    text = changelog.read_text(encoding="utf-8")
    # Comments stay allowed for license headers and are kept as written.
    blocks, containers = block_mask(text)
    mask = COMMENT.sub(lambda m: blank(m[0], BLOCK_LITERAL if m["block"] is not None else "\x00"),
                       inline_mask(blocks))
    reject_raw_html(mask)
    headings, matches = changelog_blocks(mask, containers)
    start, end, versions = section(mask, version, headings)
    links = SourceLinks(changelog)
    validate_version_links(text, matches, versions, links.base)
    definitions = {}
    inside = []
    for definition in matches:
        key = label_key(definition[1])
        # Read the original Markdown, including literal text hidden in the mask.
        url = text[slice(*definition.span("url"))]
        title = text[slice(*definition.span("title"))]
        definitions.setdefault(key, {"url": url, "title": title})
        if start <= definition.start() < end:
            inside.append((definition.start() - start, definition.end() - start, ""))
    body = replace_spans(text[start:end], inside)
    body_mask = replace_spans(mask[start:end], inside)
    body = rewrite_body(body, body_mask, definitions, links)
    body = body.strip("\n")
    if not body.strip():
        raise ValueError(f"release {version} has no notes")
    return body + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--changelog", required=True, type=Path)
    parser.add_argument("--version", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        notes = release_notes(args.changelog, args.version)
        args.output.write_text(notes, encoding="utf-8", newline="\n")
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"release notes: {exc}\n")


if __name__ == "__main__":
    main()

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- Require an empty leading `Unreleased` section, a dated section matching the release tag, and links for every version before publishing notes from the matching section. (#92)
- Check Markdown links whose label wraps onto the next line of the same paragraph. (#82)

### Added

- Support staging a signed release as a draft and returning its verified release ID and tag object for asset checks.
- Document how maintainers keep private security evidence confidential, report findings to external dependency maintainers, and review disclosure 90 days after upstream notification with documented exceptions and explicit approval. (#102)
- Provide an importable `main-protection` ruleset that applies the main branch governance baseline, and document when to import it and how to verify the saved configuration. (#98)
- Document how other OpenTLV repositories run the release publisher from a pinned checkout of this repository. (#84)
- Document the link-checking helpers that other OpenTLV repositories may import from the community checker. (#82)
- Document how OpenTLV repositories name, scope, and close release milestones, and when an issue counts as completed for a release. (#79)

### Changed

- Organize the organization profile around what visitors want to do, with direct links to a runnable example and a reproducible conformance run, and focus the community README on support, contribution and maintainer routes. (#108)
- Describe the Library’s Fixed TLV, BER-TLV and custom format support on the organization profile, separately from the conformance coverage published by Corpus and TestLab. (#106)
- Document the roles of the OpenTLV projects, how to preserve each repository’s required checks during adoption, and how to verify contributor checks and rehearse a release. (#100)
- Replace the release tag creation ruleset template with a ruleset that names the organization release App, so both tag rulesets can be imported without editing. (#96)
- Clarify commit signing, how to describe and validate repository changes, and how to write changelog entries with or without an associated issue. (#94)
- Remove the completed first-release steps from the release policy and condense the community checker guidance. (#86)
- Lint Markdown with PyMarkdown from the locked Python development tools, so pre-commit no longer downloads Node.js or npm packages. (#85)
- Stop release notes preparation when a changelog contains raw HTML outside code, instead of rewriting links inside HTML tags. HTML comments remain allowed. (#83)
- Write changelog issue references as plain `(#N)`, without backticks. (#75)
- Publish releases from all OpenTLV repositories with one organization release App, using a separate private key for each repository. (#75)

## [0.1.0] - 2026-11-19

### Fixed

- Retry release verification when GitHub takes time to list a newly published release. (#69)

### Changed

- Promote `0.1.0-rc.1` to stable.

## [0.1.0-rc.1] - 2026-11-19

### Fixed

- Give each push to `main`, scheduled run, and manual run its own concurrency group so newer runs cannot displace pending audits. (#65)
- Document how to verify effective branch rules and ruleset bypass actors, and how to handle advisories for SHA-pinned Actions. (#65)
- Clarify that Epic authors can propose child issues and contributors with Triage access or higher can link them. (#65)
- Direct usage questions from the shared issue chooser and support policy to OpenTLV Discussions Q&A. (#65)
- Check policy links in the issue chooser and issue forms, accept upload fields, and reject symbolic links during repository validation. (#65)
- Reconcile the adoption verification record and document the effective required checks for `main`. (#61)
- Align governance and adoption guidance with the active ruleset and verified private reporting settings. (#59)
- Limit blocking lockfile reproducibility checks to dependency-related PRs and report weekly hash drift as a warning. (#59)
- Use the pinned uv version for dependency lock regeneration and align the documented command with the generated lockfile header. (#41)
- Catch broken reference-style and HTML links, validate explicit HTML anchors, and keep Markdown validation running after unmatched backticks and invalid UTF-8 Git paths. (#40)
- Validate dropdown and checkbox option structure and document the text-only asset policy, with explicit rejection of unexpected binary content. (#27)
- Validate same-repository file links and local heading anchors, skip fenced link examples, and distinguish setext headings from merge-conflict markers. (#25)
- Add the shared security-reporting and sensitive-data notice to the feature request form. (#24)
- Use four-space indentation for Python files in EditorConfig while preserving other formatting defaults. (#22)

### Added

- Document how to verify the first prerelease and stable release in OpenTLV/.github. (#69)
- Publish stable releases and prereleases from a CI-tested commit with signed tags, and extract their notes with a shared changelog CLI. (#69)
- Document how OpenTLV repositories publish stable releases and prereleases from a CI-tested commit using signed, immutable tags. (#68)
- Run community quality checks weekly and enable online zizmor audits on pushes to `main` and scheduled runs. (#47)
- CI verifies development lockfile reproducibility and checks installed Python dependencies. (#44)
- Default Task and Epic issue types for the corresponding shared forms. (#42)
- Default `bug`, `enhancement`, and `chore` labels for the corresponding shared issue forms. (#42)
- Pinned, integrity-checked actionlint and zizmor checks in community CI, with local reproduction and workflow security guidance. (#12)
- Organization-wide changelog guidance with newest-first releases and entries within each category. (#17)
- Private credential-exposure triage and secret-scanning alert resolution guidance. (#13)
- Native push-protection setup, safe verification, coverage limits, and local detector evaluation. (#13)
- Shared Task and Epic issue forms with native sub-issue tracking guidance. (#11)
- Optional Validation field in the Chore form. (#11)
- GitHub Free governance baseline and procedures for repository audits and approved settings changes. (#10)
- Repository setup and verification guidance for dependency graph, Dependabot alerts, and security updates. (#3)
- Issue and PR label conventions, including `chore` for repository maintenance and tooling. (#3)
- Monthly Dependabot updates for SHA-pinned workflow actions.
- SPDX file notice conventions for headers, sidecars, and preserved third-party notices.
- Optional logs and additional context fields in the Bug report form.
- PR template prompts for API/ABI, wire format, packaging, and cross-repository impact.
- Pinned Markdown linting, JSON syntax and file-size checks, and validation regression tests. (#3)
- Python 3.10+ setup guidance, minimum-version CI coverage, and workspace tooling boundaries. (#3)
- Repository-neutral Chore issue form for maintenance, tooling, and documentation work. (#2)
- Component ownership and support routing guidance and private security triage procedures. (#2)
- Adoption guidance for the shared form set and verification of valid submissions. (#2)
- Maintainers-only blank issue option; general contributors use the issue forms. (#2)
- Organization profile with bootstrap status and verified public repository links. (#1)
- Contribution, conduct, security, and support policies. (#1)
- Branch naming conventions and PR title, description, and issue reference guidelines. (#1)
- Shared bug and feature issue forms and a pull request template. (#1)
- Repository-local quality checks and REUSE licensing metadata. (#1)
- Adoption, local override, attribution, and deployment verification guidance. (#1)

### Changed

- Update the Markdown lint hook to Node.js 24.22.3 LTS. (#65)
- Require both `quality` and `workflow-analyzers` before merging to `main`. (#63)
- Require a seven-day cooldown for routine Dependabot updates to GitHub Actions. (#48)
- Run actionlint and zizmor in the dedicated `workflow-analyzers` job in parallel with Python quality checks. (#46)
- Standardize community development and CI on CPython 3.14 and Ubuntu 24.04 x86-64, with WSL 2 for Windows contributors. (#45)
- Clarify that new changelog categories go at the top of their version section. (#43)
- Publish the maintainer-designated private email for security fallback and project conduct reports, replacing the GitHub-only contact limitation. (#28)
- Document GitHub-only private security routes, the responsible maintainer, conduct-reporting options, and remaining contact and verification limits. (#28)
- Hash-lock the Python development dependency graph and run local Python hooks from the verified environment, with reproducible update guidance. (#23)
- Replace session-specific deployment notes with dated verification evidence and explicit pending authenticated checks. (#21)
- Include the issue number directly after the type prefix in new branch names for issue-related work. (#26)
- Simplify contribution and validation guidance, consolidate tooling update rules, and clarify tracked and untracked file coverage. (#26)
- Separate inherited contribution rules from community-repository development instructions and remove obsolete bootstrap guidance. (#20)
- Changelog uses standard change categories; verification evidence and outstanding checks remain in the adoption guide. (#3)

[Unreleased]: https://github.com/OpenTLV/.github/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/OpenTLV/.github/compare/v0.1.0-rc.1...v0.1.0
[0.1.0-rc.1]: https://github.com/OpenTLV/.github/releases/tag/v0.1.0-rc.1

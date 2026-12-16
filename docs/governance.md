# Repository governance baseline

This is the OpenTLV governance baseline established in
[issue #10](https://github.com/OpenTLV/.github/issues/10). Use it when configuring
eligible repositories and verify the effective settings in each repository.
OpenTLV/.github has an active main-branch ruleset. Applying or changing settings requires
separate maintainer approval. Never rewrite main, force-push, or bypass protection
to implement or test this baseline.

Keep audit reports and evidence snapshots outside version control, for example
under the ignored `.cache/governance-audits/` directory. Record review outcomes
in the tracking issue. Audit snapshots do not redefine this baseline.

## GitHub Free scope and ownership

GitHub Free is the declared plan for this work; billing was not inspected.
Recheck eligibility when a repository's plan or visibility changes.

| Control | Preferred scope on GitHub Free | Boundary |
| --- | --- | --- |
| Branch rulesets or classic protection | Each public repository | Public Free repositories support these controls; do not assume the same for private Free repositories |
| Organization-wide branch rulesets | Not available under the declared Free plan | Organization rulesets require Team or Enterprise; apply the baseline per eligible repository |
| Actions allow policy and restricted token defaults | Organization Actions settings | Inspect owner-visible controls, then inventory repository exceptions; do not infer policy from workflow files |
| Dependency and security features | Organization security configuration or bulk/default settings where offered, otherwise each repository | Check feature eligibility and resulting repository state; defaults for new repositories do not prove coverage of existing or transferred repositories |
| Merge methods and required check names | Each repository | Preserve project-specific checks and merge history |
| Community guidance | Public OpenTLV/.github defaults | Community inheritance does not install rulesets, workflows, or security settings |

Sources: [repository ruleset availability](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets),
[organization ruleset plans](https://docs.github.com/en/organizations/managing-organization-settings/creating-rulesets-for-repositories-in-your-organization),
[organization Actions settings](https://docs.github.com/en/organizations/managing-organization-settings/disabling-or-limiting-github-actions-for-your-organization),
and [organization security management](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/managing-security-and-analysis-settings-for-your-organization).

## Main branch controls

Use a repository branch ruleset targeting `refs/heads/main`, or equivalent classic
protection if required. Avoid overlapping configurations with conflicting rules.

| Setting | Value |
| --- | --- |
| Enforcement for new rulesets | Activate after maintainer approval and verification |
| Require signed commits | Enabled; verify every newly introduced commit, including bot commits |
| Require a pull request | Enabled |
| Required approving reviews | 0 for the current solo-maintainer workflow |
| Required Code Owner or last-push approval | Disabled while there is no independent reviewer; revisit when the team grows |
| Require conversation resolution | Enabled |
| Required checks | Project-specific successful checks from the expected GitHub App |
| Branch up to date before merge | Enabled; update through a signed merge commit when necessary |
| Force pushes and branch deletion | Blocked |
| Linear history | Disabled |
| Routine bypass actors | None; any exceptional bypass requires separate documented approval |
| Allowed PR merge method | Regular merge commit; preserve all branch commits and their parent relationships |

For OpenTLV/.github require `quality` and `workflow-analyzers`, both produced
by GitHub Actions, app ID `15368`. The
[shared main protection ruleset](#import-the-main-protection-ruleset) requires
the same checks. A repository that requires a different set of checks needs
protection configured for that set.

On 2026-11-18, the GitHub API showed that the effective
[OpenTLV/.github ruleset](https://github.com/OpenTLV/.github/rules/27459354)
for `main` required both `quality` and `workflow-analyzers` from GitHub Actions
(app ID `15368`), with strict status checks enabled.

Keep **Allow merge commits** enabled. Propose disabling squash and rebase merge
methods for this history-preserving policy. Do not apply that change without
approval. Keep PR, Main, and Full
orchestrators repository-local if a project uses them. This repository's
Release workflow calls Community quality to run the same checks on the
release candidate. See the [release policy](releases.md).

Rule semantics: [available rules](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).
Signed history must be checked through GitHub verification records, not just an
author name, a `Signed-off-by` line, or a local signature whose key is untrusted.
GitHub rebase-and-merge creates modified commits without preserving their
signature verification; regular merges retain the original commits.
[Signature verification reference](https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification).

## Import the main protection ruleset

The [main protection ruleset](../.github/rulesets/main-protection.json)
applies the main branch controls above. It targets only `refs/heads/main`, is
**Active**, has no bypass actors, and requires strict status checks `quality`
and `workflow-analyzers` from GitHub Actions, app ID `15368`.

An imported ruleset enforces its rules as soon as it is created. Import it
only when all of these hold:

1. The shared file matches the repository's complete intended set of required
   checks and source App IDs. Every required check has passed on both a PR
   head commit and a `main` commit.
2. Every commit that reaches `main`, including bot commits, has a verified
   signature.
3. No other ruleset or classic protection on `main` conflicts with it.
4. A maintainer has approved the settings change.

Work from an OpenTLV/.github checkout at a reviewed commit. Set `REPO` to
the destination `OWNER/REPOSITORY` and `PR` to a pull request number there.
Inspect effective rules on `main`, repository and inherited rulesets, and
classic protection. Review the details of each applicable ruleset, including
targets, enforcement and bypass actors, using the [audit procedure](#reproduce-an-audit).

```sh
endpoint="repos/${REPO:?Set OWNER/REPOSITORY}/rulesets"
gh api --paginate "$endpoint?includes_parents=true&per_page=100" --jq '.[] | [.id,.source,.target,.name] | @tsv'
gh api --paginate "repos/$REPO/rules/branches/main?per_page=100"
gh api "repos/$REPO/branches/main/protection"
```

A ruleset can protect `main` even when the classic protection endpoint
returns 404. Confirm classic protection in repository settings if your
access leaves the response ambiguous.

Compare the effective required contexts and source IDs with the project's
workflow jobs and intended merge requirements. Capture both commit SHAs and
check each required name and App ID for a completed `success` on each SHA.
Record the check-run URLs. Resolve missing results, source mismatches, and
inaccessible settings before importing.

```sh
set -e
main_sha=$(gh api "repos/$REPO/branches/main" --jq .commit.sha)
pr_sha=$(gh api "repos/$REPO/pulls/${PR:?Set the PR number}" --jq .head.sha)
for sha in "$pr_sha" "$main_sha"; do
  gh api --paginate "repos/$REPO/commits/$sha/check-runs?per_page=100" \
    --jq '.check_runs[] | [.head_sha,.name,.app.id,.status,.conclusion,.html_url] | @tsv'
done
```

Retain an existing ruleset or classic protection that already enforces the
intended controls. Import the shared file only when protection is needed and
the full configuration fits. For a different check set, review a
repository-specific configuration that preserves all required checks and
their sources.

On 2026-12-16, the effective rules on `main` showed strict checks from
GitHub Actions (app ID `15368`) in all three examples below. Repeat the
inspection when adopting or changing protection.

| Repository | Required checks observed |
| --- | --- |
| [Probe](https://github.com/OpenTLV/opentlv-probe/rules/29479025) | `quality`, `workflow-analyzers` |
| [Workspace](https://github.com/OpenTLV/opentlv-workspace/rules/28227255) | `quality`, `tests`, `workflow-analyzers` |
| [Library](https://github.com/OpenTLV/opentlv/rules/27461544) | `fixed-tlv-quality` |

To import the shared file, open **Settings → Rules → Rulesets**, choose
**New ruleset → Import a ruleset** and select the file. Before selecting
**Create**, check that the bypass list is empty, that the target is only `main`,
and that both required checks come from GitHub Actions.
[Importing a ruleset](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/managing-rulesets-for-a-repository#importing-a-ruleset).
Alternatively, create it with the API and record the returned ID:

```sh
gh api --method POST "$endpoint" --input .github/rulesets/main-protection.json --jq .id
```

Compare the saved ruleset with the file, using an account that can inspect
bypass actors. GitHub may return rules in another order, so the filter sorts
them. No output means the saved configuration matches. A difference in
`bypass_actors` that shows `null` means the field was omitted, so that part
remains unverified.

```sh
filter='{name, target, enforcement, bypass_actors, conditions, rules: (.rules | sort_by(.type))}'
diff <(jq -S "$filter" .github/rulesets/main-protection.json) \
  <(gh api "$endpoint/${RULESET_ID:?Set the main-protection ruleset ID}" | jq -S "$filter")
```

Then confirm that the rules apply to `main` with
`gh api "repos/$REPO/rules/branches/main"` and complete the
[enforcement verification](#application-and-safe-enforcement-verification).

## Actions and security controls

Prefer organization Actions policy: restrict allowed actions to reviewed
publishers/actions, require full commit SHAs where the control is available,
use restricted default GITHUB_TOKEN permissions, and disable workflow-created
or approved PRs unless an approved automation needs them. Inventory exact
exceptions for each repository, including fork-workflow approvals and runner
access. Keep untrusted PR work on GitHub-hosted runners without privileged
secrets. A default token setting is not a permission ceiling: review explicit
workflow and job permissions as well.

Review reusable-workflow references separately: the platform's full-SHA action
restriction still allows reusable workflows referenced by tags.

In OpenTLV/.github retain `contents: read`, `persist-credentials: false`, and
full-SHA action pins. Review changes to executable hooks and dependencies as
code. Do not expose tokens or secret values in audit evidence; record only
whether secret scopes and access policies were inspected and approved.
[Actions policy reference](https://docs.github.com/en/organizations/managing-organization-settings/disabling-or-limiting-github-actions-for-your-organization).

Dependency graph, Dependabot alerts/security updates, and private vulnerability
reporting must be inspected separately from committed configuration. Record
their enablement and UI acceptance evidence in the [adoption guide](adoption.md);
do not create competing completion checklists here.

Inspect secret-scanning and repository push-protection settings individually
using the [secret protection procedure](adoption.md#secret-scanning-and-push-protection)
and private alert-handling guidance in SECURITY.md. Documentation and
configuration files do not enable these controls themselves.

CodeQL is eligible for public repositories and supports this repository's Python
helpers and GitHub Actions workflows. It is a reasonable optional addition for
review, not a reason to add another orchestrator. Check default setup before
proposing advanced setup so scans are not duplicated. Absence of a CodeQL YAML
file does not prove that default setup is disabled. Product/visibility limits
must be rechecked for private repositories.
[CodeQL reference](https://docs.github.com/en/code-security/concepts/code-scanning/codeql/codeql-code-scanning).

## Reproduce an audit

Inventory active (non-archived) OpenTLV repositories, including OpenTLV/.github.
For each repository record the audit date, visibility, default branch and
SHA, control eligibility under its plan, observed values and evidence URLs.
Record the reason for each inapplicable control and any access limits.

Use read-only APIs or an authenticated owner-visible settings page. The optional
GitHub CLI commands below require the caller's existing authorized session; do
not paste credentials into reports. Replace OWNER/REPO and SHA with the target
repository and the captured immutable main commit. Record pagination and errors.

```sh
gh api repos/OWNER/REPO
gh api repos/OWNER/REPO/branches/main
gh api 'repos/OWNER/REPO/rulesets?includes_parents=true&per_page=100' --paginate
gh api 'repos/OWNER/REPO/rules/branches/main?per_page=100' --paginate
gh api 'repos/OWNER/REPO/rulesets/RULESET_ID?includes_parents=true'
gh api repos/OWNER/REPO/branches/main/protection
gh api repos/OWNER/REPO/actions/permissions
gh api repos/OWNER/REPO/actions/permissions/workflow
gh api repos/OWNER/REPO/actions/permissions/selected-actions
gh api 'repos/OWNER/REPO/commits/SHA/check-runs?per_page=100' --paginate
gh api 'repos/OWNER/REPO/commits?sha=SHA&per_page=100' --paginate \
  --jq '.[] | {sha, parents: [.parents[].sha], verified: .commit.verification.verified, reason: .commit.verification.reason}'
```

The branch rules response includes active rules inherited from higher scopes.
Under `required_status_checks`, record each check name and integration ID and
the strict status-check policy. Repeat the ruleset detail request for each
distinct `ruleset_id` in the branch response, replacing `RULESET_ID` with its ID.
GitHub returns `bypass_actors` to callers with write access to that ruleset.
Record an omitted field as **Unavailable to inspect** and an explicit empty
array as zero configured bypass actors. See the [GitHub rules API](https://docs.github.com/en/rest/repos/rules#get-a-repository-ruleset).

Owners can additionally inspect `orgs/OWNER/actions/permissions`,
`orgs/OWNER/actions/permissions/workflow`, and
`orgs/OWNER/actions/permissions/selected-actions`. Capture allowed actions and
fork/runner policies in the UI where needed. Review secret access scopes without
printing secret values. Read security enablement from Advanced Security settings.

A denied or unsupported endpoint means **Unavailable to inspect**, not disabled.
Missing enablement evidence means **Not confirmed**. Use **Confirmed** only for a
returned API value, versioned configuration, or dated UI evidence. Keep workflow
permissions separate from repository and organization defaults.

## Application and safe enforcement verification

1. Audit each active, eligible repository first. Save date, visibility, main SHA,
   signature records for all reachable commits, merge methods, checks, rulesets,
   bypass actors, Actions policies, and security settings.
2. Prepare a settings diff against this baseline, list unavailable evidence and
   exceptions, and obtain separate approval before any settings mutation.
3. Use the [ruleset decision procedure](#import-the-main-protection-ruleset)
   to retain equivalent protection or apply the approved configuration.
4. Validate the approved configuration in an authorized disposable repository
   or sandbox branch with equivalent rules. Confirm unsigned updates and direct
   pushes are rejected, missing checks block merge, and a signed PR with passing
   checks can use a regular merge. Test deletion/force-push rejection only on
   authorized disposable refs, never main. Do not bypass rules for the test.
5. Inspect the new merge commit and every introduced commit through GitHub's
   verification API. Include a genuine Dependabot update when available; do not
   assume one historic verified bot commit proves all future updates are signed.
6. Re-read active production settings and bypass actors, capture dated evidence
   and approval references, then perform a normal signed PR/merge. If safe
   mutation tests were not authorized, record enforcement as unverified.
7. Compare new main ancestry and signatures to the previous snapshot; investigate
   unsigned commits without rewriting main. Review the baseline after team,
   workflow, plan, visibility, or status-check changes.

Track settings changes and separately approved enforcement validation in an
issue in the affected repository. Do not mark the baseline enforced until the
corresponding evidence exists.

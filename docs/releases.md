# Release tags and GitHub Releases

This policy applies to every OpenTLV repository, including OpenTLV/.github.
Each repository owns its Full CI and release workflow. Only its release
workflow creates release tags. The tag, GitHub Release, and changelog entry
all identify the same version and the same commit from `main`.

In OpenTLV/.github, the [release workflow](../.github/workflows/release.yml)
uses the display name `OpenTLV community defaults`.

## What each repository configures

| Setting | What maintainers record in the repository |
| --- | --- |
| Display name | The project name used in release titles, including its capitalization. |
| Full CI | The repository's trusted workflow and the jobs that must succeed for a release. In OpenTLV/.github these are the `quality` and `workflow-analyzers` jobs of `Community quality`. |
| Publication identity | The organization release App, installed only on repositories that publish releases. Each repository stores its own App private key. Limit access to that key and the signing key to the release workflow's publication job on protected `main`. Validation and Full CI run with read-only access. |
| Signing identity | The approved public key fingerprint, its maintainer or team owner, and the verification material used to check signatures. The owner controls key access, rotation, and revocation. |
| Changelog tool | One parameterized Python CLI maintained in OpenTLV/.github. In each consuming workflow, check out OpenTLV/.github at a reviewed full commit SHA in a separate directory. OpenTLV/.github uses the script in its own pinned candidate checkout. |

## Set up the OpenTLV/.github publisher

1. Protect `main` and review changes to workflows and release scripts as
   privileged code. All OpenTLV repositories publish with one organization
   release App. Register it once in the owning account's **Settings →
   Developer settings → GitHub Apps** with **New GitHub App**. Give it a
   unique name and a homepage URL. Disable the webhook, grant the
   **Contents** and **Workflows** repository permissions **Read and write**,
   and limit installation to this account. GitHub can require Workflows
   permission to tag the original candidate if workflow files on `main`
   change after dispatch. Keep the App off every branch bypass list.
   [GitHub Release permissions](https://docs.github.com/en/rest/releases/releases#create-a-release)
   and [GitHub workflow-file tagging behavior](https://github.com/orgs/community/discussions/109715).
   Record the App's owner, slug, numeric App ID and client ID.
   [Registering a GitHub App](https://docs.github.com/en/apps/creating-github-apps/registering-a-github-app/registering-a-github-app).

   For each repository that publishes releases, open **Install App**, keep
   **Only select repositories**, and add that repository. Do not install the
   App on other repositories. In the App settings, use **Generate a private
   key** to download a new PEM for that repository. Deleting a private key
   invalidates every copy of it, so do not reuse a PEM across repositories.
   Record which key belongs to which repository so you can rotate one
   repository's key without affecting the others. Any App private key can
   request tokens for every repository in the installation. The publication
   job therefore sets the token action's `owner` to the repository owner and
   `repositories` to the current repository name, and requests only
   **Contents** and **Workflows** write access.
2. Create the `release` environment under **Settings → Environments**. Under
   **Deployment branches and tags**, choose **Selected branches and tags**
   and add a single **Branch** rule for the literal name `main`. Keep the tag
   rule list empty. Only the release workflow's `publish` job should reference
   this environment. Keep the default Actions token read-only.
   [Managing deployment environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments).
3. On a trusted signing workstation, use a fresh private GnuPG home and a
   dedicated signing key with an expiration date. Set `GNUPGHOME` to a new
   directory outside the checkout and `SIGNER_UID` to the publisher's name and
   email. The following example creates an unattended primary signing key,
   signs a sample and verifies it using a fresh public-only keyring.

   ```sh
   set -e
   : "${GNUPGHOME:?Set a new GnuPG home}" "${SIGNER_UID:?Set the publisher name and email}"
   export GNUPGHOME
   umask 077
   mkdir "$GNUPGHOME"
   gpg --batch --pinentry-mode loopback --passphrase '' \
     --quick-generate-key "$SIGNER_UID" ed25519 sign 1y
   SIGNING_FINGERPRINT=$(gpg --with-colons --fingerprint "$SIGNER_UID" | awk -F: '$1 == "fpr" {print $10; exit}')
   test -n "$SIGNING_FINGERPRINT"
   gpg --armor --output "$GNUPGHOME/release-public.asc" --export "$SIGNING_FINGERPRINT"
   probe=$(mktemp -d)
   printf '%s\n' 'Release signer check' > "$probe/check.txt"
   gpg --local-user "${SIGNING_FINGERPRINT}!" --detach-sign "$probe/check.txt"
   gpg --homedir "$probe" --import "$GNUPGHOME/release-public.asc"
   gpg --homedir "$probe" --status-fd 1 --verify "$probe/check.txt.sig" "$probe/check.txt" > "$probe/status"
   grep -F "[GNUPG:] VALIDSIG $SIGNING_FINGERPRINT " "$probe/status"
   ```

   Retain `release-public.asc` and record the verified fingerprint, its owner
   and approval date independently of the publisher. Store the revocation
   certificate with the owner. For an existing primary key with a signing
   subkey, select the exact signing subkey fingerprint from
   `gpg --list-secret-keys --with-subkey-fingerprint` and test that subkey.
   [GnuPG key management](https://www.gnupg.org/documentation/manuals/gnupg/OpenPGP-Key-Management.html).
4. Populate the following **environment** settings. The App key authorizes
   pushes and Release creation. The OpenPGP key signs the Git tag.

   | Kind | Name | Value |
   | --- | --- | --- |
   | Variable | `RELEASE_APP_CLIENT_ID` | Client ID from the App settings. |
   | Variable | `RELEASE_SIGNING_FINGERPRINT` | Independently approved full uppercase signing-key fingerprint. |
   | Secret | `RELEASE_APP_PRIVATE_KEY` | Contents of the App PEM private key generated for this repository, including its header and footer. |
   | Secret | `RELEASE_SIGNING_KEY` | ASCII-armored, unencrypted OpenPGP secret signing key, including its header and footer. |

   For example, from a trusted shell set `REPO` to the destination
   `OWNER/REPOSITORY`. With a dedicated primary signing key, pipe its export
   directly to GitHub. For a dedicated signing subkey, use
   `--export-secret-subkeys "${SIGNING_FINGERPRINT}!"` in the second command.

   ```sh
   gh secret set RELEASE_APP_PRIVATE_KEY --repo "$REPO" --env release < app-private-key.pem
   gpg --armor --export-secret-keys "$SIGNING_FINGERPRINT" |
     gh secret set RELEASE_SIGNING_KEY --repo "$REPO" --env release
   gh variable set RELEASE_APP_CLIENT_ID --repo "$REPO" --env release --body "$APP_CLIENT_ID"
   gh variable set RELEASE_SIGNING_FINGERPRINT --repo "$REPO" --env release --body "$SIGNING_FINGERPRINT"
   ```

5. Configure the [two tag rulesets](#enforce-and-verify-immutable-tags) under
   the repository's normal settings change process. Verify both are active
   and check their targets, rules and bypass actors before dispatching the
   first release.
6. If your organization or repository restricts allowed actions, check that
   its policy permits `actions/create-github-app-token` at the commit pinned
   in the release workflow. Update the allowlist when that pin changes.

## Use the changelog CLI in another repository

In the consuming workflow's read-only job, use Python 3.10 or later and replace the `ref` placeholder with
the reviewed, full commit SHA of OpenTLV/.github containing the CLI. CI tests
the tools only with the version in [`.python-version`](../.python-version);
maintainers check the minimum versions locally when the tools change. The
candidate checkout stays at the workspace root. The CLI resolves links in its
changelog against the consuming repository and its pinned commit.

```yaml
permissions:
  contents: read
steps:
  - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
    with:
      ref: ${{ github.sha }}
      persist-credentials: false
  - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
    with:
      repository: OpenTLV/.github
      ref: REPLACE_WITH_REVIEWED_FULL_COMMIT_SHA
      path: release-tools
      persist-credentials: false
  - name: Prepare release notes
    env:
      VERSION: ${{ inputs.version }}
    run: |
      python release-tools/scripts/release_notes.py \
        --changelog CHANGELOG.md --version "$VERSION" --output release-notes.md
```

## Run the publisher in another repository

A consuming repository's publication job runs the publisher from the same
pinned checkout of OpenTLV/.github, using Python 3.11 or later for `-P`. Prepare the
job as the [release workflow](../.github/workflows/release.yml) does. Check
out the candidate at the dispatch SHA in the workspace root and check out
the same reviewed tools SHA used by the read-only job into `release-tools/`.
Regenerate the notes in this job before loading the signing credentials:

```sh
set -e
test "$(git rev-parse HEAD)" = "$GITHUB_SHA"
python3 release-tools/scripts/release_notes.py \
  --changelog CHANGELOG.md --version "$VERSION" --output "$RUNNER_TEMP/release-notes.md"
```

Import the signing key into a temporary `GNUPGHOME`. Set the release App's
Git identity. Run
`gh auth setup-git` with the App token in `GH_TOKEN`. Then run:

```sh
PYTHONPATH="$GITHUB_WORKSPACE/release-tools" python3 -B -P -m scripts.publish_release \
  --version "$VERSION" --sha "$GITHUB_SHA" --display-name "$DISPLAY_NAME" \
  --fingerprint "$RELEASE_SIGNING_FINGERPRINT" --notes "$RUNNER_TEMP/release-notes.md"
```

For releases that require asset verification, add `--stage-result FILE`.
The publisher creates a draft or verifies a matching existing release. On
success it writes a JSON object with the numeric release `id`, verified
`tag_oid`, `tag_name`, `name`, `body`, `prerelease` and `draft`.
Stage and verify assets against that ID before publishing. When `draft`
is false, verify the existing assets and leave the published release intact.

`-P` keeps the consuming repository's own `scripts` directory from shadowing
the tools. The publisher reads `GITHUB_REPOSITORY` and publishes through the
`origin` remote. When it stops, it exits with a non-zero status and a message.
These options and environment variables are the supported interface.

## Publish a version

1. **Prepare the changelog in a pull request.** Choose the full
   [SemVer 2.0.0](https://semver.org/spec/v2.0.0.html) version, such as
   `0.1.0-rc.1` or `0.1.0`. Keep `## [Unreleased]` first. Move all
   pending entries, including their category headings, into the next section,
   `## [<version>] - YYYY-MM-DD`. Leave only whitespace between those two
   headings. Use a valid release date and match the proposed tag exactly,
   including any prerelease and build identifiers. Use ATX syntax (`##`) for
   top-level section headings. A dash underline below a paragraph creates a
   Setext heading and stops validation. To put a horizontal rule after prose,
   leave a blank line before it.

   Keep dated sections newest first and define their links at the end of
   `CHANGELOG.md`. Leave a blank line between the final paragraph or list
   and the reference definitions. The definitions can then follow one another
   on consecutive lines. Keep release labels in this top-level footer because
   definitions inside lists and blockquotes can also bind links in headings.
   The CLI checks the links against the candidate repository
   and the sequence of releases in the file, including the proposed tag.
   Unreleased compares that tag to `HEAD`. Each version compares its
   predecessor to its own tag. The oldest version links to its release page.
   See the [complete changelog example](../CONTRIBUTING.md#changelogs).
   Review and merge the changelog PR into `main`.

2. **Dispatch and validate the candidate.** Dispatch the release workflow
   from `refs/heads/main` with the merged version (without a leading `v`).
   The workflow rejects other refs and checks out the dispatch SHA. Its
   read-only preparation job verifies the checkout and runs the shared CLI
   with `--changelog CHANGELOG.md`, `--version "$VERSION"`, and an output
   path for the notes. Validation works before tag creation and in a shallow
   checkout. All later jobs use this SHA even if `main` advances.

   The Release body contains only the matching section. The CLI preserves
   Markdown and code blocks, expands reference links and images inline, and
   resolves relative links against the candidate SHA. The definition lines
   stay in the changelog. The CLI rejects raw HTML outside code and accepts
   HTML comments such as license headers.

   **Consumer rollout.** Update release rehearsal fixtures and the full-SHA
   pin for OpenTLV/.github together in each consumer. Exercise a first release
   and a subsequent release with their reference definitions. Use the same
   tools pin and candidate SHA before Full CI or Full integration and again
   before signing and creating the tag. Each consumer adopts the contract
   when it updates its pin.
3. **Require Full CI for this commit.** Before creating any new tag, run the
   repository's Full CI for the pinned SHA and require every designated job
   to finish successfully. If CI runs separately, verify the repository,
   workflow identity, `head_sha`, and job conclusions for the candidate run.
   A skipped job, a passing PR check on a different SHA, or missing evidence
   blocks publication.
4. **Regenerate the notes, sign, verify, and push.** The publication job
   checks out the tested SHA and extracts the notes again from its changelog
   with the same tools revision. Serialize publication using a single
   repository-wide concurrency group across versions, with in-progress
   publication allowed to finish. Inside that group, check the remote tag
   first and apply the retry rules below if it exists. Otherwise create a
   signed annotated tag named `v<version>` directly on the pinned commit.
   Verify its signature against the repository's approved fingerprint, then
   inspect the signed tag object's embedded name, target type (`commit`), and
   target SHA. Push just that verified tag, without force.
5. **Publish the GitHub Release.** After confirming the verified tag exists
   on the remote, create the Release against it. Set the title to
   `<display name> <version>` and use the prepared Markdown file as its body.
   With GitHub CLI, use `gh release create` with `--verify-tag`, `--title`,
   and `--notes-file "$RUNNER_TEMP/release-notes.md"`. Add `--prerelease` exactly when the
   version has a SemVer prerelease component. [GitHub CLI release reference](https://cli.github.com/manual/gh_release_create).

## Retry an interrupted publication

Use **Re-run failed jobs** on the original release run within 30 days of its
initial run to retain the version and dispatch SHA even if `main` has advanced.
[Re-running workflows and jobs](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs).
Under the same concurrency
group, read the remote state again, including after an ambiguous push or API
response. An access or network error leaves that state unknown and stops the run.
The publisher reads the remote tag again after pushing it. It checks that the
fetched tag matches the listed one, and checks the tag once more after the
Release is confirmed. If the tag no longer names the verified object, the
publisher stops and reports the conflict for maintainer review.

After running `gh release create`, the publisher checks the releases list
immediately. If GitHub returns the list but omits the new release, the
publisher repeats the lookup with increasing delays totaling up to 62 seconds.
Once the release appears, it verifies the stored metadata against the candidate.

| Remote state | Workflow action |
| --- | --- |
| Tag and Release are absent | Follow the full publication sequence, including the exact-SHA Full CI gate. |
| Tag exists, Release is absent | Fetch the tag object. Verify its signature and approved signer, embedded name, and direct commit target exactly as for a new tag. Reuse the verified tag and publish the missing Release from the original candidate's notes. |
| Tag and published Release exist | Verify the tag, then compare the Release's tag, title, Markdown body, and prerelease flag to the expected values. A match completes the retry. |
| Tag is lightweight, unsigned, signed by an unapproved key, or names a different version or commit | Stop and report the conflict. The existing tag is immutable. |
| Release or remote state conflicts with the expected publication | Stop for maintainer review. Preserve the existing publication. |

## Complete the release milestone

Each release has a `vX.Y.Z` milestone, set up as described in the
[milestone guidance](../CONTRIBUTING.md#milestones). Maintainers manage it
by hand. No workflow or CI check enforces these steps.

- Close an issue as **Completed** only when every mandatory acceptance
  criterion is met. If an optional or deferred check was not run, record that
  in the issue instead of marking it as passed. If required work remains,
  keep the issue open, or narrow its criteria and track the rest in a new issue.
- A completed issue stays in the milestone of the version that delivered it.
  Remove issues closed as **Not planned** or **Duplicate** from the milestone.
- Before the final release, move each unfinished issue to a later milestone,
  or remove its milestone to return it to the backlog.
- Close the milestone only after the final version is
  [published](#publish-a-version) and you have verified its signed tag and
  its GitHub Release title, notes, and cleared prerelease flag. Publishing a
  prerelease leaves the milestone open.
- Keep closed milestones as release history. Do not delete or rename them,
  and do not reassign their issues.

## Signing key rotation

Store the private key in the repository's protected release environment or a
signing service restricted to its publisher. Keep trusted public verification
material independently of the tag being checked. For example, with OpenPGP,
use `git verify-tag --raw`, require successful verification, and match the
verified fingerprint to the approved key. [Git signature verification](https://git-scm.com/docs/git-verify-tag).

Before a planned rotation, finish any interrupted publications whose tags
were signed by the current key. The publisher checks the active fingerprint
when retrying. The owner reviews and records the replacement
fingerprint and its effective date, verifies a test signature, switches the
publisher to the new key, and retires the old private credential. Retain old
public keys and their approval periods for verifying historical releases. For a
suspected compromise, suspend publication, revoke the affected credential, and
review affected tags before resuming with an approved replacement. Existing
tags keep their original signatures.

## Enforce and verify immutable tags

Configure two **Active** tag rulesets. GitHub applies the bypass list to all
rules within one ruleset, so keep creation and immutability in separate rulesets.
[GitHub ruleset controls](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).

| Target | Rules | Bypass actors |
| --- | --- | --- |
| Include all tags, with no exclusions | Restrict updates and restrict deletions | Empty, including for administrators and the release identity |
| Include tag pattern `v*`, with no exclusions | Restrict creations | Only the installed release App, with **Always allow** bypass |

The [immutable tags ruleset](../.github/rulesets/immutable-tags.json) and the
[release tag creation ruleset](../.github/rulesets/create-release-tags.json)
are ready to import into an OpenTLV repository that has the organization
release App installed.
The creation ruleset names that App, `opentlv-release`, by its numeric App ID
`5832221` as an `Integration` bypass actor. The App ID is a public
identifier, not a credential. These files are specific to OpenTLV. Another
App needs its own App ID in the creation ruleset, as in a
[disposable repository](#test-in-a-disposable-repository).

Work from the root of an OpenTLV/.github checkout at a reviewed commit. Set
`REPO` to the repository whose settings you are reviewing, and inspect its
existing rulesets, including inherited ones.

```sh
set -e
endpoint="repos/${REPO:?Set OWNER/REPOSITORY}/rulesets"
gh api --paginate "$endpoint?includes_parents=true&per_page=100" --jq '.[] | [.id,.source,.target,.name] | @tsv'
```

Follow the [repository governance baseline](governance.md) for settings changes.
For each missing ruleset, review the destination and file, create it once,
and record the returned ID. For existing rulesets use their IDs. To create
one in the browser, open **Settings → Rules → Rulesets**, choose
**New ruleset → Import a ruleset** and select the file. Review the imported
target, rules and bypass list, then select **Create**.
[Importing a ruleset](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/managing-rulesets-for-a-repository#importing-a-ruleset).
Alternatively, create it with the API:

```sh
gh api --method POST "$endpoint" --input .github/rulesets/immutable-tags.json --jq .id
gh api --method POST "$endpoint" --input .github/rulesets/create-release-tags.json --jq .id
```

Read each effective ruleset with an account that can inspect bypass actors.
Compare the returned fields to the reviewed files. An omitted
`bypass_actors` field leaves that part unverified.
[GitHub rulesets API](https://docs.github.com/en/rest/repos/rules#get-a-repository-ruleset).

```sh
for id in "${IMMUTABLE_RULESET_ID:?Set immutable tags ruleset ID}" "${CREATION_RULESET_ID:?Set release creation ruleset ID}"; do
  gh api "$endpoint/$id?includes_parents=true" --jq '{name,target,enforcement,conditions,rules,bypass_actors}'
done
```

## Test in a disposable repository

Repositories can rehearse their setup on a disposable remote. Run the exercises that
intentionally create conflicting tags, force-update tags or delete tags on
an authorized disposable remote.

1. Create a new empty repository under an account or organization where you can
   administer Actions, environments, Apps and tag rulesets. On GitHub Free use
   a public repository and public test data. For example, with `TEST_REPO` set
   to the new `OWNER/NAME` and the reviewed release implementation committed
   in your checkout, the following commands create and seed it. Confirm its
   default branch is `main`, enable Actions and apply the same branch protections.

   ```sh
   gh repo create "$TEST_REPO" --public
   git push "https://github.com/$TEST_REPO.git" HEAD:refs/heads/main
   ```

2. Set `REPO="$TEST_REPO"` for the [publisher setup](#set-up-the-opentlvgithub-publisher)
   and ruleset commands above. Configure the disposable repository with
   a separate test App, signing key and `release` environment. Install this App
   only on the disposable repository. Apply the immutable tags ruleset
   unchanged. For the creation ruleset, write a copy with the test App's own
   numeric App ID, apply that copy, and verify both active tag rules.

   ```sh
   set -e
   mkdir -p .cache
   jq -e --arg id "${TEST_APP_ID:?Set the test App's numeric App ID}" \
     '($id | select(test("^[1-9][0-9]*$")) | tonumber) as $app | .bypass_actors[0].actor_id = $app' \
     .github/rulesets/create-release-tags.json > .cache/create-release-tags.json
   ```

3. Use `gh workflow run release.yml --repo "$TEST_REPO" --ref main -f version="$VERSION"`
   for each dispatch from `main`. Set `VERSION` to the prepared version and
   change `--ref` for the branch rejection exercise. Target the same repository
   with `gh run view "$RUN_ID" --repo "$TEST_REPO"` to inspect the result.
   Run the exercises below against the disposable remote. Retain the
   repository name, run IDs, candidate SHAs, ruleset IDs, actor identities
   and remote tag object IDs with the outcomes.

| Exercise | Expected evidence |
| --- | --- |
| Put an empty Unreleased section above a dated `0.1.0-rc.1` section with a relative link and the first-release footer on `main`. Dispatch that version. | Both Full CI jobs succeed for the dispatch SHA. The annotated tag verifies against the test key and points directly to the candidate. The published Release is a prerelease, has the configured title and matches the extracted notes, including working links. |
| Add a dated `0.1.0` section between Unreleased and the prerelease, update the footer, and dispatch the stable version. | Both jobs pass again on the new SHA. The verified tag is `v0.1.0` and the Release has `prerelease: false`. |
| Hold a candidate at the disposable `release` environment (for example, enable a required reviewer). Merge a harmless workflow-file edit to `main`, then approve the waiting publication. | The App can create the signed tag on the original dispatch SHA. The tag and notes still match the candidate. |
| Re-run a successful release. For the interrupted case, use the test App and approved test key to seed a correctly signed tag on a fresh candidate without creating a Release. Dispatch the corresponding version. | Both paths succeed with the original tag object ID. The tag-only case publishes the expected Release body and flags. |
| Dispatch from another branch, with pending Unreleased entries, with a mismatched dated section or incorrect comparison link, and with a deliberately failing Full CI check, each using an unused version. | Publication never runs. Each candidate's tag and Release remain absent. |
| Prepare another candidate whose tag already exists at a different commit or with an unapproved signer, using the test App in the disposable setup. | Publication fails and the original tag object ID remains unchanged. |
| As an ordinary writer, try creating an unused `v*` tag and a nonrelease tag such as `qa/nested`. | Only the nonrelease tag can be created. The successful release run establishes that the App can create `v*` tags. |
| As the ordinary writer and the test release App, attempt a forced update to a different object and a deletion of both a release tag and `qa/nested`. | Rule insights show server-side rejections for all eight operations. The original remote object IDs still match. |

For each published version, inspect the Release in the disposable repository.
Use a fresh verification checkout and a keyring containing the independently
retained test public key. Compare the signer fingerprint, embedded tag name,
direct target type (`commit`), and target SHA with the expected values. Record
the remote tag object ID alongside the rehearsal results.

```sh
set -e
tag="v${VERSION:?Set the tested version}"
test_url="https://github.com/${TEST_REPO:?Set the disposable OWNER/NAME}.git"
gh release view "$tag" --repo "$TEST_REPO" --json tagName,name,body,isDraft,isPrerelease
checkout=$(mktemp -d)
git clone --no-tags "$test_url" "$checkout"
git -C "$checkout" fetch "$test_url" "refs/tags/$tag:refs/tags/$tag"
git -C "$checkout" verify-tag --raw "$tag"
git -C "$checkout" cat-file -p "refs/tags/$tag"
git ls-remote --refs "$test_url" "refs/tags/$tag"
```

## Example promotion from prerelease to stable

To promote a prerelease, keep its published changelog section intact and add a
stable section above it, including any fixes made since the prerelease.

For example, in OpenTLV/.github the heading `## [0.1.0-rc.1] - 2026-11-19`
produced tag `v0.1.0-rc.1` and a GitHub prerelease titled
`OpenTLV community defaults 0.1.0-rc.1`. Its promotion added this section,
including a fix made after the prerelease:

```markdown
## [0.1.0] - 2026-11-19

### Fixed

- Retry release verification when GitHub takes time to list a newly published release. (#69)

### Changed

- Promote `0.1.0-rc.1` to stable.
```

Full CI ran on the new `main` commit that contains this stable section. The
workflow then signed `v0.1.0` on that commit and published
`OpenTLV community defaults 0.1.0` as a stable Release with the entries above.
[Issue #69](https://github.com/OpenTLV/.github/issues/69) records the
verification of both releases.

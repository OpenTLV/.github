# Security policy

## Reporting a vulnerability

Do not publish undisclosed vulnerabilities, exploit details, credentials, tokens,
or personal data in public issues, pull requests, discussions, or profile comments.
Use a private reporting route:

1. Open the affected repository's **Security > Advisories** page and select
   **Report a vulnerability**. For OpenTLV/opentlv, use its
   [private vulnerability report form](https://github.com/OpenTLV/opentlv/security/advisories/new).
2. If the affected repository does not offer private reporting, or the finding
   spans repositories, use the
   [central OpenTLV private report form](https://github.com/OpenTLV/.github/security/advisories/new).
   Name the affected repository in the private report so it can be routed.
3. If GitHub reporting is unavailable or you need a private alternative, email
   [cingelmarekmt@gmail.com](mailto:cingelmarekmt@gmail.com), the organization
   contact maintained by Marek Cingel (@marekcingel).

The responsible organization contact is
[@marekcingel](https://github.com/marekcingel). A GitHub profile is public and
does not provide private direct messaging; do not post a report there or tag the
account in a public issue to disclose details. Use the private forms or email
above. The GitHub forms require sign-in; email does not require a GitHub account.

Private reporting must be enabled separately in each eligible public repository;
this policy does not enable it or guarantee availability for other visibility
types. If neither private form is available, use the email fallback. If you
cannot reach any listed route, retain sensitive details privately rather than
posting publicly. Do not submit vulnerability details to public issues or
GitHub's abuse-reporting service as a substitute for reporting to OpenTLV.

Include the affected repository and revision, affected versions if known,
impact, reproduction steps, and a minimal sanitized proof of concept. Share
only the data needed to investigate. Coordinate publication with maintainers
and avoid testing systems without their owner's authorization.

## Maintainer triage and coordinated disclosure

The affected repository's maintainers own triage and remediation. Keep the
report and reproduction material in the private reporting channel. Confirm the
affected revisions and impact, request missing details privately, and assess
severity and affected components before deciding on a fix.

The designated maintainer is responsible for monitoring central private reports
and the contact mailbox, and coordinating with affected maintainers. Maintain
mailbox and private-report access and notification preferences when maintainers
change. Periodically verify the
reporting routes using the
[setup and verification procedure](https://github.com/OpenTLV/.github/blob/main/docs/adoption.md#private-reporting-routes-and-verification).

For cross-repository findings, coordinate privately with the relevant component
maintainers and share only the information they need. Agree on remediation,
release coordination, and disclosure timing with the reporter where possible.
Publish an advisory describing affected versions, available fixes or mitigations,
and agreed credit when disclosure is appropriate, following the
[disclosure approval rules](#disclosure-review-and-approval). Never copy a
private report into a public tracker as part of routine triage.

## Private security evidence

Maintainers handle three separate documents for each finding:

- **Internal record:** the private report, advisory draft, or mailbox thread
  where OpenTLV maintainers investigate the finding. It holds the full evidence,
  such as reproduction steps, proofs of concept, logs, crash inputs,
  correspondence, approvals, and key dates.
- **Upstream report:** what OpenTLV sends to the maintainers of an affected
  project it does not maintain. It contains only what they need to reproduce
  and fix the issue.
- **Public advisory:** the sanitized text published when disclosure is approved.

Do not reuse one of these as another without a separate review.

Keep evidence confidential. Store it only in the internal record, a private
advisory's temporary private fork, or the contact mailbox. Never place it in
public issues, pull requests, discussions, commits, branches, CI logs or
artifacts, release assets, or links that anyone with the URL can open. A fix or
regression test merged publicly must not reveal more than the planned advisory.
Use synthetic or minimized inputs, and coordinate its timing with disclosure.

Limit access to the maintainers handling the finding and, where needed, the
reporter and affected upstream maintainers. Review collaborators on private
advisories and their forks when maintainers change and when the finding is
closed. Remove access that is no longer needed.

Treat attachments as untrusted. Open proofs of concept, binaries, and crash
inputs only in an isolated environment, and never against systems you are not
authorized to test. Before sharing evidence, remove credentials, personal data,
and unrelated host details. Do not upload evidence to third-party services, such
as public sandboxes, scanners, or paste sites, without maintainer approval.

Retain the internal record while the finding is open and for as long as needed
to verify the fix and answer follow-up questions. After disclosure or closure,
delete working copies outside the internal record, such as local reproductions
and downloaded attachments, unless the record states why a copy is still needed.
Each repository may define stricter local rules.

## Findings in external dependencies

When a finding affects a dependency or other project that OpenTLV does not
maintain, that project's maintainers own the fix. Before anyone contacts them,
a maintainer of the affected OpenTLV repository must explicitly approve the
contact and the upstream report. For central or cross-repository findings, the
designated maintainer approves. Agree with the reporter on what to share and on
credit where possible.

Use the upstream project's published security policy or private reporting
route. If it has none, ask its maintainers privately for a security contact
instead of opening a public issue with details. Send a self-contained report
with the affected component and versions, impact, and a minimal reproduction.
Leave out unrelated findings, internal discussion, and the reporter's identity
unless the reporter consents. Record the route and the date of upstream
notification in the internal record.

An OpenTLV mitigation, such as pinning a version or adding a workaround, can
reveal an upstream issue. Coordinate its public timing with upstream disclosure.

## Disclosure review and approval

For a finding reported upstream, maintainers review disclosure 90 days after
upstream notification by default. For example, a finding reported to a
hypothetical `example-parser` project on 2026-03-02 is reviewed on or after
2026-05-31. At the review, maintainers decide whether to publish, extend the
window, or keep waiting. The window is not a response deadline for upstream or
for OpenTLV, and nothing is published automatically when it ends.

Maintainers may extend the window, for example when upstream is actively fixing
the issue or release coordination needs more time. They may disclose earlier in
coordination with upstream, for example when a fix is released, or when the
issue is already public or exploited and users need mitigation guidance. Record
the reason for each exception in the internal record.

Any public disclosure requires explicit approval from a maintainer of the
affected OpenTLV repository, or from the designated maintainer for central or
cross-repository findings. This covers advisories, public issues, release notes,
and other announcements. Draft the public advisory separately from the internal
record. Before publishing, review it for affected versions, fixes, mitigations,
and credit with consent. Remove exploit details beyond what users need,
credentials, personal data, private correspondence, and unrelated findings.

## Leaked credentials and secret-scanning alerts

Treat an exposed credential as compromised. Handle alert details privately with
the credential owner and repository maintainers. Never paste its value into an
issue, PR, screenshot, log, or test fixture.

1. Review the alert in GitHub's restricted secret-scanning view. Identify the
   provider, owner, affected locations, and exposure scope without copying the
   credential elsewhere. Do not try it against a service.
2. Have the authorized owner revoke the exposed credential promptly, issue a
   replacement if needed, and update affected services through approved secret
   stores. Removing a file does not invalidate the credential; do not rely on
   automatic provider action alone.
3. Review provider audit logs and affected access with the owner. Coordinate
   incident response privately and share only sanitized findings publicly.
4. Remove the value from current files and relevant artifacts through the normal
   reviewed change process. History rewriting, force pushes, and protection
   bypasses require separate approval and are not the default remediation.
5. Close the alert with an accurate resolution after remediation. For a false
   positive, establish that the match is not a usable credential and record a
   sanitized explanation. Do not dismiss a real exposure just to unblock CI or
   because the value was removed from the latest file.

Investigate push-protection blocks privately before retrying. Never bypass a
block to publish a real credential. Justified false-positive exceptions must
follow approved repository policy and be recorded without the matched value.

GitHub's [alert remediation guidance](https://docs.github.com/en/code-security/how-tos/manage-security-alerts/manage-secret-scanning-alerts/resolving-alerts)
describes alert resolution controls. Setup and safe verification are documented
in the shared [adoption guide](https://github.com/OpenTLV/.github/blob/main/docs/adoption.md).

## Supported versions and response

Each repository defines supported releases and security updates locally.
Without a published support table, no release support or response deadline is
promised. The disclosure review window above does not change this.
Maintainers assess reports, agree on remediation and disclosure where
possible, and credit reporters with their consent.

Maintainer setup and verification:
<https://github.com/OpenTLV/.github/blob/main/docs/adoption.md>.

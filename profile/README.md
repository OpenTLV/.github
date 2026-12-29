# OpenTLV

**OpenTLV helps you read and write type-length-value (TLV) data correctly, and
check that other implementations do too.**

It is for C and C++ developers who work with binary formats and protocols, and
for maintainers of TLV libraries in any language who want documented test cases
and reproducible results.

[Run a Library example](https://github.com/OpenTLV/opentlv/blob/main/README.md#run-the-examples)
· [Read the documentation](https://github.com/OpenTLV/opentlv/blob/main/README.md)
· [Download a release](https://github.com/OpenTLV/opentlv/releases/latest)

[![Library checks on main](https://github.com/OpenTLV/opentlv/actions/workflows/main.yml/badge.svg?branch=main)](https://github.com/OpenTLV/opentlv/actions/workflows/main.yml?query=branch%3Amain)
[![Fixed TLV conformance on main](https://github.com/OpenTLV/opentlv-testlab/actions/workflows/fixed-e2e.yml/badge.svg?branch=main)](https://github.com/OpenTLV/opentlv-testlab/actions/workflows/fixed-e2e.yml?query=branch%3Amain)

The badges and documentation links follow the `main` branches, which can be ahead
of the latest release. Each release includes the documentation that matches it.

## Projects

### Read or write TLV data

[Library](https://github.com/OpenTLV/opentlv) reads and writes flat and nested
TLV data in C99 and C++17, and provides an editable Document model.
[Build and install it](https://github.com/OpenTLV/opentlv/blob/main/README.md#build-and-install),
then [run the examples](https://github.com/OpenTLV/opentlv/blob/main/README.md#run-the-examples).

### Browse documented test cases

[Corpus](https://github.com/OpenTLV/opentlv-corpus) publishes conformance cases
as JSON, each with a stated rationale for its expected result. Browse the
[Fixed TLV cases](https://github.com/OpenTLV/opentlv-corpus/tree/main/fixed/cases)
or read their [contract](https://github.com/OpenTLV/opentlv-corpus/blob/main/fixed/README.md).

### Evaluate an implementation

[Probe](https://github.com/OpenTLV/opentlv-probe) runs Corpus cases against your
implementation and writes a JSON report. Connect it with an adapter that follows
the [adapter protocol](https://github.com/OpenTLV/opentlv-probe/blob/main/docs/adapter-protocol.md),
then see [how to run Probe](https://github.com/OpenTLV/opentlv-probe/blob/main/README.md#usage).

### Reproduce a pinned run

[TestLab](https://github.com/OpenTLV/opentlv-testlab) holds the adapters for the
Library and third-party implementations, and records the results of pinned runs.
To repeat the Library run,
[build TestLab from a clean checkout](https://github.com/OpenTLV/opentlv-testlab/blob/main/docs/dependencies.md#build-from-a-clean-checkout),
then follow the
[Fixed TLV run](https://github.com/OpenTLV/opentlv-testlab/blob/main/docs/fixed-execution.md).

### How the test projects work together

Corpus defines the cases and expected results. Probe sends each input to an
adapter and compares what it reports with the expected result. TestLab supplies
the adapters and pins the exact versions, so that a run can be repeated.

The aim is to find defects in TLV implementations, including our own, and
[report confirmed ones to their maintainers](https://github.com/OpenTLV/opentlv-testlab/blob/main/docs/reporting.md)
with a minimal reproduction.

### Work on OpenTLV itself

- [Workspace](https://github.com/OpenTLV/opentlv-workspace) sets up the project
  checkouts and verifies their integration at pinned revisions.
- [Community defaults](https://github.com/OpenTLV/.github) provides the shared
  policies, issue forms and repository adoption guides.

## Library formats

The Library supports these formats. Each guide states the exact limits.

- [Fixed TLV](https://github.com/OpenTLV/opentlv/blob/main/docs/fixed-tlv.md),
  with configured tag and length widths
- BER-TLV framing, for [reading](https://github.com/OpenTLV/opentlv/blob/main/docs/ber-reading.md)
  and [writing](https://github.com/OpenTLV/opentlv/blob/main/docs/ber-writing.md),
  without decoding ASN.1 values
- [Custom formats](https://github.com/OpenTLV/opentlv/blob/main/docs/format-core.md#custom-operations),
  defined by operations that you supply

The `main` branch can support more than the published version. Check the
[latest release](https://github.com/OpenTLV/opentlv/releases/latest) for what it
includes.

## Conformance coverage

Library support for a format does not mean that published tests cover it.

- Corpus lists its cases for [Fixed TLV](https://github.com/OpenTLV/opentlv-corpus/blob/main/README.md#fixed-tlv)
  and [BER-TLV](https://github.com/OpenTLV/opentlv-corpus/blob/main/README.md#ber-tlv).
  The [latest Corpus release](https://github.com/OpenTLV/opentlv-corpus/releases/latest)
  can contain fewer.
- TestLab records [which cases ran against each implementation](https://github.com/OpenTLV/opentlv-testlab/blob/main/README.md#status),
  with the results. A case in Corpus is not a result until TestLab has run it. The
  [latest TestLab release](https://github.com/OpenTLV/opentlv-testlab/releases/latest)
  holds the published results.

## Get involved

- Ask a usage question in [OpenTLV Q&A](https://github.com/OpenTLV/opentlv/discussions/categories/q-a).
- Report a bug or propose a change in the affected project's issue tracker, after
  reading the [contribution guidelines](https://github.com/OpenTLV/.github/blob/main/CONTRIBUTING.md)
  and [code of conduct](https://github.com/OpenTLV/.github/blob/main/CODE_OF_CONDUCT.md).
- Report a vulnerability privately, as the
  [security policy](https://github.com/OpenTLV/.github/blob/main/SECURITY.md) describes.

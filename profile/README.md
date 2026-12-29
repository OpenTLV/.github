# OpenTLV

**OpenTLV helps you read and write type-length-value (TLV) data correctly, and
check that other implementations do too.**

It is for C and C++ developers who work with binary formats and protocols, and
for maintainers of TLV libraries in any language who want reviewed test cases
and reproducible results.

[Run a Library example](https://github.com/OpenTLV/opentlv/blob/v0.3.0/README.md#run-the-examples)
· [Read the documentation](https://github.com/OpenTLV/opentlv/blob/v0.3.0/README.md)
· [Download a release](https://github.com/OpenTLV/opentlv/releases/latest)

[![Library checks on main](https://github.com/OpenTLV/opentlv/actions/workflows/main.yml/badge.svg?branch=main)](https://github.com/OpenTLV/opentlv/actions/workflows/main.yml?query=branch%3Amain)
[![Fixed TLV conformance on main](https://github.com/OpenTLV/opentlv-testlab/actions/workflows/fixed-e2e.yml/badge.svg?branch=main)](https://github.com/OpenTLV/opentlv-testlab/actions/workflows/fixed-e2e.yml?query=branch%3Amain)

The badges show the latest checks on the development branches, not the state of
a release.

## Projects

### Read or write TLV data

[Library](https://github.com/OpenTLV/opentlv) reads and writes flat and nested
TLV data in C99 and C++17, and provides an editable Document model.
[Build and install it](https://github.com/OpenTLV/opentlv/blob/v0.3.0/README.md#build-and-install),
then [run the examples](https://github.com/OpenTLV/opentlv/blob/v0.3.0/README.md#run-the-examples).

### Browse reviewed test cases

[Corpus](https://github.com/OpenTLV/opentlv-corpus) publishes conformance cases
as JSON, with the format contracts that justify each expected result. Browse the
[Fixed TLV cases](https://github.com/OpenTLV/opentlv-corpus/tree/v0.2.0/fixed/cases)
or read their [contract](https://github.com/OpenTLV/opentlv-corpus/blob/v0.2.0/fixed/README.md).

### Evaluate an implementation

[Probe](https://github.com/OpenTLV/opentlv-probe) runs Corpus cases against your
implementation and writes a JSON report. Connect it with an adapter that follows
the [adapter protocol](https://github.com/OpenTLV/opentlv-probe/blob/v0.1.0/docs/adapter-protocol.md),
then see [how to run Probe](https://github.com/OpenTLV/opentlv-probe/blob/v0.1.0/README.md#usage).

### Reproduce a published run

[TestLab](https://github.com/OpenTLV/opentlv-testlab) holds the adapters for the
Library and third-party implementations, and records the results of pinned runs.
To repeat the Library run,
[build TestLab from a clean checkout](https://github.com/OpenTLV/opentlv-testlab/blob/v0.2.0/docs/dependencies.md#build-from-a-clean-checkout)
of `v0.2.0`, then follow the
[Fixed TLV run](https://github.com/OpenTLV/opentlv-testlab/blob/v0.2.0/docs/fixed-execution.md).

### How the test projects work together

Corpus defines the cases and expected results. Probe sends each input to an
adapter and compares what it reports with the expected result. TestLab supplies
the adapters and pins the exact versions, so that a run can be repeated.

### Work on OpenTLV itself

- [Workspace](https://github.com/OpenTLV/opentlv-workspace) sets up the project
  checkouts and verifies their integration at reviewed revisions.
- [Community defaults](https://github.com/OpenTLV/.github) provides the shared
  policies, issue forms and repository adoption guides.

## Library formats

[Library v0.3.0](https://github.com/OpenTLV/opentlv/releases/tag/v0.3.0) supports
these formats. Each guide states the exact limits.

- [Fixed TLV](https://github.com/OpenTLV/opentlv/blob/v0.3.0/docs/fixed-tlv.md),
  with configured tag and length widths
- [BER-TLV framing](https://github.com/OpenTLV/opentlv/blob/v0.3.0/docs/ber.md),
  with definite lengths and without decoding ASN.1 values
- [Custom formats](https://github.com/OpenTLV/opentlv/blob/v0.3.0/docs/format-core.md#custom-operations),
  defined by operations that you supply

Not yet released: the `main` branch adds
[indefinite BER lengths](https://github.com/OpenTLV/opentlv/blob/main/docs/ber-v0.4.md).

## Conformance coverage

Library support for a format does not mean that published tests cover it. The
latest Corpus and TestLab releases cover Fixed TLV decoding only:

- [Corpus v0.2.0 coverage](https://github.com/OpenTLV/opentlv-corpus/blob/v0.2.0/docs/fixed-coverage.md)
  lists the published cases.
- [TestLab v0.2.0 results](https://github.com/OpenTLV/opentlv-testlab/blob/v0.2.0/README.md#status)
  show what ran against each implementation. The Library run used Library v0.2.0,
  not v0.3.0.

Not yet released: the Corpus `main` branch adds
[BER-TLV](https://github.com/OpenTLV/opentlv-corpus/blob/main/README.md#ber-tlv)
and [further Fixed TLV](https://github.com/OpenTLV/opentlv-corpus/blob/main/README.md#fixed-tlv)
cases.

## Get involved

- Ask a usage question in [OpenTLV Q&A](https://github.com/OpenTLV/opentlv/discussions/categories/q-a).
- Report a bug or propose a change in the affected project's issue tracker, after
  reading the [contribution guidelines](https://github.com/OpenTLV/.github/blob/main/CONTRIBUTING.md)
  and [code of conduct](https://github.com/OpenTLV/.github/blob/main/CODE_OF_CONDUCT.md).
- Report a vulnerability privately, as the
  [security policy](https://github.com/OpenTLV/.github/blob/main/SECURITY.md) describes.

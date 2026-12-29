# OpenTLV

OpenTLV is an open-source initiative for processing TLV (type-length-value) data.
It provides a C99 library with C++17 headers for Fixed TLV, BER-TLV framing and
custom wire formats, along with conformance cases and tools for testing TLV
implementations.

## Projects

- [Library](https://github.com/OpenTLV/opentlv) reads and writes flat and nested TLV data in C99 and C++17, and provides an editable Document model. See the [supported formats](#library-formats).
- [Corpus](https://github.com/OpenTLV/opentlv-corpus) publishes reviewed conformance cases, the format contracts behind them, and their JSON Schemas.
- [Probe](https://github.com/OpenTLV/opentlv-probe) runs Corpus cases through an adapter, evaluates the observations against the expected results, and writes a JSON report.
- [TestLab](https://github.com/OpenTLV/opentlv-testlab) connects the Library and third-party TLV implementations to Probe through adapters, and records the results of pinned runs.
- [Workspace](https://github.com/OpenTLV/opentlv-workspace) sets up the project checkouts and verifies their integration at reviewed revisions.
- [Community defaults](https://github.com/OpenTLV/.github) provides the contribution and reporting policies, issue forms, and repository adoption guides.

## Library formats

The [v0.3.0 release](https://github.com/OpenTLV/opentlv/releases/tag/v0.3.0)
supports these formats in C99 and C++17:

| Format | Support in v0.3.0 |
| --- | --- |
| [Fixed TLV](https://github.com/OpenTLV/opentlv/blob/v0.3.0/docs/fixed-tlv.md) | Tag and length fields with configured widths, and big-endian or little-endian lengths |
| [BER-TLV framing](https://github.com/OpenTLV/opentlv/blob/v0.3.0/docs/ber.md) | Definite lengths, with tag numbers up to 16383 and values up to 65535 octets |
| [Custom formats](https://github.com/OpenTLV/opentlv/blob/v0.3.0/docs/format-core.md#custom-operations) | Wire formats defined by caller-supplied operations |

All three work with [flat and nested reading and writing](https://github.com/OpenTLV/opentlv/blob/v0.3.0/docs/structural-io.md#generic-format-cursors)
and the [Document model](https://github.com/OpenTLV/opentlv/blob/v0.3.0/docs/document.md).
BER support covers framing only: values stay opaque bytes, and the Library does
not decode ASN.1 types.

The `main` branch contains unreleased work on
[mixed definite and indefinite BER lengths](https://github.com/OpenTLV/opentlv/blob/main/docs/ber-v0.4.md).

## Conformance coverage

Library support for a format does not imply conformance coverage. The latest
releases of Corpus and TestLab cover Fixed TLV decoding only:

- [Corpus v0.2.0](https://github.com/OpenTLV/opentlv-corpus/blob/v0.2.0/docs/fixed-coverage.md)
  contains 282 Fixed TLV decode cases.
- [TestLab v0.2.0](https://github.com/OpenTLV/opentlv-testlab/blob/v0.2.0/README.md#status)
  records which of those cases ran against each implementation, with the results
  and the pinned versions. Its Library run used v0.2.0.

There are no published BER or custom-format cases yet.

## Get involved

Read our [contribution guidelines](https://github.com/OpenTLV/.github/blob/main/CONTRIBUTING.md)
and [code of conduct](https://github.com/OpenTLV/.github/blob/main/CODE_OF_CONDUCT.md).
Use the relevant project's issue tracker for proposals and reproducible bugs.
For sensitive findings, follow the
[security policy](https://github.com/OpenTLV/.github/blob/main/SECURITY.md).

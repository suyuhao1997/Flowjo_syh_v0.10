# Flowjo_syh_v0.11

Codex skill for local FlowJo WSP/FCS gate audits and browser-free Layout preparation.

v0.11 removes the automatic FlowJo launcher. `scripts/layout.py` can prepare a separate WSP or reuse verified native PDFs, but it never starts FlowJo or a browser. New FlowJo-native PDFs require a separate export in the installed desktop application. The original v0.10 remains in the repository for reference; use v0.11 for new work.

## Install

Copy `flowjo-syh-v0-11/` into the Codex skills directory. For gate recalculation, use a compatible local Python environment with FlowKit, FlowIO, pandas and lxml. The Layout preparation script needs lxml. Start a new Codex session and invoke `$flowjo-syh-v0-11`.

## Scope

- Review workspace groups, samples and sample-specific gates with explicitly supplied FCS files.
- Export gate counts and percentages with denominators and provenance when compatible FlowKit dependencies are available.
- Prepare a separate WSP for Layout Editor batching without launching an application.
- Reuse existing native PDF exports only after input hashes and the layout identity match.

See [the workflow](flowjo-syh-v0-11/references/workflow.md) for commands and limitations. No study data, credentials, FlowJo binaries or activation files are included.


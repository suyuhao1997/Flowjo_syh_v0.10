# Flowjo_syh_v0.10

A Codex skill for FlowJo workspace import, flow cytometry gate audits, GatingML analysis and native Layout Editor PDF export.

用于 FlowJo 工作区导入、流式细胞圈门核对、逐样本比例计算和高清 Layout 导出的 Codex 技能。使用已安装的 FlowJo，无需安装 FlowJo 插件。

## Install

Copy the [flowjo-syh-v0-10](flowjo-syh-v0-10/) folder into your Codex skills directory. Use a local Python environment with FlowKit, FlowIO, pandas and lxml. A compatible example is Python 3.13 with `python -m pip install flowkit==1.3.2`. Start a new session and invoke `$flowjo-syh-v0-10`.

## Use

- Review group membership and sample-specific gates from a FlowJo 10 WSP and explicitly supplied FCS files.
- Export counts, full population paths, parent percentages, total percentages, package versions and file checksums.
- Use a trusted, linked workspace with an existing layout and the locally installed FlowJo executable for native PDF exports. The command-line wrapper was tested on Windows. It does not install or distribute FlowJo.
- Review the [workflow and examples](flowjo-syh-v0-10/references/workflow.md) before comparing analyses.

This independent skill supports a subset of FlowJo workspaces via FlowKit. Confirm compatibility against your desktop analysis, especially for custom nodes or transforms. No study data, credentials, software binaries or activation files are included.


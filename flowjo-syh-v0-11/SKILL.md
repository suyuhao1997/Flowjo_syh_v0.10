---
name: flowjo-syh-v0-11
description: Import FlowJo workspaces (.wsp) with matching FCS files, check groups and sample-specific gates, reuse GatingML, audit counts and denominators, and prepare Layout workspaces without launching FlowJo or a browser. 用于流式细胞术工作区导入、逐样本圈门复核和无启动的 Layout 准备。
metadata:
  version: "0.11"
---

# Flowjo_syh_v0.11

## Select the workflow

- For a saved workspace, inspect the sample names, groups and populated layouts before opening event data. Use `python scripts/workspace.py --wsp study.wsp --list`. A WSP stores analysis definitions. Supply the matching FCS files for recalculation.
- For counts, read [the workflow](references/workflow.md) and use `scripts/workspace.py`. Preserve per-sample gates, full population paths, sample IDs and direct parent counts. Only compare percentages after matching numerators and denominators. Report discrepancies before combining results.
- Work locally without launching FlowJo or a browser. Use workspace.py for counts and reuse verified native Layout PDFs only when the gates and inputs are unchanged. Do not launch software for probing, validation, or PPT formatting.
- For a new layout see [native export](references/workflow.md#native-export). The helper only prepares a separate WSP; it never starts FlowJo. The old --run-native, --exe and --timeout options are removed. A fresh FlowJo-native PDF requires a separate desktop export outside this skill. Do not claim that a prepared WSP is a rendered PDF, close user tabs, or label a non-native plot as a FlowJo export.
- For FCS alone, inspect detector names, stains, transforms, compensation and controls. Establish a reviewed gate strategy first. If rebuilding a workspace, keep the source and the reconstruction distinct, and compare every gate against the baseline. Prefer a native table export as a second check when available. A saved or cached count is not an independent recount.
- Keep acquisition stability, singlets, viability and phenotype checks aligned with the measured markers. State when controls or lineage markers are missing. Label ambiguous populations as phenotypes. Never infer a marker from the label of an example figure.
- Treat research files, workspaces, manifests and logs as local inputs. Publish only materials the user explicitly requests. No credentials or network services are required for local analysis.



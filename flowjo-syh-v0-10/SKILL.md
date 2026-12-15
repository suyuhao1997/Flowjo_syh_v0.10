---
name: flowjo-syh-v0-10
description: Import FlowJo workspaces (.wsp) with matching FCS files, check groups and sample-specific gates, reuse GatingML, audit counts and denominators, or export high-resolution plots through the user's installed FlowJo Layout Editor. 用于流式细胞术工作区导入、逐样本圈门复核和高清 Layout 导出。
metadata:
  version: "0.10"
---

# Flowjo_syh_v0.10

## Select the workflow

- For a saved workspace, inspect the sample names, groups and populated layouts before opening event data. Use `python scripts/workspace.py --wsp study.wsp --list`. A WSP stores analysis definitions. Supply the matching FCS files for recalculation.
- For counts, read [the workflow](references/workflow.md) and use `scripts/workspace.py`. Preserve per-sample gates, full population paths, sample IDs and direct parent counts. Only compare percentages after matching numerators and denominators. Report discrepancies before combining results.
- For a FlowJo Layout export, use the user's installed desktop FlowJo. Prefer its matching local command-line launcher for a trusted, preconfigured WSP. See [native export](references/workflow.md#native-export). Do not install a different FlowJo version or a plugin to run the workflow. FlowKit's plots and a native FlowJo export have distinct provenance.
- For FCS alone, inspect detector names, stains, transforms, compensation and controls. Establish a reviewed gate strategy first. If rebuilding a workspace, keep the source and the reconstruction distinct, and compare every gate against the baseline. Prefer a native table export as a second check when available. A saved or cached count is not an independent recount.
- Keep acquisition stability, singlets, viability and phenotype checks aligned with the measured markers. State when controls or lineage markers are missing. Label ambiguous populations as phenotypes. Never infer a marker from the label of an example figure.
- Treat research files, workspaces, manifests and logs as local inputs. Publish only materials the user explicitly requests. No credentials or network services are required for local analysis.


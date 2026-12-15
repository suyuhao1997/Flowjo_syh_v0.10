# Workspace review

Use Python 3.11 or newer with FlowKit, FlowIO, pandas and lxml in an isolated environment. The test environment used Python 3.13 and FlowKit 1.3.2. Use the existing compatible environment when available. On Windows, an environment beside the skill can be invoked with `.venv\Scripts\python.exe`.

## Recalculate

Run from the skill folder. Replace the example names with local inputs. Choose a fresh results path.

```sh
python scripts/workspace.py --wsp study.wsp --list
python scripts/workspace.py --wsp study.wsp --group "All Samples" --fcs a.fcs b.fcs --out audit
python scripts/workspace.py --gatingml gates.xml --fcs a.fcs b.fcs --out audit-xml
```

The workspace helper uses explicit files and the complete named group. It streams one sample per Workspace instance. Match FCS $FIL to workspace names, using `--filename-as-id` only when the basenames are the intended identities. Resolve collisions or missing records first. Sample aliases should be reviewed, never inferred by order.

Inspect `gates.csv` by sample and full path. The percentages use the immediate parent and all recorded events, respectively. A zero parent leaves the parent percentage blank. For a shared ancestor denominator, recalculate 100 × child count / ancestor count within each sample. Aggregate at the biological replicate level, and retain replicate tubes separately unless explicitly told to combine them. Use `provenance.json` for versions and checksums.

For preprocessing, check PnN detector names, PnS stains, scale and any spillover or unmixing. Never apply the same compensation twice. Preserve negative intensities. Validate the relevant gate boundaries and transforms against the desktop result. Logicle and biexponential coordinates are not interchangeable. If a multidimensional gate cannot be preserved, use sequential intersections with the same conditions and confirm membership. Unsupported custom nodes, plugins and transforms can require the original desktop application.

## Native export

Open a trusted copy in the user's installed FlowJo, ensure the original samples are linked, and verify the active sample group, iteration order, axes and gate overlays. Create a populated Layout Editor page and check one sample before batching. Save a separate workspace. On Windows, supply every local FCS referenced by that WSP, including samples outside the selected layout group.

```sh
python scripts/layout.py --wsp study.wsp --layout "Panel" --fcs a.fcs b.fcs --out native
```

The helper selects a unique locally installed FlowJo command-line executable. If multiple versions are present, pass `--exe` with the path to the matching launcher. The helper prepares a dedicated workspace copy, limits export to the selected layout and runs the native PDF batch. Check the PDF visually, including sample order, pages, density, tick labels, gates and clipping. A PDF header alone cannot confirm success. If the launcher is unavailable, batch to PDF through the installed Layout Editor and verify it directly.

For presentation use, prefer the native PDF. Crop with complete axes, preserve aspect ratio and use sufficient resolution at final size. Keep labels, tables and arrows editable. Explain that a static plot cannot recalculate counts in PowerPoint. Use concise bilingual cell names and the actual marker gates when requested. When independent comparison is required, use an instrument or FlowJo reference report with matching gate paths.

See the [FlowKit Workspace tutorial](https://flowkit.readthedocs.io/en/latest/notebooks/flowkit-tutorial-part06-workspace-class.html) and [FlowJo command-line documentation](https://docs.flowjo.com/flowjo/advanced-features/fj-commandline/).


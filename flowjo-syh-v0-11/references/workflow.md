# Workspace review

Use Python 3.11 or newer with lxml to list a WSP. Recalculation additionally needs FlowKit, FlowIO and pandas in a compatible isolated environment. The earlier test environment used Python 3.13 and FlowKit 1.3.2; recreate it if its Python interpreter has moved or been removed. Use an existing compatible environment when available.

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

Use a trusted WSP with a populated Layout Editor page and linked local samples. Check the active group, iteration order, axes and gate overlays from the WSP. Supply every linked FCS, including samples outside the selected group. Keep research data and export manifests local.

The default never starts FlowJo. For a new output directory it writes layout-copy.wsp only. For a previous native output directory it verifies the SHA-256 hashes of the workspace, samples and PDFs, and checks the layout name before reusing that export. A mismatch stops the operation, with no automatic launcher fallback.

```sh
python scripts/layout.py --wsp study.wsp --layout "Panel" --fcs a.fcs b.fcs --out prepared
python scripts/layout.py --wsp study.wsp --layout "Panel" --fcs a.fcs b.fcs --reuse-from native --out reused
```

This version never calls the FlowJo launcher. The `launchApp` setting in the prepared WSP does not control FlowJo startup behavior; a desktop launch may open a website. Use existing verified native exports, or deliver the prepared WSP with a clear statement that no new native PDF was produced. Do not silently use stale plots for changed gates.

If a fresh FlowJo-native PDF is needed, open the prepared WSP in the installed desktop application and export from its Layout Editor separately. This desktop step can still open a website; the skill makes no browser-free guarantee for manually started FlowJo. Check sample order, PDF page count, density, tick labels, gates and clipping visually. A PDF signature or cache checksum alone cannot establish biological correctness. Keep the PDF and its input provenance for future reuse.

For presentation use, prefer the native PDF. Crop with complete axes, preserve aspect ratio and use sufficient resolution at final size. Keep labels, tables and arrows editable. Explain that a static plot cannot recalculate counts in PowerPoint. Use concise bilingual cell names and the actual marker gates when requested. When independent comparison is required, use an instrument or FlowJo reference report with matching gate paths.

See the [FlowKit Workspace tutorial](https://flowkit.readthedocs.io/en/latest/notebooks/flowkit-tutorial-part06-workspace-class.html) and [FlowJo command-line documentation](https://docs.flowjo.com/flowjo/advanced-features/fj-commandline/).



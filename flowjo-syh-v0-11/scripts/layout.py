"""Prepare a FlowJo Layout or reuse verified PDFs without launching an app."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import url2pathname
from lxml import etree as ET


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fingerprint(wsp, layout, inputs):
    return {"schema": 1, "workspace": digest(wsp), "layout": layout,
            "samples": sorted(digest(f) for f in inputs)}


def verified(folder, expected):
    manifest = folder / "layout-manifest.json"
    if not manifest.is_file():
        raise ValueError("No verified native export here. Choose an output folder with a layout-manifest.json.")
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if data.get("inputs") != expected:
        raise ValueError("WSP, layout or FCS changed. Cached figures cannot be reused.")
    files = data.get("pdfs", {})
    if not isinstance(files, dict) or not files:
        raise ValueError("Empty export manifest.")
    for name, sha in files.items():
        pdf = folder / name
        if (Path(name).name != name or pdf.suffix.lower() != ".pdf"
                or pdf.is_symlink() or not pdf.is_file() or digest(pdf) != sha):
            raise ValueError("Invalid or modified PDF in layout cache.")
        with pdf.open("rb") as stream:
            if stream.read(5) != b"%PDF-":
                raise ValueError("Missing PDF signature.")
    return data


def export(args):
    tree = ET.parse(str(args.wsp), ET.XMLParser(no_network=True, resolve_entities=False))
    root = tree.getroot()
    if tree.docinfo.doctype:
        raise ValueError('Use an XML file without a DTD')
    editor = root.find('LayoutEditor')
    if editor is None:
        raise ValueError('No Layout Editor in this workspace')
    layouts = [e for e in editor.findall('Layout') if e.get('name') == args.layout]
    if len(layouts) != 1 or not layouts[0].findall('.//ChartData'):
        raise ValueError('Select a unique, populated layout')
    layout = layouts[0]
    settings = layout.find('BatchSettings')
    if settings is None:
        raise ValueError('Set up Layout Editor batching in the desktop application first')
    allowed = {x.resolve(strict=True) for x in args.fcs}
    samples = root.findall('SampleList/Sample/DataSet')
    if not samples:
        raise ValueError('Workspace has no linked FCS samples')
    linked = set()
    for item in samples:
        ref = urlsplit(item.get('uri', ''))
        if ref.scheme != 'file' or ref.netloc not in ('', 'localhost') or ref.path.startswith('//'):
            raise ValueError('Relink all samples to local files in FlowJo first')
        f = Path(url2pathname(ref.path)).resolve(strict=True)
        if f not in allowed:
            raise ValueError('File outside supplied FCS list: ' + f.name)
        linked.add(f)
    dest = args.out.resolve()
    identity = fingerprint(args.wsp, args.layout, linked)
    record = dest / "layout-manifest.json"
    if dest.exists():
        if args.reuse_from:
            raise FileExistsError("Choose a fresh output folder. No app started.")
        cache = verified(dest, identity)
        for name in cache["pdfs"]:
            print("Reusing verified native PDF:", dest / name)
        return
    if args.reuse_from:
        src = args.reuse_from.resolve(strict=True)
        cache = verified(src, identity)
        dest.mkdir(parents=True, exist_ok=False)
        for name in cache["pdfs"]:
            shutil.copyfile(src / name, dest / name)
            if digest(dest / name) != cache["pdfs"][name]:
                raise ValueError("Copied PDF did not pass verification.")
            print("Reused native PDF:", dest / name)
        record.write_text(json.dumps(cache, indent=2), encoding="utf-8")
        return
    # Keep batch writes in a fresh directory. Never save over the supplied WSP.
    for node in list(editor.findall('Layout')):
        if node is not layout:
            editor.remove(node)
    for key in ('Scripts', 'Exports', 'TableEditor'):
        for element in root.findall(key):
            root.remove(element)
    root.attrib.pop('nonAutoSaveFileName', None)
    dest.mkdir(parents=True, exist_ok=False)
    editor.set('current', 'Panel')
    layout.attrib.update(dict(name='Panel', outputFile=(dest/'Panel').as_uri()))
    settings.attrib.update(dict(destination='toPDF', commandLineBatch='1', name='Panel', launchApp='0'))
    wsp = dest/'layout-copy.wsp'
    tree.write(str(wsp), encoding='UTF-8', xml_declaration=True)
    print("PREPARED ONLY. No FlowJo or browser launched. No PDF rendered:", wsp)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--wsp', type=Path, required=True)
    p.add_argument('--layout', required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--fcs', type=Path, nargs='+', required=True)
    p.add_argument('--reuse-from', type=Path, help='Copy verified PDF(s) from a prior native output directory')
    export(p.parse_args())



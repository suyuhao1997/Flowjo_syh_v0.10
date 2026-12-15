"""Batch a preconfigured FlowJo 10 Layout to PDF using the installed desktop application."""
import argparse
import os
from pathlib import Path
import subprocess
from urllib.parse import urlsplit
from urllib.request import url2pathname
from lxml import etree as ET


def executable(path):
    if path:
        app = Path(path).resolve(strict=True)
    else:
        choices = set()
        for env in ('ProgramFiles', 'ProgramFiles(x86)'):
            if os.getenv(env):
                choices.update(Path(os.environ[env]).glob('FlowJo*/FlowJo*_CL.exe'))
        if len(choices) != 1:
            raise ValueError('Specify the installed command line launcher with --exe. Candidates: '
                             + ', '.join(map(str, sorted(choices))))
        app = next(iter(choices))
    if not app.is_file():
        raise ValueError('Invalid launcher')
    return app


def export(args):
    exe = executable(args.exe)
    tree = ET.parse(str(args.wsp), ET.XMLParser(no_network=True, resolve_entities=False))
    root = tree.getroot()
    if tree.docinfo.doctype:
        raise ValueError('Use an XML file without a DTD')
    if args.out.exists():
        raise FileExistsError('Use a new output folder')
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
    for item in samples:
        ref = urlsplit(item.get('uri', ''))
        if ref.scheme != 'file' or ref.netloc not in ('', 'localhost') or ref.path.startswith('//'):
            raise ValueError('Relink all samples to local files in FlowJo first')
        f = Path(url2pathname(ref.path)).resolve(strict=True)
        if f not in allowed:
            raise ValueError('File outside supplied FCS list: ' + f.name)
    # Keep batch writes in a fresh directory. Never save over the supplied WSP.
    for node in list(editor.findall('Layout')):
        if node is not layout:
            editor.remove(node)
    for key in ('Scripts', 'Exports', 'TableEditor'):
        for element in root.findall(key):
            root.remove(element)
    root.attrib.pop('nonAutoSaveFileName', None)
    dest = args.out.resolve()
    dest.mkdir(parents=True, exist_ok=False)
    editor.set('current', 'Panel')
    layout.attrib.update(dict(name='Panel', outputFile=(dest/'Panel').as_uri()))
    settings.attrib.update(dict(destination='toPDF', commandLineBatch='1', name='Panel', launchApp='0'))
    wsp = dest/'layout-copy.wsp'
    tree.write(str(wsp), encoding='UTF-8', xml_declaration=True)
    subprocess.run([str(exe), str(wsp), '-batch', '-outputFolder', str(dest)],
                   cwd=dest, check=True, timeout=args.timeout, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    pdfs = [f for f in dest.glob('*.pdf') if f.stat().st_size > 100]
    if not pdfs:
        raise RuntimeError('No PDF exported. Review local FlowJo, sample links and batch settings.')
    for f in pdfs:
        with f.open('rb') as h:
            if h.read(5) != b'%PDF-':
                raise ValueError('Invalid PDF: ' + f.name)
        print(f)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exe', type=Path)
    p.add_argument('--wsp', type=Path, required=True)
    p.add_argument('--layout', required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--fcs', type=Path, nargs='+', required=True)
    p.add_argument('--timeout', type=int, default=600)
    export(p.parse_args())


"""Generate the standalone assembly map using KiCad 10 and InteractiveHtmlBom 2.12."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from zipfile import ZipFile
from importlib.metadata import distribution

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / 'KiCad Project'


def main():
    source = json.loads((ROOT / 'AI/history/main-board-documents/assembly-notes/source.json').read_bytes())
    manifest = json.loads((PROJECT / 'production/manifest.json').read_bytes())
    with ZipFile(PROJECT / 'archives/no-vias/Cambridge_640A_no_vias.zip') as archive:
        pcb = archive.read('Cambridge_640A/640A_PowerAmp.kicad_pcb')
    digest = hashlib.sha256(pcb).hexdigest()
    if digest != source['pcb_sha256'] or digest != manifest['pcb_sha256']:
        raise ValueError('Assembly, source and fabrication revisions must match')
    excluded = source['DNP'] + source['pads_without_parts'] + ['H*', 'NT*']
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / '640A_PowerAmp.kicad_pcb'
        path.write_bytes(pcb)
        subprocess.run([sys.executable, '-m', 'InteractiveHtmlBom.generate_interactive_bom',
                        '--no-browser', '--layer-view', 'F', '--highlight-pin1', 'selected',
                        '--blacklist', ','.join(excluded), '--mark-when-checked', 'Placed',
                        '--name-format', 'map', '--no-compression', str(path)],
                       check=True, env=dict(os.environ, INTERACTIVE_HTML_BOM_NO_DISPLAY='1'))
        page = (path.parent / 'bom/map.html').read_text(encoding='utf-8')
    match = re.search(r'^var pcbdata = (.*)$', page, re.M)
    data = json.loads(match[1].rstrip(';'))
    refs = {ref: idx for group in data['bom']['both'] for ref, idx in group}
    required = set(source['position_check']) - set(excluded)
    if set(refs) != required or len(refs) != source['installed_positions']:
        raise ValueError('Map and assembly list disagree')
    for ref, idx in refs.items():
        fp = data['footprints'][idx]
        pads = sorted(tuple(p['pos']) for p in fp['pads'])
        expected = sorted((p['x'], p['y']) for p in source['position_check'][ref]['pads'])
        if fp['ref'] != ref or len(pads) != len(expected) or any(
                abs(x-y) > 0.00001 for a, b in zip(pads, expected) for x, y in zip(a, b)):
            raise ValueError(f'Check pads of {ref}')
    data['metadata'].update(title='Cambridge Azur 640A V1', revision=digest[:8],
                            date=source['date'], company='SSSound13')
    page = page[:match.start(1)] + json.dumps(data, separators=(',', ':')) + ';' + page[match.end(1):]
    dist = distribution('InteractiveHtmlBom')
    license_path = next(f for f in dist.files if f.name == 'LICENSE')
    notice = f'<!-- InteractiveHtmlBom {dist.version}\n{license_path.read_text()}\n-->\n'
    page = page.replace('<html lang="en">', notice + '<html lang="en">', 1)
    page = '\n'.join(line.rstrip() for line in page.splitlines()) + '\n'
    (ROOT / 'doc/ibom.html').write_text(page, encoding='utf-8')
    print(f'PCB {digest[:8]} · verified {len(refs)} components')


if __name__ == '__main__':
    main()

"""own/<name>.krn -> own/<name>.mei with Verovio 6.4.1's Humdrum reader (the JS build the line uses cannot read
Humdrum; the studio's Python verovio can). Run with the studio venv's python:
  <studio venv>/bin/python -I tools/own-mei.py own/<name>.krn"""
import sys
from pathlib import Path
import verovio
src = Path(sys.argv[1]); tk = verovio.toolkit()
if not tk.loadFile(str(src)): sys.exit(f'own-mei: Verovio could not read {src}')
mei = tk.getMEI({'removeIds': False})
dst = src.with_suffix('.mei'); dst.write_text(mei, encoding='utf-8')
print(f'{dst}: {mei.count("<note ")} notes, {len(mei)} bytes (Verovio {tk.getVersion()})')

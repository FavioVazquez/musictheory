"""Design, course ch 9 gate (spanish-tinge, course faae907, on studio 705de39): the band explorer's guiro pads read
"Key 73" and "Key 74", because DRUM_NAMES had no General MIDI Short/Long Guiro and the pad label fell back to `Key ${m}`.
Every General MIDI percussion key (GM 35-81, GM2 27-34 and 82-87) has a name now, and no pad label can read "Key N"."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from studio import i18n

MODULES = Path(__file__).resolve().parents[1] / "src/studio/web/modules/modules.js"


def _names(src: str) -> dict:
    """Each key's English name: DRUM_NAMES holds its catalogue name (modules.drum.<name>, i18n/en/modules.json)."""
    lit = re.search(r"const DRUM_NAMES = (\{.*?\});", src, re.S).group(1)
    r = subprocess.run(["node", "-e", f"process.stdout.write(JSON.stringify({lit}))"], capture_output=True, text=True, check=True)
    return {int(k): i18n.t(f"modules.drum.{v}") for k, v in json.loads(r.stdout).items()}


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_every_percussion_key_has_a_name_and_no_pad_reads_key_n():
    src = MODULES.read_text(encoding="utf-8")
    names = _names(src)
    missing = [m for m in range(27, 88) if not str(names.get(m, "")).strip()]
    assert not missing, f"percussion keys with no name: {missing}"
    assert names[73].startswith("Güiro") and names[74].startswith("Güiro")
    assert "Key ${" not in src, "a pad label can still fall back to 'Key N'"

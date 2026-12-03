"""CH9-F (design's gate f4a176e, course ch 9): FormBlocks wrapped only inside a container under 560 px, so on a wide
screen a long form ran out of its figure (Cubanita's 14 blocks reached 1166 px in a figure ending at 928). The row
wraps at every width; the course's Q-FORMROW checks every block lies inside its figure at 1440, 390 and 320."""
import re
from pathlib import Path

CSS = Path(__file__).resolve().parents[1] / "src/studio/web/modules/modules.css"


def test_the_form_row_wraps_at_every_width():
    css = CSS.read_text(encoding="utf-8")
    base = re.search(r"(?m)^\.sm-form-row\{([^}]*)\}", css)
    assert base and "flex-wrap:wrap" in base.group(1), "the base .sm-form-row rule must wrap, not only under @container"

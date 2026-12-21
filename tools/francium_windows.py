"""Exercise both DirectWrite family models in a private collection on Windows."""
from pathlib import Path
import re
import tempfile

from variable_windows import verify


def check(root):
    for path in ("substitution/impossible-os-font-substitutes.reg",
                 "families/francium/substitution/francium-font-substitutes.reg"):
        names = re.findall(r'^"Franklin Gothic Book"="([^"]+)"$', (root / path).read_text(), re.M)
        if names != ["Francium Book"]:
            raise ValueError(f"incorrect Book mapping in {path}")
    for model, family in enumerate(("Francium", names[0])):
        requests = [("francium", family, 400, italic, f"Francium-Book{suffix}.ttf", 0)
                    for italic, suffix in ((False, ""), (True, "Italic"))]
        for italic, suffix in ((False, ""), (True, "Italic")):
            requests.append(("francium", "Francium Medium" if model else "Francium",
                             500, italic, f"Francium-Medium{suffix}.ttf", 0))
        with tempfile.TemporaryDirectory() as folder:
            verify(root, Path(folder), requests=requests, model=model)


if __name__ == "__main__":
    check(Path(__file__).resolve().parents[1])

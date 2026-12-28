"""Build the standalone, offline review from the published evidence. No inference."""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"


def render():
    records = json.loads((DOCS / "decisions.json").read_text(encoding="utf8"))
    for row in records:
        if row["source"] == "stress":
            image = ROOT / "synthetic" / (row["id"] + ".png")
            if image.resolve().parent != ROOT / "synthetic":
                raise ValueError("Unexpected receipt path")
            row["png"] = base64.b64encode(image.read_bytes()).decode("ascii")
    payload = json.dumps(records, separators=(",", ":"), ensure_ascii=True).replace("<", r"\u003c")
    page = (ROOT / "dashboard.html").read_text(encoding="utf8")
    if page.count("/*RECORDS*/null") != 1:
        raise ValueError("Missing data slot in dashboard.html")
    return page.replace("/*RECORDS*/null", payload)


if __name__ == "__main__":
    (DOCS / "index.html").write_text(render(), encoding="utf8", newline="\n")

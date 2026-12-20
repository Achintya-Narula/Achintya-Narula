"""Build the illustrated profile using Python 3.12 and public GitHub activity."""
import argparse
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

import activity
import art
import sky

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sketchbook import tour  # noqa: E402


def validate(name, svg):
    if len(svg.encode("utf-8")) >= 65_000:
        raise ValueError(f"{name} exceeds the 65 kB budget")
    doc = ET.fromstring(svg)
    if doc.tag != "{http://www.w3.org/2000/svg}svg" or "viewBox" not in doc.attrib:
        raise ValueError(f"Invalid SVG root in {name}")
    for e in doc.iter():
        if e.tag.split("}")[-1] in {"script", "image", "foreignObject", "iframe"}:
            raise ValueError(f"Embedded content in {name}")
        for k, v in e.attrib.items():
            if k.startswith("on") or (k.endswith("href") and not v.startswith("#")):
                raise ValueError(f"Active or external content in {name}")
    if "@import" in svg or "url(http" in svg:
        raise ValueError(f"External CSS in {name}")


def render(data, today):
    images = art.assets()
    images["header.svg"] = sky.header(data, today)
    images["live.svg"] = sky.dashboard(data, today)
    images["tour.svg"], images["tour-still.svg"] = tour.render_pair(today)
    for name, svg in images.items():
        validate(name, svg)
    return images


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fake", action="store_true", help="Render a clearly marked sample in preview/")
    parser.add_argument("--require-live", action="store_true", help="Fail closed in automation")
    args = parser.parse_args()
    token = None if args.fake else os.environ.get("GITHUB_TOKEN")
    if args.require_live and not token:
        parser.error("GITHUB_TOKEN required for live rendering")
    now = datetime.now(timezone.utc)
    today = now.date()
    local_day = now.astimezone(timezone(timedelta(hours=5, minutes=30))).date()
    data = activity.collect(token, local_day)
    data["calendar_end"] = local_day
    if args.require_live and data["fake"]:
        raise RuntimeError("Refusing to publish sample data")
    images = render(data, today)
    for asset in (ROOT/"assets").glob("*.svg"):
        if asset.name not in images:
            validate(asset.name, asset.read_text(encoding="utf-8"))
    folder = ROOT / ("preview" if data["fake"] else "assets")
    folder.mkdir(exist_ok=True)
    if data["fake"]:
        print("SAMPLE DATA ONLY. Production assets are untouched.")
    else:
        print(f"UTC {today} · {sum(data['commits'])} public commits · "
              f"{data['contributions']} public contributions · {data['repos']} public non-forks")
    for name, svg in images.items():
        target = folder / name
        content = "".join(line.rstrip() + "\n" for line in svg.strip().splitlines()).encode("utf-8")
        if not target.exists() or target.read_bytes() != content:
            target.write_bytes(content)
        print(f"{name:24s} {len(content):5d} bytes")


if __name__ == "__main__":
    main()

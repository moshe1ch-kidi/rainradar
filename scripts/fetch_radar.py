#!/usr/bin/env python3
"""
מוריד את פריימי מכ"ם הגשם של השירות המטאורולוגי ובונה תיקיית אתר סטטי.

שימוש:  python scripts/fetch_radar.py <תיקיית-פלט>
תוצאה:  <פלט>/index.html, <פלט>/frames.json, <פלט>/radar/*.png
"""
import json
import os
import re
import shutil
import ssl
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

IMS = "https://ims.gov.il"
MANIFEST_URL = IMS + "/he/radar_satellite"
IMG_DIR = IMS + "/sites/default/files/ims_data/map_images/IMSRadar4GIS/"
NAME_RE = re.compile(r"IMSRadar4GIS_(\d{12})_\d\.png$")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Referer": "https://ims.gov.il/he/RadarSatellite",
    "Accept": "application/json, image/png, */*",
}
CTX = ssl.create_default_context()


def fetch(url, retries=2, timeout=10):
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(1)
    raise last


def names_from_manifest():
    data = json.loads(fetch(MANIFEST_URL))
    items = data.get("data", {}).get("types", {}).get("IMSRadar", []) or []
    return [str(i.get("file_name", "")).split("/")[-1] for i in items]


def names_by_time(hours=2, step=5):
    """גיבוי: בניית שמות קבצים לפי שעון ישראל, כל 5 דקות."""
    now = datetime.now(ZoneInfo("Asia/Jerusalem"))
    now = now.replace(second=0, microsecond=0, minute=now.minute - now.minute % step)
    out = []
    for k in range(int(hours * 60 / step), -1, -1):
        t = now - timedelta(minutes=k * step)
        out.append(f"IMSRadar4GIS_{t:%Y%m%d%H%M}_0.png")
    return out


def main(out_dir):
    out = Path(out_dir)
    radar = out / "radar"
    radar.mkdir(parents=True, exist_ok=True)

    try:
        names = names_from_manifest()
        source = "manifest"
        print(f"manifest: {len(names)} frames")
    except Exception as e:  # noqa: BLE001
        print(f"manifest failed ({e}); falling back to time-based names")
        names, source = names_by_time(), "time"

    def download(name):
        m = NAME_RE.search(name)
        if not m:
            return None
        try:
            (radar / name).write_bytes(fetch(IMG_DIR + name, retries=1 if source == "time" else 2))
            return {"stamp": m.group(1), "url": "radar/" + name}
        except Exception as e:  # noqa: BLE001
            print(f"  skip {name}: {e}")
            return None

    # הורדה במקביל, כדי ששרת איטי לא יעכב את כל ההרצה
    with ThreadPoolExecutor(max_workers=8) as pool:
        frames = [f for f in pool.map(download, names) if f]

    frames.sort(key=lambda f: f["stamp"])
    print(f"downloaded {len(frames)} frames (source: {source})")
    if not frames:
        # לא נכשלים: האתר עצמו (index.html וכו') מתפרסם בכל מקרה.
        # הדף טוען את המכ"ם ישירות מהשירות המטאורולוגי, רק החלון הצף צריך את העותקים.
        print("WARNING: no radar frames downloaded - publishing the site without copies")

    (out / "frames.json").write_text(json.dumps({
        "updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": source,
        "frames": frames,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    web = Path(__file__).resolve().parent.parent / "web"
    # מספר גרסה = ה-commit הנוכחי. משתנה רק כשמעלים קובץ חדש לריפו, לא בכל הרצה
    version = os.environ.get("GITHUB_SHA", "local")[:7]
    for f in web.iterdir():  # כל קבצי האתר: index.html, direct.html ...
        if not f.is_file():
            continue
        if f.suffix == ".html":
            (out / f.name).write_text(f.read_text(encoding="utf-8").replace("__BUILD__", version), encoding="utf-8")
        else:
            shutil.copy(f, out / f.name)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "_site")

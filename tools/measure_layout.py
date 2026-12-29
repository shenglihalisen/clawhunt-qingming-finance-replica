#!/usr/bin/env python
"""Measure the live layout at 1440x900 and write inputs/design/layout.json.

    python tools/measure_layout.py
"""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from verify import Browser, serve, ROOT, DESIGN, PORT, SELECTORS, rects_for  # noqa: E402


def main():
    os.makedirs(DESIGN, exist_ok=True)
    srv = serve(ROOT, PORT)
    tmp = tempfile.mkdtemp(prefix="replica_measure_")
    b = Browser(tmp)
    try:
        b.viewport(1440, 900)
        b.go(f"http://127.0.0.1:{PORT}/solution/index.html")
        boxes = rects_for(b, SELECTORS)
        out = {
            "viewport": {"width": 1440, "height": 900},
            "tolerance_px": 1.0,
            "boxes": boxes,
        }
        path = os.path.join(DESIGN, "layout.json")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        print("wrote", path, "boxes:", len(boxes))
        for k in SELECTORS:
            print(" ", k, boxes.get(k))
    finally:
        b.close()
        srv.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()

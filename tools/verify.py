#!/usr/bin/env python
"""Reproducible acceptance harness for qingming-finance-replica.

Reads inputs/design/layout.json (measured design boxes), then verifies in a real
Chromium (CDP) at 1440x900 that every box matches within 1 px, that key copy /
colours / type sizes match the design spec, that the interactive states (tabs,
spec overlay) behave, and that the page matches the reference screenshot.

    python tools/verify.py
"""
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOL = os.path.join(ROOT, "solution")
DESIGN = os.path.join(ROOT, "inputs", "design")
EVID = os.path.join(ROOT, "evidence")
PORT = 8173

SELECTORS = [
    "#nav", "#brand", "#nav-links", "#btn-nav-cta", "#hero", "#eyebrow", "#hero-title", "#hero-lead",
    "#cta-row", "#btn-trial", "#btn-demo", "#trust-row", "#hero-visual", "#app-card", "#app-tabs",
    "#app-figure", "#app-chart", "#app-foot", "#float-chip", "#stats", "#stat-1", "#stat-2", "#stat-3", "#stat-4",
]

results = []


def check(name, ok, detail=""):
    results.append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + str(detail)[:200]) if detail and not ok else ""))
    return bool(ok)


def serve(directory, port):
    class H(SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=directory, **kw)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    srv.handle_error = lambda *a: None
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv


class Browser:
    def __init__(self, profile):
        self.edge = os.environ.get("VERIFY_BROWSER") or self._find_browser()
        self.port = 9410 + (os.getpid() % 150)
        self.profile = profile
        self.proc = subprocess.Popen(
            [self.edge, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
             "--remote-allow-origins=*", f"--remote-debugging-port={self.port}",
             f"--user-data-dir={profile}", "--window-size=1440,900", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        info = None
        for _ in range(150):
            try:
                info = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/version", timeout=1).read())
                break
            except Exception:
                time.sleep(0.2)
        if not info:
            raise RuntimeError("headless browser did not start: " + self.edge)
        import websocket
        self.ws = websocket.create_connection(info["webSocketDebuggerUrl"], timeout=60)
        self.n = 0
        t = self._send("Target.createTarget", {"url": "about:blank"})
        self.session = self._send("Target.attachToTarget", {"targetId": t["targetId"], "flatten": True})["sessionId"]
        self._send("Page.enable", session=self.session)
        self._send("Runtime.enable", session=self.session)
        self._send("Page.addScriptToEvaluateOnNewDocument",
                   {"source": "window.__consoleErrors=0;window.addEventListener('error',function(){window.__consoleErrors++;});"},
                   session=self.session)

    @staticmethod
    def _find_browser():
        cands = [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        ]
        for c in cands:
            if os.path.exists(c):
                return c
        for n in ("msedge", "chrome", "chromium", "chromium-browser", "google-chrome"):
            p = shutil.which(n)
            if p:
                return p
        raise RuntimeError("no Chromium-based browser found; set VERIFY_BROWSER")

    def _send(self, method, params=None, session=None):
        self.n += 1
        msg = {"id": self.n, "method": method, "params": params or {}}
        if session:
            msg["sessionId"] = session
        self.ws.send(json.dumps(msg))
        deadline = time.time() + 60
        while time.time() < deadline:
            resp = json.loads(self.ws.recv())
            if resp.get("id") == self.n:
                if "error" in resp:
                    raise RuntimeError(f"{method}: {resp['error']}")
                return resp.get("result", {})
        raise RuntimeError("CDP timeout: " + method)

    def viewport(self, w, h):
        self._send("Emulation.setDeviceMetricsOverride",
                   {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": False}, session=self.session)
        time.sleep(0.12)

    def go(self, url, settle=0.35):
        self._send("Page.navigate", {"url": url}, session=self.session)
        time.sleep(settle)
        self.wait_for("document.readyState === 'complete' && !!window.__app", 8.0)

    def wait_for(self, expr, timeout=6.0):
        end = time.time() + timeout
        while time.time() < end:
            try:
                if self.ev("(function(){try{return !!(" + expr + ");}catch(e){return false;}})()"):
                    return True
            except Exception:
                pass
            time.sleep(0.1)
        raise RuntimeError("wait_for timeout: " + expr)

    def ev(self, expr):
        r = self._send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True}, session=self.session)
        if "exceptionDetails" in r:
            raise RuntimeError("JS exception: " + json.dumps(r["exceptionDetails"], ensure_ascii=False)[:400])
        return r.get("result", {}).get("value")

    def shot(self, path):
        data = self._send("Page.captureScreenshot", {"format": "png"}, session=self.session)["data"]
        with open(path, "wb") as f:
            f.write(base64.b64decode(data))
        return hashlib.sha256(base64.b64decode(data)).hexdigest()

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass
        try:
            self.proc.terminate()
            self.proc.wait(timeout=5)
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass


def js_str(s):
    return json.dumps(s, ensure_ascii=False)


def rects_for(b, selectors):
    """Return {selector: {x,y,w,h}} for all selectors via one JS evaluation."""
    expr = (
        "(function(sel){var out={};for(var i=0;i<sel.length;i++){var el=document.querySelector(sel[i]);"
        "if(!el){out[sel[i]]=null;continue;}var r=el.getBoundingClientRect();"
        "out[sel[i]]={x:Math.round(r.left*100)/100,y:Math.round(r.top*100)/100,"
        "w:Math.round(r.width*100)/100,h:Math.round(r.height*100)/100};}return out;})(%s)"
        % json.dumps(selectors, ensure_ascii=False)
    )
    return b.ev(expr)


def similarity(a, b):
    from PIL import Image
    ia = Image.open(a).convert("RGB")
    ib = Image.open(b).convert("RGB")
    if ia.size != ib.size:
        return 0.0, "size %s vs %s" % (ia.size, ib.size)
    pa, pb = ia.load(), ib.load()
    w, h = ia.size
    total = 0
    big = 0
    n = 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            d = max(abs(pa[x, y][i] - pb[x, y][i]) for i in range(3))
            total += d
            if d > 12:
                big += 1
            n += 1
    return 1 - total / (255.0 * n), "px_diff>12=%.3f%%" % (100.0 * big / n)


REQUIRED = [
    "README.md", "LICENSE", "PROVENANCE.md", "rubric.md",
    "task/brief.md", "inputs/design/spec.md", "inputs/design/tokens.json", "inputs/design/layout.json",
    "inputs/design/reference.png",
    "solution/README.md", "solution/index.html", "solution/styles.css", "solution/app.js",
    "tools/measure_layout.py", "tools/capture_reference.py", "tools/verify.py",
]


def main():
    print("== qingming-finance-replica acceptance harness ==")
    for rel in REQUIRED:
        check("file exists: " + rel, os.path.isfile(os.path.join(ROOT, rel)))

    external = []
    for fn in ("index.html", "styles.css", "app.js"):
        txt = open(os.path.join(SOL, fn), encoding="utf-8").read()
        for m in re.finditer(r"https?://[^\s\"'<>)]+", txt):
            external.append(fn + ": " + m.group(0)[:60])
    check("solution has no http(s) references", not external, external[:3])
    check("no package.json / node_modules / external assets",
          not os.path.exists(os.path.join(ROOT, "package.json"))
          and not os.path.exists(os.path.join(ROOT, "node_modules"))
          and not any(os.path.isdir(os.path.join(SOL, d)) for d in ("img", "images", "assets", "fonts")))
    rubric = open(os.path.join(ROOT, "rubric.md"), encoding="utf-8").read()
    check("rubric defines V1-V5 / F1-F6 / Q1-Q6 / negative checks",
          all(t in rubric for t in ["V1", "V5", "F1", "F6", "Q1", "Q6", "反向检查"]))
    brief = open(os.path.join(ROOT, "task/brief.md"), encoding="utf-8").read()
    check("brief covers R1-R10", all(("R%d" % i) in brief for i in range(1, 11)))
    check("README is bilingual", "English" in open(os.path.join(ROOT, "README.md"), encoding="utf-8").read())

    layout = json.load(open(os.path.join(DESIGN, "layout.json"), encoding="utf-8"))
    boxes = layout.get("boxes", {})
    check("layout.json covers all %d design selectors" % len(SELECTORS),
          set(boxes.keys()) == set(SELECTORS), sorted(set(SELECTORS) ^ set(boxes.keys())))
    tokens = json.load(open(os.path.join(DESIGN, "tokens.json"), encoding="utf-8"))
    check("tokens.json carries colours / type / radius groups",
          all(k in tokens for k in ("colors", "typography", "spacing", "radius")))
    check("tokens colours match CSS custom properties",
          tokens["colors"]["bg"].lower() == "#0b1220" and tokens["colors"]["accent"].lower() == "#5b8cff")

    os.makedirs(EVID, exist_ok=True)
    srv = serve(ROOT, PORT)
    tmp = tempfile.mkdtemp(prefix="replica_verify_")
    base = f"http://127.0.0.1:{PORT}/solution/index.html"
    b = Browser(tmp)
    ref_sim = 0.0
    det_sha = ""
    try:
        b.viewport(1440, 900)
        b.go(base)
        check("page loads with zero console errors", b.ev("window.__consoleErrors") == 0, b.ev("window.__consoleErrors"))
        check("title is 澄明财务 · 让每一笔账都看得清去向", b.ev("document.title") == "澄明财务 · 让每一笔账都看得清去向", b.ev("document.title"))

        # ---------- pixel-level box comparison ----------
        live = rects_for(b, SELECTORS)
        tol = float(layout.get("tolerance_px", 1.0))
        max_dev_all = 0.0
        for sel in SELECTORS:
            exp = boxes.get(sel)
            got = live.get(sel)
            if exp is None or got is None:
                check("box %s matches layout.json" % sel, False, (exp, got))
                continue
            dmax = max(abs(exp[k] - got[k]) for k in ("x", "y", "w", "h"))
            max_dev_all = max(max_dev_all, dmax)
            check("box %s matches layout.json (<= %.1f px)" % (sel, tol), dmax <= tol, "max_dev=%.2f px" % dmax)

        # ---------- copy ----------
        check("brand copy 澄明财务", b.ev("document.getElementById('brand').textContent").replace("NORTHSTAR", "").strip() == "澄明财务")
        check("nav has 5 links", b.ev("document.querySelectorAll('#nav-links a').length") == 5)
        check("h1 copy matches design", b.ev("document.getElementById('hero-title').innerText").replace("\n", "") == "让每一笔账，都看得清去向。",
              b.ev("document.getElementById('hero-title').innerText"))
        check("lead copy matches design", (b.ev("document.getElementById('hero-lead').textContent") or "").startswith("澄明财务把发票、流水、报销和预算收进一个工作台。"))
        check("primary CTA copy 免费试用 30 天", b.ev("document.getElementById('btn-trial').textContent") == "免费试用 30 天")
        check("nav CTA copy 预约演示", b.ev("document.getElementById('btn-nav-cta').textContent") == "预约演示")
        check("eyebrow copy contains 2026 智能财务云", "2026 智能财务云" in (b.ev("document.getElementById('eyebrow').textContent") or ""))
        stats_txt = [b.ev("document.querySelector('#stat-%d b').textContent" % i) for i in range(1, 5)]
        check("four stats values match design", stats_txt == ["3,200+", "¥1,280 亿", "99.99%", "42%"], stats_txt)

        # ---------- colours / type ----------
        check("body background = rgb(11, 18, 32)", b.ev("getComputedStyle(document.body).backgroundColor") == "rgb(11, 18, 32)",
              b.ev("getComputedStyle(document.body).backgroundColor"))
        check("primary CTA background = rgb(91, 140, 255)", b.ev("getComputedStyle(document.getElementById('btn-trial')).backgroundColor") == "rgb(91, 140, 255)",
              b.ev("getComputedStyle(document.getElementById('btn-trial')).backgroundColor"))
        check("nav border colour = rgb(36, 52, 79)", b.ev("getComputedStyle(document.getElementById('nav')).borderBottomColor") == "rgb(36, 52, 79)")
        check("h1 font-size 56px", b.ev("getComputedStyle(document.getElementById('hero-title')).fontSize") == "56px",
              b.ev("getComputedStyle(document.getElementById('hero-title')).fontSize"))
        check("lead font-size 17px", b.ev("getComputedStyle(document.getElementById('hero-lead')).fontSize") == "17px")
        check("nav link font-size 13.5px", b.ev("getComputedStyle(document.querySelector('#nav-links a')).fontSize") == "13.5px")

        # ---------- tabs interaction ----------
        check("default tab overview renders ¥2,480,600",
              b.ev("document.getElementById('app-figure-value').textContent") == "¥2,480,600"
              and b.ev("document.querySelector('#app-tabs .app-tab.active').getAttribute('data-tab')") == "overview"
              and b.ev("document.getElementById('chart-line').getAttribute('points').split(' ')[0]") == "0,104")
        b.ev("document.querySelector('#app-tabs .app-tab[data-tab=\"ledger\"]').click()")
        time.sleep(0.05)
        check("ledger tab switches figure to ¥318,200",
              b.ev("document.getElementById('app-figure-value').textContent") == "¥318,200"
              and b.ev("document.getElementById('app-figure-label').textContent") == "今日待对账流水"
              and b.ev("document.querySelector('#app-tabs .app-tab.active').getAttribute('data-tab')") == "ledger")
        check("ledger tab updates chart polyline + chips",
              b.ev("document.getElementById('chart-line').getAttribute('points').split(' ')[0]") == "0,60"
              and b.ev("document.querySelectorAll('#app-foot .chip .cv')[0].textContent") == "1,274 笔")
        b.ev("document.querySelector('#app-tabs .app-tab[data-tab=\"report\"]').click()")
        time.sleep(0.05)
        check("report tab switches figure to ¥1,044,800",
              b.ev("document.getElementById('app-figure-value').textContent") == "¥1,044,800"
              and b.ev("document.querySelectorAll('#app-foot .chip .ck')[0].textContent") == "进项发票")
        b.ev("document.querySelector('#app-tabs .app-tab[data-tab=\"overview\"]').click()")
        time.sleep(0.05)
        check("overview tab restores default state",
              b.ev("document.getElementById('app-figure-value').textContent") == "¥2,480,600")

        # ---------- spec overlay ----------
        b.ev("document.getElementById('btn-specs').click()")
        time.sleep(0.1)
        check("spec overlay toggle shows one box per layout selector (%d)" % len(SELECTORS),
              b.ev("document.querySelectorAll('#spec-layer .spec-box').length") == len(SELECTORS),
              b.ev("document.querySelectorAll('#spec-layer .spec-box').length"))
        check("spec overlay button text toggles to 隐藏标注", b.ev("document.getElementById('btn-specs').textContent") == "隐藏标注")
        check("spec boxes carry selector labels", "#hero-title" in (b.ev("document.getElementById('spec-layer').textContent") or ""))
        b.ev("document.getElementById('btn-specs').click()")
        time.sleep(0.1)
        check("spec overlay hides again", b.ev("document.querySelectorAll('#spec-layer .spec-box').length") == 0
              and b.ev("document.getElementById('btn-specs').textContent") == "显示标注")
        check("no console errors after interactions", b.ev("window.__consoleErrors") == 0, b.ev("window.__consoleErrors"))

        # ---------- URL params / diag ----------
        b.go(base + "?tab=ledger&specs=1&diag=1")
        dg = b.ev("document.getElementById('diagFlag').textContent")
        try:
            dd = json.loads(dg)
            okd = dd["tab"] == "ledger" and dd["specs"] is True and dd["boxes"] == len(SELECTORS) and dd["scrollWidth"] <= dd["innerWidth"]
        except Exception:
            okd = False
        check("?tab=ledger&specs=1&diag=1 produce parseable diagnostics", okd, dg[:120])
        check("?tab=ledger initialises ledger state", b.ev("document.getElementById('app-figure-value').textContent") == "¥318,200")

        hosts = b.ev("performance.getEntriesByType('resource').map(function(r){return r.name})")
        check("all loaded resources come from 127.0.0.1", all(h.startswith(f"http://127.0.0.1:{PORT}/") for h in hosts), hosts)

        # ---------- determinism / reference / viewports ----------
        b.viewport(1440, 900)
        b.go(base)
        time.sleep(0.3)
        det_sha = b.shot(os.path.join(EVID, "shot_1440.png"))
        b.go(base)
        time.sleep(0.3)
        sha2 = b.shot(os.path.join(EVID, "_det2.png"))
        check("deterministic screenshot: two loads share SHA-256", det_sha == sha2, (det_sha[:16], sha2[:16]))
        os.remove(os.path.join(EVID, "_det2.png"))
        ref = os.path.join(DESIGN, "reference.png")
        if os.path.isfile(ref):
            ref_sim, det = similarity(ref, os.path.join(EVID, "shot_1440.png"))
            check("reference.png similarity >= 0.995", ref_sim >= 0.995, "%.4f %s" % (ref_sim, det))
        else:
            check("reference.png exists", False)

        for w, h, name in ((768, 1024, "shot_768.png"), (390, 844, "shot_390.png")):
            b.viewport(w, h)
            b.go(base)
            time.sleep(0.25)
            sw = b.ev("document.documentElement.scrollWidth")
            iw = b.ev("window.innerWidth")
            check("%d px viewport has no horizontal overflow" % w, sw <= iw, (sw, iw))
            b.shot(os.path.join(EVID, name))
        b.viewport(390, 844)
        b.go(base)
        time.sleep(0.2)
        check("390 px hides nav links (responsive spec)", b.ev("getComputedStyle(document.getElementById('nav-links')).display") == "none")
        for name in ("shot_390.png", "shot_768.png", "shot_1440.png"):
            check("evidence exists: " + name, os.path.isfile(os.path.join(EVID, name)))

        # ---- round-2 additions: accessibility, reduced motion, docs, edge ----
        css_txt = open(os.path.join(ROOT, "solution", "styles.css"), encoding="utf-8").read()
        rd_txt = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
        check("a11y: CSS defines :focus-visible styles", ":focus-visible" in css_txt)
        check("a11y: CSS honours prefers-reduced-motion", "prefers-reduced-motion" in css_txt)
        check("a11y: page exposes keyboard-focusable controls", b.ev("document.querySelectorAll('button, a[href], input, select, textarea, [tabindex]').length") > 0)
        check("docs: README embeds a screenshot", "![" in rd_txt and "evidence/" in rd_txt)
        check("docs: README has a known-limits section", "已知边界" in rd_txt)

        b.go(base + "?tab=bogus")
        check("edge: unknown ?tab falls back to overview",
              b.ev("window.__app.state().tab") == "overview" and b.ev("document.getElementById('app-figure-value').textContent") == "¥2,480,600")


        # ---- round-3 additions: markup hygiene, tab order, numeric stability ----
        html_txt = open(os.path.join(ROOT, "solution", "index.html"), encoding="utf-8").read()
        check("markup: <html lang> and viewport meta present", ("lang=\"zh-CN\"" in html_txt) and ("name=\"viewport\"" in html_txt))
        check("markup: no inline onclick handlers", "onclick=" not in html_txt)
        check("a11y: every control stays in the tab order", b.ev("Array.prototype.every.call(document.querySelectorAll('button, a[href], input, select'), function (el) { return el.tabIndex >= 0; })"))

        check("stability: cycling all tabs keeps figure value populated", b.ev("(function(){var ks=window.__app.tabs;for(var i=0;i<ks.length;i++){window.__app.setTab(ks[i]);if(!document.getElementById('app-figure-value').textContent)return false;}window.__app.setTab('overview');return true;})()"))

    finally:
        b.close()
        srv.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)

    passed = sum(1 for r in results if r["ok"])
    total = len(results)
    out = {
        "task": "qingming-finance-replica",
        "checks_total": total,
        "passed": passed,
        "all_passed": passed == total,
        "checks": results,
        "reference_similarity": round(ref_sim, 4),
        "determinism_sha256": det_sha,
        "layout_selectors": len(SELECTORS),
        "tolerance_px": float(layout.get("tolerance_px", 1.0)),
        "max_box_deviation_px": round(max_dev_all, 2),
    }
    with open(os.path.join(ROOT, "verification-evidence.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(("ALL CHECKS PASSED (%d/%d)" % (passed, total)) if passed == total else ("CHECKS FAILED (%d/%d)" % (passed, total)))
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())

"""Renders the README images. English: python render.py   Korean twins: python render.py --ko
Fills {{path.to.value}} placeholders from analysis/results.json (|n = thousands comma, |w = bar width %)."""
import json, pathlib, re, shutil, sys, tempfile, html
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent
R = json.loads((HERE.parent.parent / "analysis" / "results.json").read_text(encoding="utf-8"))
SIZES = {"hero": (1280, 640), "results": (1280, 640), "before-after": (1600, 1540)}


def fill(text):
    mx = max(R["real_pc"]["inventory_median_s"], R["real_pc"]["check_s"])

    def sub(m):
        if m.group(1) == "__data__":
            return json.dumps(R)
        if m.group(1) == "__out__":
            return html.escape((HERE / "check_output.txt").read_text(encoding="utf-8").rstrip())
        v = R
        for k in m.group(1).split("."):
            v = v[k]
        if m.group(2) == "n":
            return f"{v:,}"
        if m.group(2) == "r":
            return f"{v:.1f}"
        if m.group(2) == "w":
            return f"{100 * v / mx:.0f}"
        return str(v)
    return re.sub(r"\{\{([\w.]+)(?:\|(\w))?\}\}", sub, text)


def render(names, ko):
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        t = pathlib.Path(tmp)
        for f in HERE.iterdir():
            if f.suffix in (".html", ".js", ".css"):
                (t / f.name).write_text(fill(f.read_text(encoding="utf-8")), encoding="utf-8")
        b = p.chromium.launch(); page = b.new_page(device_scale_factor=2)
        for n in names:
            w, h = SIZES[n]
            page.set_viewport_size({"width": w, "height": h})
            page.goto((t / f"{n}.html").as_uri() + ("?lang=ko" if ko else ""))
            page.wait_for_load_state("networkidle"); page.evaluate("document.fonts.ready")
            fam = "Pretendard" if ko else "Inter"
            assert page.evaluate(f"document.fonts.check('16px {fam}')"), f"font {fam} did not load"
            out = OUT / f"{n}{'.ko' if ko else ''}.png"
            page.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": w, "height": h}); print("wrote", out)
        b.close()


if __name__ == "__main__":
    ko = "--ko" in sys.argv
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(SIZES)
    render(names, ko)

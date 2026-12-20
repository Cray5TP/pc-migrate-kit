"""Renders animated HTML (a page that defines render(t)) to an optimized GIF via ffmpeg.  python gif.py [terminal flow] [--ko]"""
import json, pathlib, shutil, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
GIFS = {"flow": (960, 540, 10.0), "terminal": (960, 600, 16.0)}
FPS = 12
FFMPEG = shutil.which("ffmpeg") or "ffmpeg"


def make(name, ko):
    w, h, dur = GIFS[name]
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        t = pathlib.Path(tmp) / "src"; t.mkdir()
        for f in HERE.iterdir():
            if f.suffix in (".html", ".js", ".css"):
                s = f.read_text(encoding="utf-8").replace("{{__term__}}", json.dumps((HERE / "terminal_out.txt").read_text(encoding="utf-8").rstrip()))
                (t / f.name).write_text(s, encoding="utf-8")
        b = p.chromium.launch(); page = b.new_page(viewport={"width": w, "height": h})
        page.goto((t / f"{name}.html").as_uri() + ("?lang=ko" if ko else "")); page.wait_for_load_state("networkidle"); page.evaluate("document.fonts.ready")
        for i in range(int(dur * FPS)):
            page.evaluate(f"render({i / FPS})"); page.screenshot(path=f"{tmp}/f{i:04d}.png")
        b.close()
        out = HERE.parent / f"{name}{'.ko' if ko else ''}.gif"
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%04d.png",
                        "-vf", "split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
                        "-loop", "0", str(out)], check=True)
        print("wrote", out, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    ko = "--ko" in sys.argv
    for n in [a for a in sys.argv[1:] if not a.startswith("--")] or (["flow"] if ko else list(GIFS)):
        make(n, ko)

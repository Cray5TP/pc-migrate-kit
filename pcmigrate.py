#!/usr/bin/env python3
"""pc-migrate-kit: take a read-only inventory of a Windows PC, then check a new PC against it.

  python pcmigrate.py inventory -o manifest.json
  python pcmigrate.py check manifest.json [--md checklist.md]

Stdlib only. Nothing is installed, changed or copied. The manifest holds names,
versions and paths, never file contents, never environment variable values.
"""
import argparse, csv, datetime, io, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

__version__ = "0.1.0"
SCHEMA = 1

# Folders the scanner never enters: caches, system trees, and anything that holds credentials.
SKIP_DIRS = {
    "appdata", "node_modules", ".git", "site-packages", "__pycache__", "$recycle.bin", "windows",
    "program files", "program files (x86)", "programdata", "system volume information",
    ".ssh", ".gnupg", ".aws", ".azure", ".kube", ".docker", ".config", ".cache", ".npm", ".nuget",
    ".gradle", ".m2", ".cargo", ".rustup", ".vscode", ".cursor", ".claude", ".gemini", ".codex",
}
# Env var names that are about the shell, not about the user's setup.
SKIP_ENV = {"path", "temp", "tmp", "pathext"}
SECRET_RE = re.compile(
    r"(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{16,}|(?<![A-Za-z0-9])gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{12,}|-----BEGIN [A-Z ]*KEY"
    r"|eyJ[A-Za-z0-9_-]{20,}\.|xox[abp]-[A-Za-z0-9-]{10,}")
TOKENS = ("LOCALAPPDATA", "APPDATA", "PROGRAMFILES(X86)", "PROGRAMFILES", "PROGRAMDATA", "USERPROFILE", "SYSTEMROOT")


# ---------- paths ----------
def tokenize(p):
    """Replace this PC's folders with %VARS% so the manifest works under any user name."""
    n = os.path.normpath(p)
    cands = [(v, os.path.normpath(os.environ[v])) for v in TOKENS if os.environ.get(v)]
    for var, val in sorted(cands, key=lambda c: -len(c[1])):
        if n.lower() == val.lower() or n.lower().startswith(val.lower() + os.sep):
            return f"%{var}%" + n[len(val):]
    return n


def expand(p):
    return os.path.normpath(os.path.expandvars(p))


def key(p):
    return os.path.normcase(expand(p))


def remap(p, pairs):
    e = expand(p)
    for old, new in pairs:
        o = expand(old)
        if os.path.normcase(e) == os.path.normcase(o) or os.path.normcase(e).startswith(os.path.normcase(o) + os.sep):
            return expand(new) + e[len(o):]
    return e


def _run(cmd, timeout=120):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None


# ---------- collectors ----------
def winget_ids():
    """Package ids from `winget export` (JSON, so no table parsing). None if winget is missing."""
    exe = shutil.which("winget")
    if not exe:
        return None
    with tempfile.TemporaryDirectory() as t:
        out = Path(t) / "w.json"
        _run([exe, "export", "-o", str(out), "--accept-source-agreements", "--disable-interactivity"], 180)
        try:
            return parse_winget(out.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError):
            return None


def parse_winget(text):
    data = json.loads(text)
    return sorted({p["PackageIdentifier"] for s in data.get("Sources", []) for p in s.get("Packages", [])
                   if "PackageIdentifier" in p})


def python_versions():
    r = _run(["py", "-0p"]) if shutil.which("py") else None
    vers = parse_py_list(r.stdout) if r else []
    if not vers and shutil.which("python"):
        r = _run(["python", "--version"])
        m = re.search(r"(\d+\.\d+)", (r.stdout + r.stderr) if r else "")
        vers = [m.group(1)] if m else []
    return vers


def parse_py_list(text):
    return sorted({m.group(1) for m in re.finditer(r"^\s*-V:\S*?(\d+\.\d+)", text, re.M)}, reverse=True)


def node_major():
    r = _run(["node", "--version"], 20) if shutil.which("node") else None
    m = re.match(r"v(\d+)", r.stdout.strip()) if r else None
    return m.group(1) if m else None


def parse_tasks(csv_text):
    """schtasks CSV -> task names only. Programs and arguments are not recorded (arguments can hold tokens)."""
    # the first column is the name on every Windows display language; Microsoft's own tasks are skipped
    names = {r[0] for r in csv.reader(io.StringIO(csv_text)) if r and r[0].startswith("\\")
             and not r[0].lower().startswith("\\microsoft\\")}
    return [{"name": n} for n in sorted(names)]


def scheduled_tasks():
    r = _run(["schtasks", "/query", "/fo", "csv"], 120)
    return parse_tasks(r.stdout) if r and r.returncode == 0 else None


def path_entries():
    sysroot = os.path.normcase(os.path.normpath(os.environ.get("SYSTEMROOT", "\0")))
    out, seen = [], set()
    for e in os.environ.get("PATH", "").split(os.pathsep):
        e = e.strip().strip('"')
        k = os.path.normcase(os.path.normpath(e)) if e else ""
        if k and k not in seen and os.path.isdir(e) and not (k == sysroot or k.startswith(sysroot + os.sep)):
            seen.add(k)
            out.append(tokenize(e))
    return out


def env_var_names():
    """Names of the user's own variables. Values are never read into the result."""
    try:
        import winreg
        names = []
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            for i in range(winreg.QueryInfoKey(k)[1]):
                names.append(winreg.EnumValue(k, i)[0])
    except (ImportError, OSError):
        names = list(os.environ)
    return sorted({n for n in names if n.lower() not in SKIP_ENV})


def _cfg(d):
    """Version from pyvenv.cfg. Reads this one file; other lines (which may hold a command line) are ignored."""
    try:
        with open(os.path.join(d, "pyvenv.cfg"), encoding="utf-8", errors="replace") as f:
            for line in f:
                k, _, v = line.partition("=")
                if k.strip() in ("version", "version_info"):
                    m = re.match(r"\s*(\d+\.\d+)", v)
                    return m.group(1) if m else ""
    except OSError:
        pass
    return ""


def _packages(d):
    """Installed package names from *.dist-info folder names. No file inside them is opened."""
    out = []
    for sp in [Path(d, "Lib", "site-packages"), *Path(d, "lib").glob("python*/site-packages")]:
        try:
            for e in os.scandir(sp):
                if e.name.endswith(".dist-info"):
                    name, _, ver = e.name[:-10].rpartition("-")
                    if name and name.lower() != "pip":
                        out.append(f"{name}=={ver}")
        except OSError:
            pass
    return sorted(set(out), key=str.lower)


def scan(roots, depth):
    """One walk that finds virtual environments (folders with pyvenv.cfg) and folder junctions."""
    venvs, junctions, seen = [], [], set()
    stack = [(os.path.normpath(r), 0) for r in roots]
    while stack:
        d, lvl = stack.pop()
        try:
            entries = list(os.scandir(d))
        except OSError:
            continue
        if any(e.name == "pyvenv.cfg" for e in entries):
            if os.path.normcase(d) not in seen:
                seen.add(os.path.normcase(d))
                venvs.append({"path": tokenize(d), "python": _cfg(d), "packages": _packages(d)})
            continue
        if lvl >= depth:
            continue
        for e in entries:
            try:
                if e.is_junction():
                    if e.stat(follow_symlinks=False).st_file_attributes & 0x4:
                        continue  # Windows' own legacy profile links (hidden + system), not yours
                    tgt = os.path.realpath(e.path)
                    junctions.append({"path": tokenize(e.path), "target": tokenize(tgt.removeprefix("\\\\?\\"))})
                elif e.is_dir(follow_symlinks=False) and e.name.lower() not in SKIP_DIRS:
                    stack.append((e.path, lvl + 1))
            except OSError:
                pass
    return (sorted(venvs, key=lambda v: v["path"].lower()), sorted(junctions, key=lambda j: j["path"].lower()))


def collect(roots, depth=3, skip=(), env_names=False):
    """Build a snapshot of this PC. Returns (snapshot, seconds per section)."""
    t = {}

    def timed(name, fn):
        t0 = time.perf_counter()
        v = None if name in skip else fn()
        t[name] = round(time.perf_counter() - t0, 3)
        return v

    snap = {"scan": {"roots": [tokenize(r) for r in roots], "depth": depth}}
    snap["winget"] = timed("winget", winget_ids)
    snap["python"] = timed("python", python_versions)
    snap["node"] = timed("node", node_major)
    snap["venvs"], snap["junctions"] = (timed("scan", lambda: scan(roots, depth)) or ([], []))
    snap["path"] = timed("path", path_entries)
    snap["tasks"] = timed("tasks", scheduled_tasks)
    if env_names:
        snap["env_names"] = timed("env", env_var_names)
    return snap, t


def assert_clean(snap):
    """Last guard: refuse to write a manifest that looks like it contains a credential."""
    m = SECRET_RE.search(json.dumps(snap, ensure_ascii=False))
    if m:
        raise SystemExit("refusing to write: something that looks like a credential was about to be "
                         "recorded (matched pattern %r...). Nothing was written." % m.group(0)[:4])


# ---------- checker ----------
def shown_path(raw, expanded):
    """Show the portable %VAR% form unless --remap changed the path."""
    return raw if expanded == expand(raw) else expanded


def diff(man, snap, pairs=()):
    """Compare a manifest with a snapshot of the new PC. Returns rows: section, item, status, detail, fix."""
    rows = []

    def add(sec, item, ok, detail="", fix="", skip=False):
        rows.append({"section": sec, "item": item, "status": "SKIP" if skip else "PASS" if ok else "FAIL",
                     "detail": detail, "fix": "" if ok or skip else fix})

    have = snap.get("winget")
    low = {i.lower() for i in have or []}
    for i in man.get("winget") or []:
        add("winget", i, i.lower() in low, "", f"winget install --id {i} -e", skip=have is None)
    have = snap.get("python") or []
    for v in man.get("python") or []:
        add("python", f"Python {v}", v in have, "", f"winget install --id Python.Python.{v} -e")
    if man.get("node"):
        add("node", f"Node.js {man['node']}.x", snap.get("node") == man["node"],
            f"found {snap.get('node') or 'none'}", "winget install --id OpenJS.NodeJS -e")
    vmap = {key(v["path"]): v for v in snap.get("venvs") or []}
    for v in man.get("venvs") or []:
        p = remap(v["path"], pairs)
        shown = shown_path(v["path"], p)
        s = vmap.get(os.path.normcase(p))
        if not s:
            add("venvs", v["path"], False, "no virtual environment here", f'py -{v["python"] or "3"} -m venv "{shown}"')
            continue
        miss = sorted(set(v["packages"]) - set(s["packages"]), key=str.lower)
        wrong = bool(v["python"] and s["python"] and v["python"] != s["python"])
        if wrong or miss:
            d = f"built with Python {s['python']}, expected {v['python']}" if wrong else \
                f"{len(miss)} of {len(v['packages'])} packages missing: " + ", ".join(miss[:3]) + (" ..." if len(miss) > 3 else "")
            add("venvs", v["path"], False, d, f'"{shown}\\Scripts\\python" -m pip install ' + " ".join(miss))
        else:
            add("venvs", v["path"], True, f"Python {s['python']}, {len(v['packages'])} packages")
    pset = {key(p) for p in snap.get("path") or []}
    for p in man.get("path") or []:
        add("path", p, os.path.normcase(remap(p, pairs)) in pset, "not on PATH, or the folder does not exist",
            "add this folder to PATH (Win+R, sysdm.cpl, Advanced, Environment Variables, Path, New)")
    have = snap.get("tasks")
    names = {t["name"].lower() for t in have or []}
    for t in man.get("tasks") or []:
        add("tasks", t["name"], t["name"].lower() in names, "", "Recreate it in Task Scheduler (taskschd.msc)", skip=have is None)
    jmap = {key(j["path"]): j for j in snap.get("junctions") or []}
    for j in man.get("junctions") or []:
        p, tgt = remap(j["path"], pairs), remap(j["target"], pairs)
        s = jmap.get(os.path.normcase(p))
        ok = bool(s) and key(s["target"]) == os.path.normcase(tgt)
        add("junctions", j["path"], ok, "no junction here" if not s else f"points to {s['target']}",
            ('rmdir "%s" & ' % shown_path(j["path"], p) if s else "")
            + f'mklink /J "{shown_path(j["path"], p)}" "{shown_path(j["target"], tgt)}"')
    have = set(snap.get("env_names") or [])
    for n in man.get("env_names") or []:
        add("env", n, n in have, "variable not set",
            f"setx {n} <your value>   (the kit never stores values, so you type it yourself)")
    return rows


TITLES = {"winget": "Apps installed with winget", "python": "Python versions", "node": "Node.js",
          "venvs": "Python virtual environments", "path": "PATH folders", "tasks": "Scheduled tasks",
          "junctions": "Folder junctions", "env": "Environment variable names"}


def report(rows, md=False):
    out, last = [], None
    for r in rows:
        if r["section"] != last:
            last = r["section"]
            out += [""] if out else []
            out.append(f"## {TITLES[last]}" if md else TITLES[last].upper())
        d = f" ({r['detail']})" if r["detail"] else ""
        if md:
            out.append(f"- [{'x' if r['status'] == 'PASS' else ' '}] {r['item']}{d if r['status'] != 'SKIP' else ' (skipped)'}"
                       + (f"  \n  fix: `{r['fix']}`" if r["fix"] else ""))
        else:
            out.append(f"  [{r['status']}] {r['item']}{d if r['status'] == 'FAIL' else ''}")
            if r["fix"]:
                out.append(f"         fix: {r['fix']}")
    return "\n".join(out)


def summary(rows):
    c = {s: sum(r["status"] == s for r in rows) for s in ("PASS", "FAIL", "SKIP")}
    return c, f"RESULT: {c['PASS']} pass, {c['FAIL']} fail, {c['SKIP']} skipped -> " + \
        ("NOT READY" if c["FAIL"] else "READY")


# ---------- CLI ----------
def main(argv=None):
    ap = argparse.ArgumentParser(prog="pcmigrate", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    inv = sub.add_parser("inventory", help="scan this PC and write a manifest")
    inv.add_argument("-o", "--out", default="manifest.json")
    chk = sub.add_parser("check", help="compare this PC (or --against a snapshot) with a manifest")
    chk.add_argument("manifest")
    chk.add_argument("--against", help="a snapshot/manifest JSON instead of scanning this PC")
    chk.add_argument("--remap", action="append", default=[], metavar="OLD=NEW", help="folder moved to another place")
    chk.add_argument("--md", help="also write the checklist as Markdown")
    chk.add_argument("--json", action="store_true", help="print rows as JSON")
    for p in (inv, chk):
        p.add_argument("--root", action="append", default=None, help="folder to scan for venvs/junctions (repeatable)")
        p.add_argument("--depth", type=int, default=None, help="scan depth (default 3)")
        p.add_argument("--skip", default="", help="comma list: winget,python,node,scan,path,tasks")
    inv.add_argument("--env-names", action="store_true", help="also record names (never values) of your user variables")
    a = ap.parse_args(argv)
    skip = {s for s in a.skip.split(",") if s}

    if a.cmd == "inventory":
        roots = a.root or [str(Path.home())]
        snap, t = collect(roots, a.depth or 3, skip, a.env_names)
        man = {"schema": SCHEMA, "tool": f"pc-migrate-kit {__version__}",
               "created": datetime.date.today().isoformat(), **snap}
        assert_clean(man)
        Path(a.out).write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        n = sum(len(v) for k, v in man.items() if isinstance(v, list)) + bool(man.get("node"))
        print(f"wrote {a.out}: {n} items in {sum(t.values()):.1f} s " + "(" + ", ".join(f"{k} {v}s" for k, v in t.items()) + ")")
        return 0

    man = json.loads(Path(a.manifest).read_text(encoding="utf-8"))
    pairs = [tuple(x.split("=", 1)) for x in a.remap]
    t0 = time.perf_counter()
    if a.against:
        snap, how = json.loads(Path(a.against).read_text(encoding="utf-8")), "snapshot file"
    else:
        roots = [remap(r, pairs) for r in (a.root or man["scan"]["roots"])]
        snap, _ = collect(roots, a.depth or man["scan"]["depth"], skip, "env_names" in man)
        how = "live scan"
    rows = diff(man, snap, pairs)
    c, line = summary(rows)
    if a.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
    else:
        print(f"pc-migrate-kit check - manifest from {man.get('created', '?')}, {len(rows)} items, "
              f"{how}, {time.perf_counter() - t0:.1f} s\n\n" + report(rows) + "\n\n" + line)
    if a.md:
        Path(a.md).write_text(f"# New PC checklist\n\n{line}\n\n" + report(rows, md=True) + "\n", encoding="utf-8")
    return 1 if c["FAIL"] else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())

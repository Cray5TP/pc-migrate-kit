"""Synthetic manifests and "new PC" snapshots with planted problems. No data from a real machine."""
import copy, random

REAL_IDS = ["Git.Git", "Python.Python.3.12", "OpenJS.NodeJS.LTS", "Microsoft.VisualStudioCode", "7zip.7zip",
            "VideoLAN.VLC", "Notepad++.Notepad++", "Mozilla.Firefox", "GIMP.GIMP", "OBSProject.OBSStudio",
            "Docker.DockerDesktop", "Microsoft.PowerToys", "Rclone.Rclone", "WinSCP.WinSCP", "Gyan.FFmpeg"]
PKGS = ["numpy==1.26.4", "pandas==2.2.2", "requests==2.32.3", "pillow==10.4.0", "flask==3.0.3", "pytest==8.3.2",
        "rich==13.7.1", "pyyaml==6.0.2"]


def manifest(n_winget=15, n_venv=4, n_path=8, n_tasks=4, n_junc=3, n_env=3, seed=0):
    rng = random.Random(seed)
    ids = REAL_IDS[:n_winget] + [f"Example.App{i:03d}" for i in range(max(0, n_winget - len(REAL_IDS)))]
    return {
        "schema": 1, "tool": "pc-migrate-kit 0.1.0", "created": "2026-01-15",
        "scan": {"roots": ["%USERPROFILE%"], "depth": 3},
        "winget": ids, "python": ["3.12", "3.11"], "node": "22",
        "venvs": [{"path": f"%USERPROFILE%\\projects\\app{i:02d}\\.venv", "python": rng.choice(["3.12", "3.11"]),
                   "packages": sorted(rng.sample(PKGS, 5))} for i in range(n_venv)],
        "path": [f"%LOCALAPPDATA%\\Programs\\Tool{i:02d}\\bin" for i in range(n_path)],
        "tasks": [{"name": f"\\Nightly{i:02d}"} for i in range(n_tasks)],
        "junctions": [{"path": f"%USERPROFILE%\\Documents\\Link{i:02d}", "target": f"%USERPROFILE%\\storage\\Folder{i:02d}"}
                      for i in range(n_junc)],
        "env_names": [f"MY_SETTING_{i}" for i in range(n_env)],
    }


def new_pc(man, rate=0.25, seed=0):
    """Copy the manifest as if restored, then break about `rate` of the items. Returns (snapshot, planted)."""
    rng = random.Random(seed)
    snap, planted = copy.deepcopy(man), set()
    snap.pop("schema"); snap.pop("tool"); snap.pop("created")

    def hit():
        return rng.random() < rate

    def keep(sec, items, name):
        out = []
        for it in items:
            n = name(it)
            if hit():
                planted.add((sec, n))
            else:
                out.append(it)
        return out

    snap["winget"] = keep("winget", man["winget"], lambda i: i)
    snap["python"] = keep("python", man["python"], lambda v: f"Python {v}")
    if hit():
        snap["node"] = "20"; planted.add(("node", f"Node.js {man['node']}.x"))
    snap["path"] = keep("path", man["path"], lambda p: p)
    snap["tasks"] = keep("tasks", man["tasks"], lambda t: t["name"])
    snap["env_names"] = keep("env", man["env_names"], lambda n: n)
    snap["venvs"] = []
    for v in man["venvs"]:
        r = rng.random()
        if r < rate / 2:
            planted.add(("venvs", v["path"]))                 # not created yet
        elif r < rate:
            planted.add(("venvs", v["path"]))                 # created but packages missing
            snap["venvs"].append({**v, "packages": v["packages"][:2]})
        else:
            snap["venvs"].append(v)
    snap["junctions"] = []
    for j in man["junctions"]:
        r = rng.random()
        if r < rate / 2:
            planted.add(("junctions", j["path"]))
        elif r < rate:
            planted.add(("junctions", j["path"]))             # points to the wrong folder
            snap["junctions"].append({**j, "target": "%USERPROFILE%\\somewhere\\else"})
        else:
            snap["junctions"].append(j)
    return snap, planted

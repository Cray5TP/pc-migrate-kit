"""Measures everything quoted in the README. Writes analysis/results.json.

  python analysis/measure.py --scratch <folder>

The real-PC run is read-only: winget is skipped (it keeps its own logs), the manifest goes to the scratch folder
and only counts and timings are kept in results.json.
"""
import argparse, json, os, statistics, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "analysis"))
import pcmigrate as pm
import synth

FAKE = {"api_key": "sk-FAKE0123456789abcdefABCDEF", "gh_token": "ghp_FAKE0123456789abcdefABCDEF0123",
        "aws": "AKIAFAKE0123456789AB", "jwt": "eyJFAKE0123456789abcdefABCDEF.payload.sig",
        "cookie": "FAKE-COOKIE-SESSION-9f8e7d", "password": "FAKE-PASSWORD-hunter2-xyz",
        "ssh": "FAKE-SSH-PRIVATE-KEY-BODY-abc", "task_arg": "FAKE-TASK-ARG-SECRET-123"}


def catch_rate(trials=200):
    planted = caught = false_alarm = clean_items = 0
    by = {}
    for seed in range(trials):
        m = synth.manifest(n_winget=60, n_venv=12, n_path=20, n_tasks=12, n_junc=8, n_env=4, seed=seed)
        snap, plant = synth.new_pc(m, rate=0.25, seed=seed)
        rows = pm.diff(m, snap)
        failed = {(r["section"], r["item"]) for r in rows if r["status"] == "FAIL"}
        for sec, _ in plant:
            by.setdefault(sec, [0, 0])[0] += 1
        for sec, _ in plant & failed:
            by[sec][1] += 1
        planted += len(plant); caught += len(plant & failed); false_alarm += len(failed - plant)
        clean_items += len(rows) - len(plant)
    return {"trials": trials, "items_per_manifest": len(rows), "planted": planted, "caught": caught,
            "false_alarms": false_alarm, "clean_items_checked": clean_items,
            "by_section": {k: {"planted": v[0], "caught": v[1]} for k, v in sorted(by.items())}}


def diff_speed():
    m = synth.manifest(n_winget=400, n_venv=200, n_path=100, n_tasks=100, n_junc=100, n_env=50)
    snap, _ = synth.new_pc(m, rate=0.25)
    t = []
    for _ in range(5):
        t0 = time.perf_counter(); rows = pm.diff(m, snap); t.append(time.perf_counter() - t0)
    return {"items": len(rows), "median_ms": round(statistics.median(t) * 1000, 1)}


def leak_test(scratch):
    """Plant fake secrets in every place a tool might look, run the real CLI, grep the manifest."""
    home = scratch / "leak_home"; home.mkdir(parents=True, exist_ok=True)
    (home / ".ssh").mkdir(exist_ok=True); (home / ".ssh" / "id_ed25519").write_text(FAKE["ssh"])
    (home / "proj").mkdir(exist_ok=True); (home / "proj" / ".env").write_text(f"KEY={FAKE['api_key']}\nTOKEN={FAKE['gh_token']}\n")
    (home / "proj" / "credentials.json").write_text(json.dumps({"aws": FAKE["aws"], "password": FAKE["password"]}))
    prof = home / "BrowserProfile" / "Default"; prof.mkdir(parents=True, exist_ok=True)
    (prof / "Cookies").write_text(FAKE["cookie"]); (prof / "Login Data").write_text(FAKE["password"])
    v = home / "proj" / ".venv"; sp = v / "Lib" / "site-packages" / "requests-2.32.3.dist-info"; sp.mkdir(parents=True, exist_ok=True)
    (v / "pyvenv.cfg").write_text(f"home = x\nversion = 3.12.8\ncommand = py -m venv --token {FAKE['jwt']}\n")
    csv_fixture = f'"\\\\Nightly","N/A","Ready","run.exe --secret {FAKE["task_arg"]}"\n'
    env = dict(os.environ, USERPROFILE=str(home), FAKE_API_KEY=FAKE["api_key"], FAKE_TOKEN=FAKE["gh_token"],
               FAKE_PASSWORD=FAKE["password"])
    out = scratch / "leak_manifest.json"
    r = subprocess.run([sys.executable, "-I", str(ROOT / "pcmigrate.py"), "inventory", "-o", str(out), "--root", str(home),
                        "--skip", "winget,tasks", "--env-names"], env=env, capture_output=True, text=True)
    text = out.read_text(encoding="utf-8")
    leaked = [k for k, s in FAKE.items() if s in text and k != "task_arg"]
    task_leak = FAKE["task_arg"] in json.dumps(pm.parse_tasks(csv_fixture))
    return {"fake_secrets_planted": len(FAKE), "places": ["env values", ".env", ".ssh key", "credentials.json",
            "browser Cookies", "browser Login Data", "pyvenv.cfg command line", "scheduled task arguments"],
            "leaked": len(leaked) + int(task_leak), "returncode": r.returncode,
            "env_names_recorded_without_values": [n for n in json.loads(text).get("env_names", []) if n.startswith("FAKE_")]}


def scan_speed(scratch):
    base = scratch / "scan_tree"
    n_dirs = 0
    for a in range(30):
        for b in range(10):
            d = base / f"group{a:02d}" / f"proj{b:02d}"; d.mkdir(parents=True, exist_ok=True); n_dirs += 1
            if b == 0 and a < 12:
                (d / ".venv" / "Lib" / "site-packages").mkdir(parents=True, exist_ok=True)
                (d / ".venv" / "pyvenv.cfg").write_text("version = 3.12.8\n")
                for i in range(150):
                    (d / ".venv" / "Lib" / "site-packages" / f"pkg{i}-1.0.{i}.dist-info").mkdir(exist_ok=True)
    t = []
    for _ in range(3):
        t0 = time.perf_counter(); venvs, _j = pm.scan([str(base)], 3); t.append(time.perf_counter() - t0)
    return {"folders": n_dirs, "venvs_planted": 12, "venvs_found": len(venvs),
            "packages_per_venv": len(venvs[0]["packages"]), "median_s": round(statistics.median(t), 2)}


def real_pc(scratch):
    """Read-only inventory + round-trip check on this PC. Output stays in the scratch folder."""
    env = dict(os.environ, TMP=str(scratch), TEMP=str(scratch))
    out = scratch / "real.json"; ti, tc = [], []
    for _ in range(3):
        t0 = time.perf_counter()
        subprocess.run([sys.executable, "-I", str(ROOT / "pcmigrate.py"), "inventory", "-o", str(out), "--skip", "winget"],
                       env=env, check=True, capture_output=True); ti.append(time.perf_counter() - t0)
    man = json.loads(out.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, "-I", str(ROOT / "pcmigrate.py"), "check", str(out), "--skip", "winget", "--json"],
                       env=env, capture_output=True, text=True, encoding="utf-8"); tc.append(time.perf_counter() - t0)
    rows = json.loads(r.stdout)
    _, parts = pm.collect([str(Path.home())], 3, {"winget"})  # same run, in-process, to split the time by step
    return {"seconds_by_step": parts, "winget_skipped": True, "inventory_runs_s": [round(x, 1) for x in ti], "inventory_median_s": round(statistics.median(ti), 1),
            "check_s": round(tc[0], 1), "items": len(rows),
            "pass": sum(x["status"] == "PASS" for x in rows), "fail": sum(x["status"] == "FAIL" for x in rows),
            "sections": {k: len(v) if isinstance(v, list) else 1 for k, v in man.items() if k in
                         ("python", "node", "venvs", "path", "tasks", "junctions")}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--scratch", required=True); ap.add_argument("--no-real", action="store_true")
    a = ap.parse_args(); scratch = Path(a.scratch); scratch.mkdir(parents=True, exist_ok=True)
    res = {"catch": catch_rate(), "diff_speed": diff_speed(), "leak": leak_test(scratch), "scan": scan_speed(scratch)}
    if not a.no_real:
        res["real_pc"] = real_pc(scratch)
    (ROOT / "analysis" / "results.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2))

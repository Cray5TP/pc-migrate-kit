"""Offline tests. Run: python -m pytest -q"""
import builtins, json, os, subprocess, sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent / "analysis"))
import pcmigrate as pm
import synth

FAKE = ["sk-FAKEFAKEFAKEFAKEFAKE1234", "ghp_FAKEFAKEFAKEFAKEFAKEFAKE12", "AKIAFAKEFAKEFAKE1234",
        "eyJFAKEFAKEFAKEFAKEFAKEFAKE.payload.sig", "FAKE-COOKIE-VALUE-777", "FAKE-PASSWORD-hunter2"]


@pytest.fixture
def home(tmp_path, monkeypatch):
    h = tmp_path / "home"
    h.mkdir()
    monkeypatch.setenv("USERPROFILE", str(h))
    return h


def test_tokenize_roundtrip(home):
    p = str(home / "work" / "a")
    t = pm.tokenize(p)
    assert t.startswith("%USERPROFILE%") and str(home) not in t
    assert pm.expand(t) == os.path.normpath(p)


def test_parse_winget_export():
    text = json.dumps({"Sources": [{"Packages": [{"PackageIdentifier": "Git.Git"}, {"PackageIdentifier": "7zip.7zip"}]},
                                   {"Packages": [{"PackageIdentifier": "Git.Git"}]}]})
    assert pm.parse_winget(text) == ["7zip.7zip", "Git.Git"]


def test_parse_py_list():
    txt = " -V:3.12 *   some\\python.exe\n -V:3.11   other\\python.exe\n -V:Vendor/CPython3.14.7  x\\python.exe\n"
    assert pm.parse_py_list(txt) == ["3.14", "3.12", "3.11"]


def test_parse_tasks_drops_microsoft_and_arguments():
    csv_text = ('"TaskName","Next Run Time","Status"\n"\\Microsoft\\Windows\\X","N/A","Ready"\n'
                '"\\Nightly","N/A","Ready","run.exe --token ' + FAKE[0] + '"\n"\\Nightly","N/A","Ready"\n')
    got = pm.parse_tasks(csv_text)
    assert got == [{"name": "\\Nightly"}]
    assert FAKE[0] not in json.dumps(got)


def make_tree(home):
    v = home / "proj" / ".venv"
    (v / "Lib" / "site-packages" / "requests-2.32.3.dist-info").mkdir(parents=True)
    (v / "Lib" / "site-packages" / "pip-24.0.dist-info").mkdir(parents=True)
    (v / "pyvenv.cfg").write_text(f"home = x\nversion = 3.12.8\ncommand = py -m venv --token {FAKE[0]}\n")
    (home / ".ssh").mkdir()
    (home / ".ssh" / "id_rsa").write_text(f"-----BEGIN PRIVATE KEY-----\n{FAKE[4]}")
    (home / "proj" / ".env").write_text(f"API_KEY={FAKE[1]}\n")
    (home / "proj" / "Cookies").write_text(FAKE[4])
    (home / "creds.json").write_text(json.dumps({"password": FAKE[5], "aws": FAKE[2]}))
    (home / "real").mkdir()
    r = subprocess.run(["cmd", "/c", "mklink", "/J", str(home / "link"), str(home / "real")], capture_output=True)
    return r.returncode == 0


def test_scan_finds_venv_and_junction_and_opens_only_pyvenv_cfg(home, monkeypatch):
    has_link = make_tree(home)
    opened = []
    real_open = builtins.open
    monkeypatch.setattr(pm, "open", lambda f, *a, **k: (opened.append(str(f)), real_open(f, *a, **k))[1], raising=False)
    venvs, junctions = pm.scan([str(home)], 3)
    assert [v["python"] for v in venvs] == ["3.12"]
    assert venvs[0]["packages"] == ["requests==2.32.3"]  # pip itself is not recorded
    assert [Path(o).name for o in opened] == ["pyvenv.cfg"]
    assert has_link
    if has_link:
        assert junctions[0]["path"].endswith("\\link") and junctions[0]["target"].endswith("\\real")


def test_secrets_never_reach_manifest(home, monkeypatch, tmp_path):
    make_tree(home)
    monkeypatch.setenv("FAKE_API_KEY", FAKE[0])
    monkeypatch.setenv("FAKE_PASSWORD", FAKE[5])
    out = tmp_path / "m.json"
    rc = pm.main(["inventory", "-o", str(out), "--root", str(home), "--skip", "winget,tasks", "--env-names"])
    text = out.read_text(encoding="utf-8")
    assert rc == 0
    for s in FAKE:
        assert s not in text, s
    assert str(home) not in text


def test_env_values_never_recorded(monkeypatch):
    monkeypatch.setenv("FAKE_API_KEY", FAKE[0])
    names = pm.env_var_names()
    assert "FAKE_API_KEY" in names or sys.platform == "win32"  # registry list may omit process-only vars
    assert FAKE[0] not in json.dumps(names)


def test_guard_refuses_credential_like_name(home, tmp_path):
    (home / ("sk-" + "A" * 30)).mkdir()
    ((home / ("sk-" + "A" * 30)) / "pyvenv.cfg").write_text("version = 3.12\n")
    out = tmp_path / "m.json"
    with pytest.raises(SystemExit):
        pm.main(["inventory", "-o", str(out), "--root", str(home), "--skip", "winget,tasks"])
    assert not out.exists()


def test_identical_pc_passes():
    m = synth.manifest()
    snap, _ = synth.new_pc(m, rate=0)
    rows = pm.diff(m, snap)
    assert rows and all(r["status"] == "PASS" for r in rows)


def test_planted_problems_are_all_caught_and_nothing_else():
    for seed in range(20):
        m = synth.manifest(n_winget=40, n_venv=10, n_path=15, n_tasks=10, n_junc=8, seed=seed)
        snap, planted = synth.new_pc(m, rate=0.3, seed=seed)
        failed = {(r["section"], r["item"]) for r in pm.diff(m, snap) if r["status"] == "FAIL"}
        assert failed == planted, seed


def test_skip_when_winget_unavailable():
    m = synth.manifest()
    snap, _ = synth.new_pc(m, rate=0)
    snap["winget"] = None
    rows = [r for r in pm.diff(m, snap) if r["section"] == "winget"]
    assert rows and all(r["status"] == "SKIP" for r in rows)


def test_remap_moves_roots():
    m = {"venvs": [{"path": "%USERPROFILE%\\old\\a\\.venv", "python": "3.12", "packages": []}]}
    snap = {"venvs": [{"path": "%USERPROFILE%\\new\\a\\.venv", "python": "3.12", "packages": []}]}
    assert pm.diff(m, snap)[0]["status"] == "FAIL"
    assert pm.diff(m, snap, [("%USERPROFILE%\\old", "%USERPROFILE%\\new")])[0]["status"] == "PASS"


def test_cli_check_exit_codes_and_markdown(tmp_path, capsys):
    m = synth.manifest()
    snap, _ = synth.new_pc(m, rate=0.4, seed=3)
    (tmp_path / "m.json").write_text(json.dumps(m)); (tmp_path / "s.json").write_text(json.dumps(snap))
    md = tmp_path / "c.md"
    assert pm.main(["check", str(tmp_path / "m.json"), "--against", str(tmp_path / "s.json"), "--md", str(md)]) == 1
    out = capsys.readouterr().out
    assert "[FAIL]" in out and "fix:" in out and "NOT READY" in out
    assert "- [ ]" in md.read_text() and "- [x]" in md.read_text()
    good, _ = synth.new_pc(m, rate=0)
    (tmp_path / "g.json").write_text(json.dumps(good))
    assert pm.main(["check", str(tmp_path / "m.json"), "--against", str(tmp_path / "g.json")]) == 0

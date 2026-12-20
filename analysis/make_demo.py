"""Writes the synthetic demo files in examples/ and the captured checker output used by the README images."""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
import synth

man = synth.manifest(n_winget=12, n_venv=3, n_path=5, n_tasks=3, n_junc=2, n_env=2)
snap, planted = synth.new_pc(man, rate=0.35, seed=5)
(ROOT / "examples" / "demo-manifest.json").write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")
(ROOT / "examples" / "demo-new-pc.json").write_text(json.dumps(snap, indent=2) + "\n", encoding="utf-8")
r = subprocess.run([sys.executable, "-I", str(ROOT / "pcmigrate.py"), "check", "examples/demo-manifest.json",
                    "--against", "examples/demo-new-pc.json", "--md", "examples/demo-checklist.md"],
                   cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
(ROOT / "assets" / "src" / "check_output.txt").write_text(r.stdout, encoding="utf-8")
print(r.stdout, "planted:", len(planted), "exit:", r.returncode)

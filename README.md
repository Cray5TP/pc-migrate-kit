<p align="center"><img src="assets/hero.png" alt="Switching PCs? Tick off everything you had. 6,014 of 6,014 planted problems caught on simulated new PCs." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.12%2B-338ced?style=flat-square" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/tests-13_passing-00a888?style=flat-square" alt="13 tests passing">
  <img src="https://img.shields.io/badge/dependencies-none-e76624?style=flat-square" alt="no dependencies">
</p>

<h1 align="center">🧳 6,014 of 6,014 planted gaps caught<br>when checking a "new PC".</h1>

<h3 align="center">pc-migrate-kit writes a Windows PC down as a manifest (apps, Python, venvs, PATH, tasks, folder links), then checks a new PC item by item.<br>One Python file, no installs, and it never copies a secret.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🎯 100%</h2><b>of 6,014 planted problems caught</b><br><sub>200 simulated new PCs, 0 false alarms on 17,786 correct items</sub></td>
<td align="center" width="33%"><h2>⏱️ 2.5 s</h2><b>to inventory a real PC</b><br><sub>81 items, median of 3 runs (winget step skipped, see Limits)</sub></td>
<td align="center" width="33%"><h2>🔒 0 / 8</h2><b>fake secrets reached the manifest</b><br><sub>planted in env, .env, SSH key, cookies, task arguments ...</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="#-words-used-here">📖 Words used here</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Catch test per item type, speed, and secret-leak test" width="100%"></p>

## 🌱 New here?

When you move to a new Windows PC, the hard part is not the files. It is the small things you forgot you had set up: which apps, which Python version, the project folders with their own Python environments, the folders you added to PATH, the job that ran every night, the shortcut folders. You only notice one is missing weeks later, when something breaks. This tool takes a read-only inventory of the old PC and saves it as one small text file. On the new PC it ticks each item off, like a packing list: **PASS** means it is there, **FAIL** means it is missing, and every FAIL comes with the command to fix it. It is for anyone setting up a replacement PC, including people who are not developers. The headline **6,014 of 6,014** means: in a test with 200 pretend new PCs where we deliberately removed or broke items, the checker found every single one and never flagged something that was fine. The pretend PCs are simulated; the speed and secret numbers are from a real run.

> [!IMPORTANT]
> **It never copies secrets.** No API keys, passwords, tokens, cookies, `.env` files, browser profiles, SSH keys or credential stores. It does not even open them. You log in again on the new PC. See [Limits](#%EF%B8%8F-limits) for exactly what is read.

<p align="center"><img src="assets/flow.gif" alt="Scan the old PC, write manifest.json, check the new PC item by item" width="88%"></p>

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before: a blank checklist from memory. After: the checker's real output with PASS and FAIL per item and fix commands." width="100%"></p>

Left: the checklist most people write from memory. Right: what `python pcmigrate.py check` prints for a synthetic new PC with planted gaps. Regenerate with `python analysis/make_demo.py` and `python assets/src/render.py`.

## 🤔 Why

Moving PCs usually means a long list in your head and a lot of "wait, where did I have that?". Copying the whole disk also copies passwords and old clutter. This kit copies nothing: it records *what you had*, and the checker tells you what is still missing.

| Item | How it is read | What the checker verifies | Fix shown on FAIL |
|---|---|---|---|
| 📦 winget apps | `winget export` (JSON) | each package id is installed | `winget install --id ... -e` |
| 🐍 Python versions | `py -0p` | each `major.minor` exists | `winget install --id Python.Python.3.12 -e` |
| 🟩 Node.js | `node --version` | same major version | `winget install --id OpenJS.NodeJS -e` |
| 🧪 venvs | folders containing `pyvenv.cfg` | folder exists, same Python, same packages | `py -3.12 -m venv ...` and `pip install ...` |
| 🛤️ PATH | your PATH variable | each folder is on PATH and exists | where to add it |
| ⏰ scheduled tasks | `schtasks /query` | task name exists (Microsoft's own are skipped) | recreate in Task Scheduler |
| 🔗 folder junctions | folder scan | link exists and points to the same target | `mklink /J ...` |
| 🏷️ env variable names (opt-in) | `--env-names` | the variable is set (value never stored) | `setx NAME <your value>` |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="inventory, check and tests with real output" width="88%"></p>

There is nothing to install except Python 3.12 or newer (standard library only).

```sh
git clone https://github.com/Cray5TP/pc-migrate-kit
cd pc-migrate-kit

# 1) on the OLD PC: read-only scan, writes one file
python pcmigrate.py inventory -o manifest.json

# 2) copy manifest.json to the new PC (it holds no secrets, see below), then:
python pcmigrate.py check manifest.json --md checklist.md
```

Try it without touching your PC, using the synthetic demo files:

```sh
python pcmigrate.py check examples/demo-manifest.json --against examples/demo-new-pc.json
```

Options: `--root FOLDER` (where to look for venvs and junctions, default your user folder), `--depth N` (default 3), `--skip winget,tasks,...`, `--env-names`, `--remap OLD=NEW` (a folder moved), `--json`. The exit code is 1 if anything failed, so you can use it in scripts.

## 📊 Results

Measured on one Windows 11 PC on 2026-12-16, Python 3.12, with `python analysis/measure.py`. Raw numbers are in [analysis/results.json](analysis/results.json).

- **Catch test (simulated).** A synthetic 119-item manifest is turned into a "new PC" with about 25% of items removed or broken (missing app, wrong junction target, venv with missing packages, ...). 200 such PCs: **6,014 planted problems, 6,014 caught, 0 false alarms** on 17,786 correct items.
- **Speed (real PC, read-only).** Inventory **2.0 to 2.7 s** (median 2.5 s, 81 items). The live check, which scans again, took 4.9 s and passed 81/81 against the manifest made minutes earlier. Of that, about 4.6 s is Windows answering the scheduled-task query. Scanning 300 folders with 12 venvs of 150 packages each: 0.1 s. Comparing 953 items: 7.7 ms.
- **Secret-leak test.** 8 fake secrets planted in env values, a `.env` file, an SSH key, `credentials.json`, browser Cookies, browser Login Data, a `pyvenv.cfg` command line and scheduled-task arguments. **0 of 8** reached the manifest.

<table><tr>
<td width="50%"><img src="assets/flow.gif" alt="Fig. 1 flow"><br><sub><b>Fig. 1</b> The three steps: scan, manifest, check.</sub></td>
<td width="50%"><img src="assets/results.png" alt="Fig. 2 results"><br><sub><b>Fig. 2</b> Catch test per item type (simulated), speed, leak test.</sub></td>
</tr></table>

**What good vs. bad looks like:** for the catch test, anything below 100% would mean a gap the checker cannot see, and any false alarm would train you to ignore FAILs. For speed, a few seconds is fine for a one-off move. For the leak test, the only acceptable number is 0.

## ⚙️ How it works

- **Collect.** Small readers call Windows' own tools (`winget export`, `py -0p`, `schtasks`) and walk your folders once, looking for `pyvenv.cfg` (a Python environment) and junctions. Paths are stored with `%USERPROFILE%`-style placeholders, so the manifest works under a different user name.
- **Compare.** `check` collects the same facts on the new PC and compares them with the manifest, one row per item. Because the comparison is plain data in, rows out, it is tested without a real PC.
- **Guard.** Before writing, the manifest is scanned for anything that looks like a key or token; if found, nothing is written.

## 🛠️ Customize

- `--root` to scan more places, `--skip` to leave out a step, `--remap` when a project folder moved to another drive.
- `--md checklist.md` writes a tick-box list you can print.

## ⚠️ Limits

- **What it reads, exactly:** package ids, version numbers, folder paths, task names, and for each venv only `pyvenv.cfg` (the version line) plus the *names* of its `*.dist-info` folders. It does not open any other file. It skips folders such as `AppData`, `.ssh`, `.aws`, `.gnupg`, `node_modules`.
- **winget was not run on the real PC for the numbers.** `winget` keeps its own log files outside this repo, so the measured real-PC run used `--skip winget`. The winget parser is tested on an export-format fixture, not a live run. `winget export` also lists only packages from winget sources.
- The catch test uses **simulated** PCs, so it proves the comparison logic, not that every Windows setup is covered. Real PCs have things this does not record: app settings, licenses, files, drivers.
- Scheduled tasks are matched by name only. The task's program and arguments are deliberately not stored (arguments can hold tokens), so you recreate the task yourself.
- It checks that a venv's packages exist, not that they run. Environment variable *values* are never stored; you set them again.
- Windows only. Real-PC timings vary with the Windows task query (1.4 to 8.4 s in my runs).

## 📖 Words used here

- **Manifest**: the one text file (JSON) that lists what the old PC had. Think of it as a packing list.
- **Inventory**: reading the old PC to fill in that list. It only looks; it changes nothing.
- **winget**: Windows' built-in app installer, run from a terminal. `winget install` adds an app the way an app store would.
- **Python / Node.js**: programming languages many tools need. Several versions can live side by side.
- **venv (virtual environment)**: a folder holding one project's own private copy of Python and its add-on packages, so projects do not disturb each other.
- **Package**: an add-on library installed into Python (for example `requests`).
- **PATH**: a list of folders Windows searches when you type a command. If a folder is not on PATH, typing its program's name says "not found".
- **Scheduled task**: a job Windows starts by itself at a set time, such as a nightly backup. You see them in Task Scheduler.
- **Junction**: a folder that is really a pointer to another folder, so the same files appear in two places without copying.
- **Environment variable**: a named setting (like `MY_SETTING`) that programs can read. Some hold secrets, so this kit records at most the name.
- **Secret**: a password, key, token or cookie that proves who you are. Never stored here.
- **JSON**: a simple text format for lists and settings that both people and programs can read.
- **Simulated / synthetic**: made up by a script on purpose, so that we know exactly which problems were planted.
- **False alarm**: the checker says FAIL for something that is actually fine.
- **Exit code**: the number a program returns when it ends. 0 means success, 1 means at least one FAIL.
- **Median**: the middle value when results are sorted. It ignores one unusually slow or fast run.

## ⭐ If this helped

Star the repo so others find it, and open an issue with what your PC had that the kit could not see.

## 📄 License

MIT

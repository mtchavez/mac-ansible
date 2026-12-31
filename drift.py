"""Report what is installed on this machine but missing from the repo.

Run with `make drift`. Read-only: nothing is installed or removed.
Exits 1 when anything has drifted.
"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import tempfile

import yaml

root = pathlib.Path(__file__).parent
mise_vars = yaml.safe_load((root / "roles/mise/defaults/main.yml").read_text())
os.environ["PATH"] = os.pathsep.join(
    [str(pathlib.Path.home() / ".local/share/mise/shims"), "/opt/homebrew/bin", os.environ["PATH"]]
)


def run(*cmd):
    if not shutil.which(cmd[0]):
        return ""
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def brew():
    # Every profile counts, so an app kept in a profile you skip here is not drift.
    # The vimfiles repo keeps its own Brewfile for the editor and its dependencies.
    files = sorted((root / "brew").glob("*.Brewfile"))
    vimfiles = pathlib.Path.home() / "workspace/vimfiles/Brewfile"
    if vimfiles.exists():
        files.append(vimfiles)
    with tempfile.NamedTemporaryFile("w", suffix=".Brewfile") as merged:
        merged.write("\n".join(p.read_text() for p in files))
        merged.flush()
        out = run("brew", "bundle", "cleanup", f"--file={merged.name}")
    # Drop the hint about --force, which would uninstall everything listed.
    return [l for l in out.splitlines() if l and not l.startswith("Run `brew")]


def mas():
    declared = set(re.findall(r"id: (\d+)", (root / "brew/mas.Brewfile").read_text()))
    return [l.strip() for l in run("mas", "list").splitlines() if l.split()[:1] and l.split()[0] not in declared]


def mise():
    tools = json.loads(run("mise", "ls", "--json") or "{}")
    return sorted(name for name, versions in tools.items() if not any(v.get("source") for v in versions))


def bun():
    installed = re.findall(r"── (\S+)@", run("bun", "pm", "ls", "-g"))
    return sorted(set(installed) - set(mise_vars["mise_bun_globals"]))


def uv():
    installed = [l.split()[0] for l in run("uv", "tool", "list").splitlines() if l and not l.startswith("-")]
    return sorted(set(installed) - set(mise_vars["mise_uv_tools"]))


drifted = False
for title, found in [
    ("Homebrew formulae and casks not in brew/*.Brewfile", brew()),
    ("Mac App Store apps not in brew/mas.Brewfile", mas()),
    ("mise tools not in roles/mise/defaults/main.yml", mise()),
    ("bun globals not in mise_bun_globals", bun()),
    ("uv tools not in mise_uv_tools", uv()),
]:
    if found:
        drifted = True
        print(f"\n{title}:")
        print("\n".join(f"  {item}" for item in found))

print("\nNo drift." if not drifted else "")
raise SystemExit(int(drifted))

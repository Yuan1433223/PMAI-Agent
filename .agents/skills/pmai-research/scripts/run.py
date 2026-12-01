"""Run the local PMAI CLI from the project directory for any Skill client."""

import argparse
import os
from pathlib import Path
import subprocess
import sys


def is_project(path):
    return (path / "pyproject.toml").is_file() and (path / "pmai_agent/__main__.py").is_file()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="PMAI-Agent project directory for a copied Skill")
    parser.add_argument("pmai_args", nargs=argparse.REMAINDER, metavar="-- PMAI_ARGS")
    args = parser.parse_args()
    pmai_args = args.pmai_args
    if pmai_args[:1] == ["--"]:
        pmai_args = pmai_args[1:]
    if not pmai_args:
        parser.error("pass a PMAI command after --, for example -- demo")

    if args.project is None:
        project = next((parent for parent in Path(__file__).resolve().parents if is_project(parent)), None)
        if project is None:
            parser.error("PMAI-Agent project not found. Pass --project with its absolute directory path.")
    else:
        project = args.project.expanduser().resolve()
        if not is_project(project):
            parser.error(f"not a PMAI-Agent project directory: {project}")

    venv_python = project / (".venv/Scripts/python.exe" if os.name == "nt" else ".venv/bin/python")
    python = venv_python if venv_python.is_file() else sys.executable
    try:
        return subprocess.call([python, "-m", "pmai_agent", *pmai_args], cwd=project)
    except OSError as exc:
        print(f"Could not start PMAI-Agent: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

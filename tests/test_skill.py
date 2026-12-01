import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = Path(".agents/skills/pmai-research")


class SkillTests(unittest.TestCase):
    def test_workspace_and_external_skill_share_project_database(self):
        with TemporaryDirectory() as directory:
            workspace = Path(directory)
            project = workspace / "PMAI 项目"
            shutil.copytree(ROOT / SKILL, project / SKILL, ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(ROOT / "pmai_agent", project / "pmai_agent",
                            ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copy2(ROOT / "pyproject.toml", project)
            db = "data/跨客户端样例.sqlite3"

            launched = subprocess.check_output(
                [sys.executable, project / SKILL / "scripts/run.py", "--", "--db", db, "demo"],
                cwd=workspace, encoding="utf-8",
            )
            run = json.loads(launched)
            self.assertTrue((project / db).is_file())
            self.assertFalse((workspace / db).exists())
            self.assertEqual(run["jobs"][0]["fields"]["city"][0]["quote"], "工作地点为深圳")

            external = workspace / ".claude/skills/pmai-research"
            shutil.copytree(project / SKILL, external)
            read_back = subprocess.check_output(
                [sys.executable, external / "scripts/run.py", "--project", project,
                 "--", "--db", db, "show", str(run["id"])],
                cwd=external, encoding="utf-8",
            )
            self.assertEqual(json.loads(read_back), run)

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class SetupTests(unittest.TestCase):
    def test_setup_overwrites_workspace_antigravity_template(self):
        repository_root = Path(__file__).resolve().parents[1]
        source_antigravity = repository_root / "templates" / "ANTIGRAVITY.md"
        if not source_antigravity.is_file():
            self.skipTest("ANTIGRAVITY template is intentionally kept out of GitHub")

        workspace_templates = Path("Projects/client-work/templates")
        with tempfile.TemporaryDirectory() as home:
            target = Path(home) / workspace_templates
            target.mkdir(parents=True)
            workspace_antigravity = target / "ANTIGRAVITY.md"
            workspace_antigravity.write_text("personal version", encoding="utf-8")

            environment = os.environ.copy()
            environment["HOME"] = home
            subprocess.run(
                [sys.executable, "setup.py", "--name"],
                cwd=repository_root,
                env=environment,
                capture_output=True,
                check=True,
                text=True,
            )

            self.assertEqual(
                workspace_antigravity.read_text(encoding="utf-8"),
                source_antigravity.read_text(encoding="utf-8"),
            )


if __name__ == "__main__":
    unittest.main()

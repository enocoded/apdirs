import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class SetupTests(unittest.TestCase):
    def test_setup_copies_templates_to_shared_work_directory(self):
        repository_root = Path(__file__).resolve().parents[1]
        source_instructions = (
            repository_root / "templates" / "agent-archiz.md"
        )
        if not source_instructions.is_file():
            self.skipTest("Project instructions are intentionally kept out of GitHub")

        with tempfile.TemporaryDirectory() as home:
            projects_dir = Path(home) / "Projects"
            work_directory = Path(home) / "Mounted" / "Work"
            for workspace in ("agency-work", "client-work"):
                workspace_target = work_directory / workspace
                workspace_target.mkdir(parents=True)
                (projects_dir / workspace).parent.mkdir(parents=True, exist_ok=True)
                (projects_dir / workspace).symlink_to(workspace_target)

            target = work_directory / "templates"
            target.mkdir(parents=True)
            shared_instructions = target / "agent-archiz.md"
            shared_instructions.write_text("personal version", encoding="utf-8")

            environment = os.environ.copy()
            environment["HOME"] = home
            subprocess.run(
                [sys.executable, "setup.py"],
                cwd=repository_root,
                env=environment,
                capture_output=True,
                check=True,
                text=True,
            )

            self.assertTrue((Path(home) / "Projects/client-work").is_dir())
            self.assertEqual(
                shared_instructions.read_text(encoding="utf-8"),
                source_instructions.read_text(encoding="utf-8"),
            )


if __name__ == "__main__":
    unittest.main()

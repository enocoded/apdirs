import importlib.util
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import call, patch

from src.core import ApdirsCore


class FakeMenuItem:
    def __init__(self, name, label, tip):
        self.name = name
        self.label = label
        self.tip = tip
        self.callback = None

    def connect(self, _signal, callback, *user_data):
        self.callback = lambda: callback(self, *user_data)


class FakeNautilus:
    class MenuProvider:
        pass

    MenuItem = FakeMenuItem


class FakeGObject:
    class GObject:
        pass


class FakeFolder:
    def __init__(self, uri):
        self.uri = uri

    def get_uri(self):
        return self.uri


class NautilusExtensionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        extension_path = (
            Path(__file__).resolve().parents[1]
            / "platforms"
            / "linux-nautilus"
            / "apdirs_nautilus.py"
        )
        repository_module = types.ModuleType("gi.repository")
        repository_module.Nautilus = FakeNautilus
        repository_module.GObject = FakeGObject
        gi_module = types.ModuleType("gi")
        gi_module.repository = repository_module

        spec = importlib.util.spec_from_file_location(
            "apdirs_nautilus_test_extension", extension_path
        )
        cls.extension_module = importlib.util.module_from_spec(spec)
        with patch.dict(
            sys.modules,
            {"gi": gi_module, "gi.repository": repository_module},
        ):
            spec.loader.exec_module(cls.extension_module)

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.projects_dir = self.temp_dir.name
        self.work_directory = os.path.join(self.projects_dir, "mounted", "Work")
        self.workspace_path = os.path.join(self.work_directory, "agency-work")
        self.project_name = "2026-01-15_agency_example"
        os.makedirs(os.path.join(self.work_directory, "templates"))
        os.makedirs(os.path.join(self.workspace_path, self.project_name, "02-production", "ro"))
        os.symlink(
            self.workspace_path,
            os.path.join(self.projects_dir, "agency-work"),
        )
        self.core = ApdirsCore(projects_dir=self.projects_dir)
        self.extension = self.extension_module.ApdirsExtension()

    def tearDown(self):
        self.temp_dir.cleanup()

    def get_items(self, path):
        with patch.object(
            self.extension_module, "ApdirsCore", return_value=self.core
        ):
            return self.extension.get_background_items(FakeFolder(Path(path).as_uri()))

    def test_workspace_menu_has_requested_labels_and_runner_actions(self):
        nested_path = os.path.join(
            self.workspace_path, self.project_name, "02-production", "ro"
        )

        items = self.get_items(nested_path)

        self.assertEqual(
            [item.label for item in items],
            ["New Project Folder", "New Dated Folder"],
        )
        self.assertEqual(
            [item.name for item in items],
            ["Apdirs::NewProject", "Apdirs::AddDatedFolder"],
        )
        with patch.object(self.extension_module.subprocess, "Popen") as popen:
            for item in items:
                item.callback()

        runner_script = os.path.join(
            self.extension_module.REPO_ROOT, "src", "runner.py"
        )
        self.assertEqual(
            popen.call_args_list,
            [
                call([sys.executable, runner_script, "new", "agency-work"]),
                call(
                    [
                        sys.executable,
                        runner_script,
                        "add",
                        "agency-work",
                        self.project_name,
                    ]
                ),
            ],
        )

    def test_workspace_root_passes_workspace_but_not_project(self):
        items = self.get_items(self.workspace_path)

        with patch.object(self.extension_module.subprocess, "Popen") as popen:
            items[1].callback()

        self.assertEqual(
            popen.call_args,
            call(
                [
                    sys.executable,
                    os.path.join(self.extension_module.REPO_ROOT, "src", "runner.py"),
                    "add",
                    "agency-work",
                ]
            ),
        )

    def test_work_directory_offers_actions_without_workspace_argument(self):
        items = self.get_items(self.work_directory)

        self.assertEqual(
            [item.label for item in items],
            ["New Project Folder", "New Dated Folder"],
        )
        with patch.object(self.extension_module.subprocess, "Popen") as popen:
            for item in items:
                item.callback()

        runner_script = os.path.join(
            self.extension_module.REPO_ROOT, "src", "runner.py"
        )
        self.assertEqual(
            popen.call_args_list,
            [
                call(
                    [
                        sys.executable,
                        runner_script,
                        "new",
                    ]
                ),
                call(
                    [
                        sys.executable,
                        runner_script,
                        "add",
                    ]
                ),
            ],
        )

    def test_workspace_menu_is_hidden_outside_supported_workspace(self):
        unsupported_workspace = os.path.join(self.projects_dir, "client-work-old")
        outside_path = os.path.join(self.temp_dir.name, "outside")
        os.makedirs(unsupported_workspace)
        os.makedirs(outside_path)

        for path in (self.projects_dir, unsupported_workspace, outside_path):
            with self.subTest(path=path):
                self.assertEqual(self.get_items(path), [])


if __name__ == "__main__":
    unittest.main()

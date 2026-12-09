import importlib
import os
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

from src.core import ApdirsCore


class RunnerWorkspaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fake_gui_module = types.ModuleType("src.gui")
        fake_gui_module.ApdirsGui = object
        with patch.dict(sys.modules, {"src.gui": fake_gui_module}):
            cls.runner = importlib.import_module("src.runner")

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.projects_dir = self.temp_dir.name
        for workspace in ("agency-work", "client-work"):
            os.makedirs(os.path.join(self.projects_dir, workspace))
        self.agency_project = "2026-01-15_agency_example"
        self.client_project = "2026-01-15_client_example"
        os.makedirs(os.path.join(self.projects_dir, "agency-work", self.agency_project))
        os.makedirs(os.path.join(self.projects_dir, "client-work", self.client_project))

        def core_factory(base_dir=None, template_dir=None, projects_dir=None):
            return ApdirsCore(
                base_dir=base_dir,
                template_dir=template_dir,
                projects_dir=projects_dir or self.projects_dir,
            )

        self.gui = Mock()
        self.gui.prompt_new_project.return_value = (None, None, None)
        self.gui.prompt_select_project.return_value = None
        self.gui.prompt_target_and_label.return_value = (None, None)
        self.core_patcher = patch.object(
            self.runner, "ApdirsCore", side_effect=core_factory
        )
        self.gui_patcher = patch.object(
            self.runner, "ApdirsGui", return_value=self.gui
        )
        self.bookmark_store = Mock()
        self.bookmark_store.load.return_value = []
        self.bookmark_patcher = patch.object(
            self.runner,
            "AgencyBookmarkStore",
            return_value=self.bookmark_store,
        )
        self.core_patcher.start()
        self.gui_patcher.start()
        self.bookmark_patcher.start()

    def tearDown(self):
        self.core_patcher.stop()
        self.gui_patcher.stop()
        self.bookmark_patcher.stop()
        self.temp_dir.cleanup()

    def test_new_project_uses_context_workspace_without_prompting(self):
        self.runner.run_new_project("agency-work")

        self.gui.prompt_select_workspace.assert_not_called()
        self.gui.prompt_new_project.assert_called_once_with(
            agency_bookmarks=[]
        )
        self.bookmark_store.load.assert_called_once_with()
        self.bookmark_store.save.assert_not_called()

    def test_new_project_prompts_for_workspace_without_context(self):
        self.gui.prompt_select_workspace.return_value = "client-work"

        self.runner.run_new_project()

        self.gui.prompt_select_workspace.assert_called_once_with(
            ["agency-work", "client-work"]
        )
        self.gui.prompt_new_project.assert_called_once_with()
        self.bookmark_store.load.assert_not_called()

    def test_new_project_passes_selected_type_to_core(self):
        self.bookmark_store.load.return_value = ["Existing Agency"]

        def create_project_prompt(agency_bookmarks):
            agency_bookmarks.insert(0, "Northline Studio")
            return "Northline Studio", "CAD Model", "cad"

        self.gui.prompt_new_project.side_effect = create_project_prompt
        with patch.object(ApdirsCore, "create_project") as create_project:
            self.runner.run_new_project("agency-work")

        create_project.assert_called_once_with(
            "Northline Studio",
            "CAD Model",
            "cad",
        )
        self.bookmark_store.save.assert_called_once_with(
            ["Northline Studio", "Existing Agency"]
        )

    def test_new_project_reports_bookmark_load_errors(self):
        self.bookmark_store.load.side_effect = OSError("permission denied")

        self.runner.run_new_project("agency-work")

        self.gui.show_error.assert_called_once_with(
            "Could not load agency bookmarks: permission denied"
        )
        self.gui.prompt_new_project.assert_not_called()

    def test_add_dated_folder_uses_context_workspace_projects(self):
        self.runner.run_add_folder("agency-work")

        self.gui.prompt_select_workspace.assert_not_called()
        self.gui.prompt_select_project.assert_called_once_with([self.agency_project])

    def test_add_dated_folder_from_work_prompts_for_workspace_first(self):
        self.gui.prompt_select_workspace.return_value = "agency-work"

        self.runner.run_add_folder()

        self.gui.prompt_select_workspace.assert_called_once_with(
            ["agency-work", "client-work"]
        )
        self.gui.prompt_select_project.assert_called_once_with([self.agency_project])

    def test_add_dated_folder_from_project_skips_project_picker(self):
        self.runner.run_add_folder("agency-work", self.agency_project)

        self.gui.prompt_select_workspace.assert_not_called()
        self.gui.prompt_select_project.assert_not_called()
        self.gui.prompt_target_and_label.assert_called_once_with("02-production/ro")

    def test_add_dated_folder_labels_cad_production_target_as_exports(self):
        os.makedirs(
            os.path.join(
                self.projects_dir,
                "agency-work",
                self.agency_project,
                "02-production",
                "xrefs",
            )
        )

        self.runner.run_add_folder("agency-work", self.agency_project)

        self.gui.prompt_target_and_label.assert_called_once_with(
            "02-production/exports"
        )


if __name__ == "__main__":
    unittest.main()

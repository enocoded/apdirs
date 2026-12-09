import os
import tempfile
import unittest
from datetime import datetime
from unittest.mock import patch

from src.core import ApdirsCore


class ApdirsCoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base_dir = self.temp_dir.name
        self.core = ApdirsCore(
            base_dir=self.base_dir,
            template_dir=os.path.join(self.base_dir, "templates"),
            projects_dir=self.base_dir,
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_default_paths_use_projects_and_shared_work_templates(self):
        core = ApdirsCore(projects_dir=self.base_dir)

        self.assertEqual(core.base_dir, os.path.join(self.base_dir, "client-work"))
        self.assertEqual(
            core.template_dir,
            os.path.join(self.base_dir, "Work", "templates"),
        )

    def test_work_directory_is_resolved_from_linked_workspace_parent(self):
        work_directory = os.path.join(self.base_dir, "mounted", "Work")
        os.makedirs(os.path.join(work_directory, "agency-work"))
        os.makedirs(os.path.join(work_directory, "client-work"))
        for workspace in ("agency-work", "client-work"):
            os.symlink(
                os.path.join(work_directory, workspace),
                os.path.join(self.base_dir, workspace),
            )

        core = ApdirsCore(projects_dir=self.base_dir)

        self.assertEqual(core.get_work_directory(), work_directory)
        self.assertEqual(
            core.template_dir,
            os.path.join(work_directory, "templates"),
        )
        self.assertTrue(core.is_work_directory_path(work_directory))

    def test_get_workspaces_returns_existing_supported_directories(self):
        for workspace in ("agency-work", "client-work", "personal"):
            os.makedirs(os.path.join(self.base_dir, workspace))
        with open(os.path.join(self.base_dir, "not-a-workspace"), "w") as file:
            file.write("not a directory")

        self.assertEqual(
            self.core.get_workspaces(),
            ["agency-work", "client-work"],
        )

    def test_get_workspaces_returns_empty_when_no_supported_workspace_exists(self):
        self.assertEqual(self.core.get_workspaces(), [])

    def test_get_workspace_for_path_accepts_workspace_roots_and_descendants(self):
        workspace_path = os.path.join(self.base_dir, "agency-work")
        nested_path = os.path.join(workspace_path, "project", "assets")
        os.makedirs(nested_path)

        self.assertEqual(
            self.core.get_workspace_for_path(workspace_path),
            "agency-work",
        )
        self.assertEqual(
            self.core.get_workspace_for_path(nested_path),
            "agency-work",
        )

    def test_get_workspace_for_path_rejects_paths_outside_supported_workspaces(self):
        os.makedirs(os.path.join(self.base_dir, "client-work"))
        os.makedirs(os.path.join(self.base_dir, "client-work-backup"))
        outside_path = os.path.join(self.temp_dir.name, "outside")
        os.makedirs(outside_path)

        for path in (
            self.base_dir,
            os.path.join(self.base_dir, "client-work-backup"),
            outside_path,
        ):
            with self.subTest(path=path):
                self.assertIsNone(self.core.get_workspace_for_path(path))

    def test_get_workspace_for_path_supports_symlinked_workspace_directories(self):
        actual_workspace = os.path.join(self.temp_dir.name, "mounted", "agency")
        os.makedirs(os.path.join(actual_workspace, "project"))
        workspace_link = os.path.join(self.base_dir, "agency-work")
        os.symlink(actual_workspace, workspace_link)

        self.assertEqual(
            self.core.get_workspace_for_path(os.path.join(actual_workspace, "project")),
            "agency-work",
        )
        self.assertEqual(
            self.core.get_workspace_for_path(os.path.join(workspace_link, "project")),
            "agency-work",
        )

    def test_is_work_directory_path_accepts_work_root_and_descendants(self):
        work_directory = os.path.join(self.base_dir, "Work")
        templates_directory = os.path.join(work_directory, "templates")
        os.makedirs(templates_directory)

        self.assertTrue(self.core.is_work_directory_path(work_directory))
        self.assertTrue(self.core.is_work_directory_path(templates_directory))
        self.assertFalse(self.core.is_work_directory_path(self.base_dir))

    def test_get_project_for_path_returns_project_for_nested_project_paths(self):
        workspace_path = os.path.join(self.base_dir, "agency-work")
        project_name = "2026-01-15_agency_example"
        nested_path = os.path.join(
            workspace_path, project_name, "02-production", "ro"
        )
        os.makedirs(nested_path)

        self.assertEqual(self.core.get_project_for_path(nested_path), project_name)
        self.assertIsNone(self.core.get_project_for_path(workspace_path))
        self.assertIsNone(
            self.core.get_project_for_path(os.path.join(workspace_path, "other-folder"))
        )

    def test_create_project_creates_structure_and_copies_template(self):
        template_dir = os.path.join(self.base_dir, "templates")
        os.makedirs(template_dir)
        template_path = os.path.join(template_dir, "brief-template.docx")
        with open(template_path, "wb") as template:
            template.write(b"test brief")
        instructions_path = os.path.join(
            template_dir, "agent-archiz.md"
        )
        with open(instructions_path, "w", encoding="utf-8") as instructions:
            instructions.write("archviz instructions")
        blend_template_dir = os.path.join(template_dir, "blend")
        os.makedirs(blend_template_dir)
        with open(
            os.path.join(blend_template_dir, "scene-template.blend"),
            "wb",
        ) as blend_template:
            blend_template.write(b"blend template")
        docs_template_dir = os.path.join(template_dir, "docs")
        os.makedirs(docs_template_dir)
        with open(
            os.path.join(docs_template_dir, "readme.txt"),
            "w",
            encoding="utf-8",
        ) as document:
            document.write("shared project document")
        agents_template_dir = os.path.join(template_dir, "agents")
        os.makedirs(agents_template_dir)
        with open(
            os.path.join(agents_template_dir, "planner.md"),
            "w",
            encoding="utf-8",
        ) as agent:
            agent.write("project agent")

        with patch("src.core.datetime") as mocked_datetime:
            mocked_datetime.now.return_value = datetime(2026, 11, 11)
            project_path = self.core.create_project("Example Client", "Modern Interior")
        today = "2026-11-11"
        project_name = f"{today}_example-client_modern-interior"

        self.assertEqual(os.path.basename(project_path), project_name)
        for relative_path in (
            f"01-inputs/{today}/drawings",
            f"01-inputs/{today}/refs/plans",
            f"01-inputs/{today}/refs/photos",
            f"01-inputs/{today}/insps",
            f"01-inputs/{today}/docs",
            "02-production/blend",
            "02-production/components",
            "02-production/export",
            "02-production/assets/maps",
            "02-production/assets/meshes",
            "02-production/assets/hdris",
            "02-production/ro",
            "02-production/post",
            "03-deliverables",
        ):
            with self.subTest(path=relative_path):
                self.assertTrue(os.path.isdir(os.path.join(project_path, relative_path)))
        self.assertFalse(os.path.exists(os.path.join(project_path, "agents")))
        self.assertFalse(os.path.exists(os.path.join(project_path, "02-production/refs")))

        brief_path = os.path.join(
            project_path,
            "01-inputs",
            today,
            f"{today}_modern-interior_brief.docx",
        )
        with open(brief_path, "rb") as brief:
            self.assertEqual(brief.read(), b"test brief")
        with open(
            os.path.join(project_path, "02-production", "blend", "scene-template.blend"),
            "rb",
        ) as blend_template:
            self.assertEqual(blend_template.read(), b"blend template")
        with open(
            os.path.join(project_path, "01-inputs", today, "docs", "readme.txt"),
            "r",
            encoding="utf-8",
        ) as document:
            self.assertEqual(document.read(), "shared project document")
        instructions_destination = os.path.join(
            project_path, "agent-archiz.md"
        )
        with open(instructions_destination, "r", encoding="utf-8") as instructions:
            self.assertEqual(instructions.read(), "archviz instructions")

    def test_create_cad_project_uses_cad_layout_and_template_trees(self):
        template_dir = os.path.join(self.base_dir, "templates")
        cad_templates = os.path.join(template_dir, "cad")
        docs_dir = os.path.join(template_dir, "docs")
        agents_dir = os.path.join(template_dir, "agents")
        os.makedirs(cad_templates)
        os.makedirs(docs_dir)
        os.makedirs(agents_dir)
        with open(
            os.path.join(template_dir, "agent-cad.md"),
            "w",
            encoding="utf-8",
        ) as instructions:
            instructions.write("CAD application instructions")
        with open(os.path.join(cad_templates, "base.dwg"), "wb") as template:
            template.write(b"cad model template")
        with open(
            os.path.join(docs_dir, "brief-template.docx"),
            "wb",
        ) as template:
            template.write(b"CAD brief")
        with open(os.path.join(docs_dir, "standards.pdf"), "wb") as template:
            template.write(b"CAD standards")
        with open(
            os.path.join(agents_dir, "cad-review.md"),
            "w",
            encoding="utf-8",
        ) as template:
            template.write("CAD review instructions")

        with patch("src.core.datetime") as mocked_datetime:
            mocked_datetime.now.return_value = datetime(2026, 11, 11)
            project_path = self.core.create_project(
                "Example Client", "CAD Model", "CAD"
            )

        today = "2026-11-11"
        for relative_path in (
            f"01-inputs/{today}/docs",
            "02-production/xrefs",
            "02-production/libraries",
            "02-production/exports",
            "03-deliverables",
        ):
            with self.subTest(path=relative_path):
                self.assertTrue(os.path.isdir(os.path.join(project_path, relative_path)))
        self.assertFalse(os.path.exists(os.path.join(project_path, "agents")))
        for relative_path in (
            "02-production/models",
            "02-production/drawings",
            "02-production/details",
            "02-production/ro",
        ):
            with self.subTest(path=relative_path):
                self.assertFalse(os.path.exists(os.path.join(project_path, relative_path)))
        self.assertFalse(os.path.exists(os.path.join(project_path, "02-production/blend")))

        with open(
            os.path.join(project_path, "02-production", "base.dwg"),
            "rb",
        ) as template:
            self.assertEqual(template.read(), b"cad model template")
        with open(
            os.path.join(project_path, "01-inputs", today, "docs", "standards.pdf"),
            "rb",
        ) as template:
            self.assertEqual(template.read(), b"CAD standards")
        with open(
            os.path.join(project_path, "agent-cad.md"),
            "r",
            encoding="utf-8",
        ) as instructions:
            self.assertEqual(instructions.read(), "CAD application instructions")
        with open(
            os.path.join(
                project_path,
                "01-inputs",
                today,
                f"{today}_cad-model_brief.docx",
            ),
            "rb",
        ) as brief:
            self.assertEqual(brief.read(), b"CAD brief")

    def test_create_project_rejects_empty_names(self):
        with self.assertRaises(ValueError):
            self.core.create_project(" ", "valid-project")

    def test_create_project_rejects_unknown_type(self):
        with self.assertRaises(ValueError):
            self.core.create_project("Example Client", "Unsupported", "revit")

    def test_create_project_does_not_copy_instructions_when_template_is_missing(self):
        template_dir = os.path.join(self.base_dir, "templates")
        os.makedirs(template_dir)

        with patch("src.core.datetime") as mocked_datetime:
            mocked_datetime.now.return_value = datetime(2026, 11, 11)
            project_path = self.core.create_project("Example Client", "Modern Interior")

        self.assertFalse(
            os.path.exists(
                os.path.join(project_path, "agent-archiz.md")
            )
        )

    def test_get_ongoing_projects_returns_sorted_valid_project_directories(self):
        valid_projects = (
            "2026-01-15_example-client_modern-interior",
            "2026-02-02_studio-example_lakeside-house",
        )
        invalid_entries = (
            "not-a-project",
            "2026-13-02_client_project",
            "2026-02-02__missing-client",
        )
        for entry in valid_projects + invalid_entries:
            os.makedirs(os.path.join(self.base_dir, entry))
        with open(os.path.join(self.base_dir, "2026-03-10_client_file"), "w") as file:
            file.write("not a directory")

        self.assertEqual(self.core.get_ongoing_projects(), sorted(valid_projects))

    def test_add_dated_input_folder_creates_subfolders_and_copies_template(self):
        project_name = "2026-01-15_example-client_modern-interior"
        project_path = os.path.join(self.base_dir, project_name)
        os.makedirs(project_path)
        template_dir = os.path.join(self.base_dir, "templates")
        os.makedirs(template_dir)
        template_path = os.path.join(template_dir, "brief-template.docx")
        with open(template_path, "wb") as template:
            template.write(b"test brief")

        with patch("src.core.datetime") as mocked_datetime:
            mocked_datetime.now.return_value = datetime(2026, 11, 11)
            folder_path = self.core.add_dated_folder(
                project_name, "1", "Client Revision"
            )
        expected_name = "2026-11-11_client-revision"

        self.assertEqual(os.path.basename(folder_path), expected_name)
        for subfolder in ("drawings", "refs/plans", "refs/photos", "insps"):
            with self.subTest(subfolder=subfolder):
                self.assertTrue(os.path.isdir(os.path.join(folder_path, subfolder)))
        self.assertTrue(
            os.path.isfile(os.path.join(folder_path, f"{expected_name}_brief.docx"))
        )

    def test_add_dated_deliverable_folder_uses_deliverables_directory(self):
        project_name = "2026-01-15_example-client_modern-interior"
        with patch("src.core.datetime") as mocked_datetime:
            mocked_datetime.now.return_value = datetime(2026, 11, 11)
            folder_path = self.core.add_dated_folder(project_name, "2")

        self.assertEqual(
            folder_path,
            os.path.join(
                self.base_dir,
                project_name,
                "03-deliverables",
                "2026-11-11",
            ),
        )

    def test_add_dated_production_folder_uses_ro_directory(self):
        project_name = "2026-01-15_example-client_modern-interior"
        with patch("src.core.datetime") as mocked_datetime:
            mocked_datetime.now.return_value = datetime(2026, 11, 11)
            folder_path = self.core.add_dated_folder(
                project_name, "3", "Client Review"
            )

        self.assertEqual(
            folder_path,
            os.path.join(
                self.base_dir,
                project_name,
                "02-production",
                "ro",
                "2026-11-11_client-review",
            ),
        )

    def test_add_dated_production_folder_uses_exports_for_cad_projects(self):
        project_name = "2026-01-15_example-client_cad-model"
        xrefs_path = os.path.join(
            self.base_dir, project_name, "02-production", "xrefs"
        )
        os.makedirs(xrefs_path)
        with patch("src.core.datetime") as mocked_datetime:
            mocked_datetime.now.return_value = datetime(2026, 11, 11)
            folder_path = self.core.add_dated_folder(
                project_name, "3", "Client Review"
            )

        self.assertEqual(
            folder_path,
            os.path.join(
                self.base_dir,
                project_name,
                "02-production",
                "exports",
                "2026-11-11_client-review",
            ),
        )

    def test_add_dated_folder_rejects_unknown_target_type(self):
        with self.assertRaises(ValueError):
            self.core.add_dated_folder("project", "unknown")


if __name__ == "__main__":
    unittest.main()

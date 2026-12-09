import os
import shutil
from datetime import datetime

class ApdirsCore:
    WORKSPACE_NAMES = ("agency-work", "client-work")

    def __init__(self, base_dir=None, template_dir=None, projects_dir=None):
        self.projects_dir = projects_dir or os.path.expanduser("~/Projects")
        self.base_dir = base_dir or os.path.join(self.projects_dir, "client-work")
        self.template_dir = template_dir or os.path.join(
            self.get_work_directory(), "templates"
        )

    def get_workspaces(self):
        return [
            workspace
            for workspace in self.WORKSPACE_NAMES
            if os.path.isdir(os.path.join(self.projects_dir, workspace))
        ]

    def get_workspace_for_path(self, path):
        for workspace in self.get_workspaces():
            workspace_path = os.path.join(self.projects_dir, workspace)
            if self._is_within_directory(path, workspace_path):
                return workspace

        return None

    def get_project_for_path(self, path):
        workspace = self.get_workspace_for_path(path)
        if workspace is None:
            return None

        workspace_path = os.path.realpath(
            os.path.join(self.projects_dir, workspace)
        )
        relative_path = os.path.relpath(os.path.realpath(path), workspace_path)
        if relative_path == os.curdir:
            return None

        project_name = relative_path.split(os.sep, 1)[0]
        workspace_core = ApdirsCore(
            base_dir=os.path.join(self.projects_dir, workspace),
            template_dir=self.template_dir,
            projects_dir=self.projects_dir,
        )
        if project_name in workspace_core.get_ongoing_projects():
            return project_name

        return None

    def is_work_directory_path(self, path):
        work_directory = self.get_work_directory()
        return os.path.isdir(work_directory) and self._is_within_directory(
            path, work_directory
        )

    def get_work_directory(self):
        projects_work_directory = os.path.join(self.projects_dir, "Work")
        if os.path.isdir(projects_work_directory):
            return projects_work_directory

        linked_workspace_parents = {
            os.path.dirname(
                os.path.realpath(os.path.join(self.projects_dir, workspace))
            )
            for workspace in self.get_workspaces()
        }
        if len(linked_workspace_parents) == 1:
            linked_work_directory = linked_workspace_parents.pop()
            if (
                os.path.basename(linked_work_directory) == "Work"
                and os.path.isdir(linked_work_directory)
            ):
                return linked_work_directory

        return projects_work_directory

    @staticmethod
    def _is_within_directory(path, directory):
        candidate_path = os.path.realpath(path)
        directory_path = os.path.realpath(directory)
        try:
            return os.path.commonpath((directory_path, candidate_path)) == directory_path
        except ValueError:
            return False

    def create_project(self, client_input, project_input, project_type="archviz"):
        client_name = client_input.strip().lower().replace(" ", "-")
        project_slug = project_input.strip().lower().replace(" ", "-")
        project_type = project_type.strip().lower()

        if not client_name or not project_slug:
            raise ValueError("Client name and project slug cannot be empty.")
        if project_type not in ("archviz", "cad"):
            raise ValueError(f"Unknown project type: {project_type}")

        current_date = datetime.now().strftime("%Y-%m-%d")
        project_folder = f"{current_date}_{client_name}_{project_slug}"
        full_path = os.path.join(self.base_dir, project_folder)

        # Create structured directories
        input_path = os.path.join(full_path, "01-inputs", current_date)
        for sub in ["drawings", "refs/plans", "refs/photos", "insps"]:
            os.makedirs(os.path.join(input_path, sub), exist_ok=True)

        production_path = os.path.join(full_path, "02-production")
        if project_type == "archviz":
            production_subfolders = (
                "blend",
                "components",
                "export",
                "assets/maps",
                "assets/meshes",
                "assets/hdris",
                "ro",
                "post",
            )
            type_template_target = os.path.join(production_path, "blend")
            instruction_filename = "agent-archiz.md"
        else:
            production_subfolders = (
                "xrefs",
                "libraries",
                "exports",
            )
            type_template_target = production_path
            instruction_filename = "agent-cad.md"

        for sub in production_subfolders:
            os.makedirs(os.path.join(production_path, sub), exist_ok=True)

        os.makedirs(os.path.join(full_path, "03-deliverables"), exist_ok=True)

        self._copy_template_tree(
            os.path.join(
                self.template_dir,
                "blend" if project_type == "archviz" else "cad",
            ),
            type_template_target,
        )
        self._copy_template_tree(
            os.path.join(self.template_dir, "docs"),
            os.path.join(input_path, "docs"),
        )
        # Copy brief template if available
        brief_src = self._brief_template_path()
        if brief_src:
            brief_dst = os.path.join(
                input_path, f"{current_date}_{project_slug}_brief.docx"
            )
            shutil.copy(brief_src, brief_dst)

        instructions_src = os.path.join(self.template_dir, instruction_filename)
        if os.path.isfile(instructions_src):
            instructions_dst = os.path.join(full_path, instruction_filename)
            shutil.copy(instructions_src, instructions_dst)

        return full_path

    @staticmethod
    def _copy_template_tree(source, destination):
        if os.path.isdir(source):
            shutil.copytree(source, destination, dirs_exist_ok=True)

    def _brief_template_path(self):
        candidates = (
            os.path.join(self.template_dir, "docs", "brief-template.docx"),
            os.path.join(self.template_dir, "brief-template.docx"),
        )
        return next((path for path in candidates if os.path.isfile(path)), None)

    def get_production_dated_folder_target(self, project_name):
        project_path = os.path.join(self.base_dir, project_name)
        production_path = os.path.join(project_path, "02-production")
        is_cad_project = os.path.isfile(
            os.path.join(project_path, "agent-cad.md")
        ) or os.path.isdir(os.path.join(production_path, "xrefs"))
        target_folder = "exports" if is_cad_project else "ro"
        return os.path.join("02-production", target_folder)

    def get_ongoing_projects(self):
        if not os.path.exists(self.base_dir):
            return []

        projects = []
        for directory in os.listdir(self.base_dir):
            if directory.startswith(".") or not os.path.isdir(os.path.join(self.base_dir, directory)):
                continue

            try:
                date, client, project = directory.split("_", 2)
                if datetime.strptime(date, "%Y-%m-%d").strftime("%Y-%m-%d") != date:
                    continue
            except ValueError:
                continue

            if client and project:
                projects.append(directory)

        return sorted(projects)

    def add_dated_folder(self, project_name, target_type, label_input=""):
        selected_project_path = os.path.join(self.base_dir, project_name)
        target_directories = {
            "1": "01-inputs",
            "2": "03-deliverables",
        }
        try:
            target_directory = (
                self.get_production_dated_folder_target(project_name)
                if target_type == "3"
                else target_directories[target_type]
            )
        except KeyError as error:
            raise ValueError(f"Unknown dated-folder target: {target_type}") from error

        target_dir = os.path.join(selected_project_path, target_directory)
        today = datetime.now().strftime("%Y-%m-%d")
        if not label_input.strip():
            folder_name = today
        else:
            clean_label = label_input.strip().lower().replace(" ", "-")
            folder_name = f"{today}_{clean_label}"

        final_target = os.path.join(target_dir, folder_name)
        os.makedirs(final_target, exist_ok=True)

        if target_type == "1":
            for sub in ["drawings", "refs/plans", "refs/photos", "insps"]:
                os.makedirs(os.path.join(final_target, sub), exist_ok=True)

            brief_src = self._brief_template_path()
            if brief_src:
                brief_dst = os.path.join(final_target, f"{folder_name}_brief.docx")
                shutil.copy(brief_src, brief_dst)

        return final_target
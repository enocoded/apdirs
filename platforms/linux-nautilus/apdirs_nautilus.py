import os
import subprocess
import sys
import urllib.parse
from pathlib import Path
from gi.repository import Nautilus, GObject

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from src.core import ApdirsCore

VERSION = Path(REPO_ROOT, "VERSION").read_text(encoding="utf-8").strip()

class ApdirsExtension(GObject.GObject, Nautilus.MenuProvider):
    def __init__(self):
        super().__init__()

    def get_file_items(self, files):
        return []

    def get_background_items(self, current_folder):
        if not current_folder:
            return []

        folder_uri = urllib.parse.urlsplit(current_folder.get_uri())
        if folder_uri.scheme != "file" or folder_uri.netloc not in ("", "localhost"):
            return []

        folder_path = urllib.parse.unquote(folder_uri.path)
        core = ApdirsCore()
        workspace_name = core.get_workspace_for_path(folder_path)
        project_name = core.get_project_for_path(folder_path)
        if workspace_name is None and not core.is_work_directory_path(folder_path):
            return []

        item_new = Nautilus.MenuItem(
            name="Apdirs::NewProject",
            label="New Project Folder",
            tip="Create a new project folder",
        )
        item_new.connect(
            "activate", self.menu_new_project_clicked, workspace_name
        )

        item_add = Nautilus.MenuItem(
            name="Apdirs::AddDatedFolder",
            label="New Dated Folder",
            tip="Add a dated folder to an existing project",
        )
        item_add.connect(
            "activate", self.menu_add_folder_clicked, workspace_name, project_name
        )

        return [item_new, item_add]

    def menu_new_project_clicked(self, *args):
        workspace_name = args[1] if len(args) > 1 else None
        runner_script = os.path.join(REPO_ROOT, "src", "runner.py")
        command = [sys.executable, runner_script, "new"]
        if workspace_name is not None:
            command.append(workspace_name)
        subprocess.Popen(command)

    def menu_add_folder_clicked(self, *args):
        workspace_name = args[1] if len(args) > 1 else None
        project_name = args[2] if len(args) > 2 else None
        runner_script = os.path.join(REPO_ROOT, "src", "runner.py")
        command = [sys.executable, runner_script, "add"]
        if workspace_name is not None:
            command.append(workspace_name)
        if project_name is not None:
            command.append(project_name)
        subprocess.Popen(command)
import sys
import os

# Ensure repository root is in Python path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from src.core import ApdirsCore
from src.bookmarks import AgencyBookmarkStore
from src.gui import ApdirsGui

def run_new_project(workspace_name=None):
    core = ApdirsCore()
    gui = ApdirsGui()
    workspaces = core.get_workspaces()
    if not workspaces:
        gui.show_error(f"No supported workspaces found in {core.projects_dir}.")
        return

    if workspace_name is None:
        selected_workspace = gui.prompt_select_workspace(workspaces)
    elif workspace_name in workspaces:
        selected_workspace = workspace_name
    else:
        gui.show_error(f"Workspace is unavailable: {workspace_name}")
        return

    if not selected_workspace:
        return

    core = ApdirsCore(
        base_dir=os.path.join(core.projects_dir, selected_workspace),
        template_dir=core.template_dir,
        projects_dir=core.projects_dir,
    )
    agency_bookmarks = None
    bookmark_store = None
    if selected_workspace == "agency-work":
        bookmark_store = AgencyBookmarkStore()
        try:
            agency_bookmarks = bookmark_store.load()
        except (OSError, ValueError) as error:
            gui.show_error(f"Could not load agency bookmarks: {error}")
            return

        original_bookmarks = list(agency_bookmarks)
        client, project, project_type = gui.prompt_new_project(
            agency_bookmarks=agency_bookmarks
        )
        if agency_bookmarks != original_bookmarks:
            try:
                bookmark_store.save(agency_bookmarks)
            except (OSError, ValueError) as error:
                gui.show_error(f"Could not save agency bookmarks: {error}")
    else:
        client, project, project_type = gui.prompt_new_project()

    if client and project:
        try:
            core.create_project(client, project, project_type)
            gui.show_success("Project directory structure created successfully!")
        except Exception as e:
            gui.show_error(str(e))

def run_add_folder(workspace_name=None, project_name=None):
    core = ApdirsCore()
    gui = ApdirsGui()
    workspaces = core.get_workspaces()
    if not workspaces:
        gui.show_error(f"No supported workspaces found in {core.projects_dir}.")
        return

    if workspace_name is None:
        selected_workspace = gui.prompt_select_workspace(workspaces)
    elif workspace_name in workspaces:
        selected_workspace = workspace_name
    else:
        gui.show_error(f"Workspace is unavailable: {workspace_name}")
        return

    if not selected_workspace:
        return

    core = ApdirsCore(
        base_dir=os.path.join(core.projects_dir, selected_workspace),
        template_dir=core.template_dir,
        projects_dir=core.projects_dir,
    )
    projects = core.get_ongoing_projects()
    if not projects:
        gui.show_error(f"No ongoing projects found in {selected_workspace} workspace.")
        return

    if project_name is None:
        selected_project = gui.prompt_select_project(projects)
    elif project_name in projects:
        selected_project = project_name
    else:
        gui.show_error(
            f"Project is unavailable in {selected_workspace} workspace: {project_name}"
        )
        return

    if not selected_project:
        return

    production_target = core.get_production_dated_folder_target(selected_project)
    target_type, label = gui.prompt_target_and_label(production_target)
    if not target_type:
        return

    try:
        core.add_dated_folder(selected_project, target_type, label)
        gui.show_success(f"Dated folder successfully created in {selected_project}!")
    except Exception as e:
        gui.show_error(str(e))

if __name__ == "__main__":
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "new":
            workspace_name = sys.argv[2] if len(sys.argv) > 2 else None
            run_new_project(workspace_name)
        elif cmd == "add":
            workspace_name = sys.argv[2] if len(sys.argv) > 2 else None
            project_name = sys.argv[3] if len(sys.argv) > 3 else None
            run_add_folder(workspace_name, project_name)
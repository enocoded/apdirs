# Apdirs - Project Manager

Apdirs is a standardized project directory management tool for Archviz and CAD projects on Ubuntu GNOME. It automates clean 3-tier folder hierarchies (`01-inputs`, `02-production`, `03-deliverables`), applies project-type templates, and integrates directly into GNOME Files (Nautilus) via right-click context menus.

The GTK 4 dialogs use the selected GNOME accent color for primary buttons, with rounded corners and hover/pressed states configured in `src/style.py`. Other controls inherit the selected Ubuntu theme. Legacy Tkinter and GTK 3 implementations are preserved in `src/backup/`.

To preview the dialogs without creating or changing any project files, run:
```bash
python3 tests/ui_test.py
```
Pass `create`, `agency`, `bookmarks`, `workspace`, `select`, `target`,
`success`, or `error` to preview one dialog. The `agency` preview shows compact,
horizontally scrollable company tags, an inline clear button, and the bookmark
manager; previews use sample data only and do not save changes.
Press Enter to activate a dialog's primary action or Escape to close it.

## Development checks

GitHub Actions runs the automated core tests, Python syntax checks, and Linux
shell syntax checks on Ubuntu for pushes and pull requests. GTK previews remain
manual. Current CI/CD decisions and future release and Windows plans are tracked
in [CI_CD_PLAN.md](CI_CD_PLAN.md).

## Features
- **Instant Project Initialization:** Creates structured input, production, and deliverable subdirectories instantly.
- **Archviz and CAD Projects:** Choose the project type to create its matching production layout and apply its templates.
- **Agency Bookmarks:** Save agency names per user, select them as tags when creating projects in `agency-work`, and keep the most recently used name first.
- **Template Automation:** Automatically copies and timestamps master `.docx` project briefs.
- **Ongoing Project Management:** Easily inject dated folders (`YYYY-MM-DD` or `YYYY-MM-DD_label`) into existing client workspaces.
- **Nautilus Integration:** Native GUI popup dialogs right inside your file manager.

The selected type's templates are copied from `Work/templates/cad` or
`Work/templates/blend`; shared `docs` templates go under the dated `01-inputs`
folder. When available, `agent-archiz.md` or `agent-cad.md` is
copied into the project root according to the selected project type. Project
creation does not create or copy an `agents` directory.
CAD projects create `xrefs`, `libraries`, and `exports` under
`02-production`; their dated production folders are created under
`02-production/exports`. Archviz keeps its existing `02-production/ro` target.

Agency bookmarks are stored in the user's Apdirs configuration directory
(`$XDG_CONFIG_HOME/apdirs/agency-bookmarks.json`, or
`~/.config/apdirs/agency-bookmarks.json` when `XDG_CONFIG_HOME` is unset).

## Installation on Ubuntu

The installer adds the `apdirs` command alongside the Nautilus extension and installs the Apdirs icon and desktop entry. The entry opens `~/Projects/client-work` in Nautilus. Right-click in the shared `Work` directory to choose a workspace, or inside an existing `agency-work` or `client-work` workspace to create a project directly there. **New Dated Folder** searches the selected workspace's projects, prompting for a workspace first only when opened from `Work`; when opened inside a project it goes straight to the target-folder choices (`01-inputs`, `02-production/ro`, or `03-deliverables`). GTK dialogs opened from Nautilus also use the Apdirs icon in the desktop shell. The CLI remains terminal-only and has no desktop icon. By default, the command installs to `~/.local/bin`. To choose another directory, set `APDIRS_BIN_DIR` when running the installer:
```bash
APDIRS_BIN_DIR="$HOME/bin" platforms/linux-nautilus/install.sh
```
Make sure the chosen directory is on your `PATH` to run `apdirs` directly. If an `apdirs` file already exists there, the installer preserves it as `apdirs.backup`.

Package setup copies the repository's template tree into `templates` in the
shared `Work` directory. When workspaces are symlinked, Apdirs resolves this
directory from their shared parent; otherwise it uses `~/Projects/Work`.

1. Clone or download the repository:
   ```bash
   cd ~/GitHub/apdirs
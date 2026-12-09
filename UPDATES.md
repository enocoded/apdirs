# Changelog

Entries are listed in reverse chronological order; add new updates at the top.

## Architectural CAD drafting guidance — 2026-12-09

- Reworked the CAD project instructions around 2D architectural drafting, coordinated drawing sets, and practical drawing QA.
- Added environment discovery, safe checkpoints, reference-scale calibration, and a verify-after-edit workflow for CAD automation.

## CAD production layout — 2026-12-09

- Removed `models`, `drawings`, `details`, and `ro` from the generated CAD production layout.
- Route CAD dated production folders to `02-production/exports`; preserve Archviz's `ro` target.

## Project agent folders — 2026-12-09

- Stop creating or copying `agents` directories in new projects.

## Project-specific instructions — 2026-12-09

- Split project guidance into Archviz and CAD instruction files and copy the matching file into each project root.

## Agency company bookmarks — 2026-12-09

- Added per-user agency bookmarks with management controls in the `agency-work` project dialog.
- Added case-insensitive filtering for placeholder names and recent-use ordering.

## CAD project templates — 2026-12-09

- Added project-type selection for Archviz and CAD, preserving the existing Archviz structure.
- Added CAD production folders and copies from the `cad`, `docs`, and `agents` template directories.

## Dialog keyboard handling — 2026-12-09

- Added Enter-key activation for primary actions and Escape-key cancellation to all Apdirs modal dialogs.

## Nautilus workspace actions — 2026-12-09

- Added the requested project actions within supported workspace directories and descendants.
- Fixed workspace detection when a supported directory is a symlink.
- Added the `Work` directory as a workspace-selection context and renamed the actions to **New Project Folder** and **New Dated Folder**.
- Skip workspace selection when project creation starts within a known workspace.
- Scope dated-project discovery to the context workspace, or ask for a workspace when opened from `Work`.
- From a recognized project path, skip project selection and offer dated folders in `01-inputs`, `02-production/ro`, or `03-deliverables`.

## Workspace selection — 2026-12-09

- Added workspace selection for new projects in existing `agency-work` and `client-work` directories under `~/Projects`.
- Copy the repository template tree into the shared `Work/templates` directory during setup.
- Updated the terminal command to read shared templates while preserving its existing `client-work` destination.
- Added automated workspace discovery and shared-template setup checks.

## CI compatibility — 2026-12-03

- Run Python 3.8 on Ubuntu 22.04, where the setup action provides that version.

## Experimental feature — 2026-12-03

- ANTIGRAVITY integration remains experimental.

## CI foundation — 2026-11-11

- Added Ubuntu GitHub Actions checks for core tests, Python syntax, and Linux shell syntax.
- Renamed the GTK preview script to `tests/ui_test.py` so unittest discovery does not import GTK in headless CI.
- Recorded that CD/release automation is deferred and Windows 11 CI will be added when that platform is developed.

## 1.0.5 — 2026-11-11

- Registered GTK dialogs with a desktop application ID and configured the Apdirs themed icon so Nautilus-launched windows display the correct taskbar icon.

## 1.0.4 — 2026-11-11

- Updated the desktop launcher to use the Apdirs icon and open the client-work workspace in Nautilus. The CLI remains terminal-only without a desktop icon.

## 1.0.3 — 2026-11-11

- Added Apdirs icon installation and desktop launcher generation.

## 1.0.2 — 2026-11-11

- Updated the Linux installer to install the `apdirs` CLI alongside the Nautilus extension. The install directory is configurable with `APDIRS_BIN_DIR`, and any existing CLI is preserved as a backup.

## 1.0.1 — 2026-11-11

- Updated CLI input normalization to use Python Unicode-aware trimming and lowercasing, matching the core behavior for international project names and labels.

## 1.0.0 — 2026-11-11

- Added a shared `VERSION` file used by package metadata, the CLI banner, and Nautilus menu labels.

## Earlier changes — 2026-11-11

- Updated ongoing project discovery to include only project directories matching the dated naming convention used by project creation. The project picker selects and focuses the first project by default.
- Refined the project picker with rounded list styling, improved dialog sizing, and consistent Apdirs window titles.
- Migrated the active dialogs from Tkinter to GTK, retaining the older Tkinter and GTK 3 implementations under `src/backup/`. The active interface uses GTK 4.
- Added GTK 4 dialogs for creating a project, selecting a project, choosing a target directory, and showing success or error messages. Preserved the existing return values expected by the runner.
- Added `src/style.py` to centralize GTK layout, button sizing and alignment, semantic color roles, and rounded button styling. Primary action colors follow the selected GNOME accent color, including hover and pressed states.
- Updated GTK installation dependencies and documentation for GTK 4.
- Added `tests/ui_test.py` to preview all dialogs or an individual dialog without creating project files.
- Organized legacy GUI files in `src/backup/`, moved the UI preview script to `tests/`, and updated references in the README and requirements notes.

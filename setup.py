import shutil
import sys
from pathlib import Path

TEMPLATE_SOURCE = Path(__file__).resolve().parent / "templates"
TEMPLATE_TARGET = Path.home() / "Projects" / "client-work" / "templates"

if not TEMPLATE_SOURCE.is_dir():
    raise FileNotFoundError(f"Template source directory not found: {TEMPLATE_SOURCE}")

TEMPLATE_TARGET.mkdir(parents=True, exist_ok=True)
brief_template = TEMPLATE_SOURCE / "brief-template.docx"
if brief_template.is_file():
    shutil.copy2(brief_template, TEMPLATE_TARGET / brief_template.name)

antigravity_template = TEMPLATE_SOURCE / "ANTIGRAVITY.md"
workspace_antigravity = TEMPLATE_TARGET / antigravity_template.name
if antigravity_template.is_file():
    shutil.copy2(antigravity_template, workspace_antigravity)

if len(sys.argv) == 1:
    print(f"Workspace templates copied to {TEMPLATE_TARGET}")
else:
    from setuptools import find_packages, setup

    VERSION = Path(__file__).with_name("VERSION").read_text(encoding="utf-8").strip()

    setup(
        name="apdirs",
        version=VERSION,
        packages=find_packages(),
        install_requires=[],
        description="Archviz Project Directory Manager for Ubuntu GNOME",
        python_requires=">=3.8",
    )
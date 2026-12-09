import shutil
import sys
from pathlib import Path

from src.core import ApdirsCore

TEMPLATE_SOURCE = Path(__file__).resolve().parent / "templates"
PROJECTS_DIR = Path.home() / "Projects"
DEFAULT_WORKSPACE = PROJECTS_DIR / "client-work"
TEMPLATE_TARGET = Path(ApdirsCore().get_work_directory()) / "templates"

if not TEMPLATE_SOURCE.is_dir():
    raise FileNotFoundError(f"Template source directory not found: {TEMPLATE_SOURCE}")

DEFAULT_WORKSPACE.mkdir(parents=True, exist_ok=True)
shutil.copytree(TEMPLATE_SOURCE, TEMPLATE_TARGET, dirs_exist_ok=True)

if len(sys.argv) == 1:
    print(f"Shared templates copied to {TEMPLATE_TARGET}")
else:
    from setuptools import find_packages, setup

    VERSION = Path(__file__).with_name("VERSION").read_text(encoding="utf-8").strip()

    setup(
        name="apdirs",
        version=VERSION,
        packages=find_packages(),
        install_requires=[],
        description="Archviz and CAD Project Directory Manager for Ubuntu GNOME",
        author="enocoded",
        python_requires=">=3.8",
    )
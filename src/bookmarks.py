import json
import os


EXCLUDED_AGENCY_NAMES = frozenset(
    {"abc", "aa", "aaa", "bb", "test", "experiment"}
)


def is_excluded_agency_name(name):
    return name.strip().casefold() in EXCLUDED_AGENCY_NAMES


def normalize_agency_bookmarks(names):
    if not isinstance(names, list):
        raise ValueError("Agency bookmarks must be stored as a list.")

    normalized = []
    seen = set()
    for name in names:
        if not isinstance(name, str):
            raise ValueError("Agency bookmark names must be strings.")

        name = name.strip()
        key = name.casefold()
        if not name or key in EXCLUDED_AGENCY_NAMES or key in seen:
            continue

        seen.add(key)
        normalized.append(name)

    return normalized


class AgencyBookmarkStore:
    def __init__(self, path=None):
        self.path = path or self.default_path()

    @staticmethod
    def default_path():
        config_home = os.environ.get("XDG_CONFIG_HOME")
        if not config_home or not os.path.isabs(config_home):
            config_home = os.path.join(os.path.expanduser("~"), ".config")
        return os.path.join(config_home, "apdirs", "agency-bookmarks.json")

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as bookmark_file:
                data = json.load(bookmark_file)
        except FileNotFoundError:
            return []

        if not isinstance(data, dict) or "bookmarks" not in data:
            raise ValueError(f"Invalid agency bookmark data in {self.path}")

        return normalize_agency_bookmarks(data["bookmarks"])

    def save(self, names):
        bookmarks = normalize_agency_bookmarks(names)
        directory = os.path.dirname(os.path.abspath(self.path))
        os.makedirs(directory, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as bookmark_file:
            json.dump({"bookmarks": bookmarks}, bookmark_file, indent=2)
            bookmark_file.write("\n")

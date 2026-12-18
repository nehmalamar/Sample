"""File-system storage for Sample notes."""

from pathlib import Path

from werkzeug.utils import secure_filename


class NoteStore:
    """Manage the Markdown files that make up a Sample workspace."""

    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(exist_ok=True)

    def list_titles(self, query=""):
        """Return note titles filtered by title or content when requested."""
        needle = query.lower()
        titles = []

        for path in sorted(self.directory.glob("*.md"), key=lambda item: item.stem.lower()):
            title = path.stem
            content = path.read_text(encoding="utf-8")

            if not needle or needle in title.lower() or needle in content.lower():
                titles.append(title)

        return titles

    def create(self, title):
        """Create an empty note if needed and return its safe title."""
        safe_title = secure_filename(title.strip())

        if not safe_title:
            return None

        path = self._path(safe_title)
        path.touch(exist_ok=True)
        return safe_title

    def exists(self, title):
        return self._is_safe_title(title) and self._path(title).is_file()

    def read(self, title):
        return self._path(title).read_text(encoding="utf-8")

    def write(self, title, content):
        self._path(title).write_text(content, encoding="utf-8")

    def delete(self, title):
        self._path(title).unlink()

    def iter_notes(self):
        """Yield each note title and its content for link analysis."""
        for path in self.directory.glob("*.md"):
            yield path.stem, path.read_text(encoding="utf-8")

    def _path(self, title):
        return self.directory / f"{title}.md"

    @staticmethod
    def _is_safe_title(title):
        return bool(title) and secure_filename(title) == title

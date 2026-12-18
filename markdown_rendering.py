"""Markdown rendering and internal-link helpers for Sample notes."""

import re
from pathlib import Path

import bleach
import markdown
from markupsafe import escape
from werkzeug.utils import secure_filename


ALLOWED_TAGS = [
    "p", "h1", "h2", "h3", "h4", "strong", "em", "del", "ul", "ol", "li",
    "a", "blockquote", "code", "pre", "hr", "table", "thead", "tbody", "tr", "th", "td",
]


def render_note(content, note_url):
    """Render Markdown after turning local links into Sample note routes."""
    content = _replace_markdown_links(content, note_url)
    content = _replace_wikilinks(content, note_url)
    rendered = markdown.markdown(content, extensions=["extra"])

    return bleach.clean(
        rendered,
        tags=ALLOWED_TAGS,
        attributes={"a": ["href"]},
        protocols=["http", "https", "mailto"],
        strip=True,
    )


def find_backlinks(note_store, title):
    """Find notes that reference title with Wiki or normal Markdown links."""
    backlinks = []
    wikilink = re.compile(r"\[\[\s*" + re.escape(title) + r"\s*\]\]", re.IGNORECASE)
    markdown_link = re.compile(
        r"(?<!!)\[[^\]]+\]\(\s*"
        + re.escape(title)
        + r"\.md(?:[?#][^)\s]*)?\s*\)",
        re.IGNORECASE,
    )

    for source_title, source_content in note_store.iter_notes():
        if source_title != title and (wikilink.search(source_content) or markdown_link.search(source_content)):
            backlinks.append(source_title)

    return sorted(backlinks, key=str.lower)


def _replace_markdown_links(content, note_url):
    def replace(match):
        label, target = match.groups()
        title = _title_from_markdown_target(target)
        return f"[{label}]({note_url(title)})" if title else match.group(0)

    return re.sub(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)", replace, content)


def _replace_wikilinks(content, note_url):
    def replace(match):
        title = match.group(1).strip()
        safe_title = secure_filename(title)

        if not safe_title:
            return match.group(0)

        return f'<a href="{note_url(safe_title)}">{escape(title)}</a>'

    return re.sub(r"\[\[([^\]]+)\]\]", replace, content)


def _title_from_markdown_target(target):
    path = target.split("#", 1)[0].split("?", 1)[0]

    if (
        not path.lower().endswith(".md")
        or path.startswith(("/", "\\"))
        or re.match(r"^[a-z][a-z0-9+.-]*:", path, re.IGNORECASE)
    ):
        return None

    return secure_filename(Path(path).stem) or None

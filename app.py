"""Sample: a lightweight local Markdown note workspace."""

from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, url_for

from markdown_rendering import find_backlinks, render_note
from note_store import NoteStore


app = Flask(__name__)
note_store = NoteStore(Path("notes"))


@app.route("/")
def home():
    query = request.args.get("q", "").strip()
    return render_template("index.html", notes=note_store.list_titles(query), query=query)


@app.route("/create", methods=["POST"])
def create_note():
    title = note_store.create(request.form.get("title", ""))
    return redirect(url_for("open_note", title=title)) if title else redirect(url_for("home"))


@app.route("/delete/<title>", methods=["POST"])
def delete_note(title):
    if not note_store.exists(title):
        abort(404)

    note_store.delete(title)
    return redirect(url_for("home"))


@app.route("/note/<title>", methods=["GET", "POST"])
def open_note(title):
    if not note_store.exists(title):
        abort(404)

    if request.method == "POST":
        note_store.write(title, request.form.get("content", ""))
        return redirect(url_for("open_note", title=title))

    content = note_store.read(title)
    return render_template(
        "note.html",
        title=title,
        content=content,
        rendered_content=render_note(content, lambda target: url_for("open_note", title=target)),
        backlinks=find_backlinks(note_store, title),
        notes=note_store.list_titles(),
    )


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html", notes=note_store.list_titles()), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
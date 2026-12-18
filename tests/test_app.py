"""Regression tests for Sample's core note workflows."""

import tempfile
import unittest
from pathlib import Path

import app as sample_app
from note_store import NoteStore


class SampleAppTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.original_store = sample_app.note_store
        sample_app.note_store = NoteStore(Path(self.temporary_directory.name))
        self.client = sample_app.app.test_client()

        sample_app.note_store.write("Python", "# Python")
        sample_app.note_store.write("Django", "")

    def tearDown(self):
        sample_app.note_store = self.original_store
        self.temporary_directory.cleanup()

    def test_internal_link_formats_render_and_create_backlinks(self):
        self.client.post(
            "/note/Django",
            data={"content": "[Python](Python.md) and [[Python]]"},
        )

        django_page = self.client.get("/note/Django").get_data(as_text=True)
        python_page = self.client.get("/note/Python").get_data(as_text=True)

        self.assertGreaterEqual(django_page.count('href="/note/Python"'), 2)
        self.assertIn("Django", python_page)

    def test_create_search_delete_and_missing_note(self):
        created = self.client.post("/create", data={"title": "New Note"})
        self.assertEqual(created.status_code, 302)

        search_page = self.client.get("/?q=Python").get_data(as_text=True)
        self.assertIn("Python", search_page)

        deleted = self.client.post("/delete/New_Note")
        self.assertEqual(deleted.status_code, 302)
        self.assertEqual(self.client.get("/note/New_Note").status_code, 404)


if __name__ == "__main__":
    unittest.main()

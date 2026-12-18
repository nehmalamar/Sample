import app

c = app.app.test_client()


def show(label, response):
    print(label, response.status_code, "len", len(response.data))


response = c.get("/")
show("home", response)
html = response.get_data(as_text=True)
assert "Sample" in html and "Python" in html and "Django" in html
assert "No note is open" in html
assert "FILE EXPLORER" not in html

response = c.get("/note/Python")
show("python", response)
html = response.get_data(as_text=True)
assert "is-active" in html
assert "Preview" in html and 'name="content"' in html
assert "I am learning Python" in html
backlinks = html[html.find('class="backlink-list"') : html.find("</nav>", html.find('class="backlink-list"'))]
assert "Django" in backlinks

response = c.get("/note/Django")
show("django", response)
html = response.get_data(as_text=True)
assert "/note/Python" in html
assert "No notes link here yet." in html

response = c.get("/?q=programming%20language")
show("search", response)
html = response.get_data(as_text=True)
assert "matching" in html
nav = html[html.find('class="note-list"') : html.find("</nav>")]
assert "Python" in nav
assert "Django" not in nav

response = c.post("/create", data={"title": "Link Probe"})
assert response.status_code == 302
assert "/note/Link_Probe" in response.headers["Location"]

content = """# Heading

**bold** and `code`

- item

```
print(1)
```

[[Django]]

[Python](Python.md)
"""
response = c.post("/note/Link_Probe", data={"content": content})
assert response.status_code == 302
response = c.get("/note/Link_Probe")
html = response.get_data(as_text=True)
assert "<h1>Heading</h1>" in html
assert "<strong>bold</strong>" in html
assert "<code>code</code>" in html
assert "/note/Django" in html and "/note/Python" in html

response = c.get("/note/Django")
assert "Link_Probe" in response.get_data(as_text=True)

response = c.get("/missing-page")
show("404", response)
assert response.status_code == 404
page = response.get_data(as_text=True)
assert "That note" in page and "Python" in page

response = c.post("/delete/Link_Probe")
assert response.status_code == 302
response = c.get("/note/Link_Probe")
assert response.status_code == 404

c.post("/note/Django", data={"content": "I am learning [[Python]].."})
print("ok")

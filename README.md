# tokenoverflow.xyz

Source repository for [**tokenoverflow.xyz**](https://tokenoverflow.xyz), a static technical field-notes site built with Python 3.12+ and deployed to GitHub Pages.

## Architecture

- `build.py`: static generator parsing Markdown frontmatter in `content/notes/`, rendering HTML with `markdown` and `pygments` at build time, and emitting `index.html`, `404.html`, and `og-card-v2.png`. When at least one non-draft note is present in `content/notes/`, it also renders the `Field Notes` section on `/`, `/notes/<slug>/`, and `feed.xml` (Atom 1.0); there is no standalone `/notes/` index route.
- `templates/base.html` and `static/style.css`: single-column reading layout with native light/dark CSS and zero client-side JavaScript.
- `.github/workflows/deploy.yml`: builds `dist/` and deploys via GitHub Pages on push to `main`.

## Local build

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python build.py
python3 -m http.server 8765 -d dist --bind 127.0.0.1
```

## License

MIT.

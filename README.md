# tokenoverflow.xyz

Source repository for [**tokenoverflow.xyz**](https://tokenoverflow.xyz), a static showcase site built with Python 3.12+ (`stdlib` only) and deployed to GitHub Pages.

## Architecture

- `build.py`: emits `dist/index.html`, `dist/multichain-claim-evidence/index.html`, `dist/404.html`, `dist/style.css`, and `dist/CNAME`.
- `templates/base.html` and `static/style.css`: single-column layout with native light/dark CSS and zero client-side JavaScript.
- `.github/workflows/deploy.yml`: builds `dist/` and deploys via GitHub Pages on push to `main`.

## Local build

```bash
python3 build.py
python3 -m http.server 8765 -d dist --bind 127.0.0.1
```

## License

MIT. See [**LICENSE**](LICENSE).

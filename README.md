# nurabrimo.github.io

Personal academic website of Nura Brimo (Duke University). Plain static HTML/CSS, no framework.

## Edit
- Page content lives in `src/*.html` (one fragment per page).
- Shared header, footer, navigation and social links live in `build.py`.
- Styles: `assets/style.css`. Images: `assets/img/`, `assets/news/`.
- `python3 scholar_sync.py` lists Google Scholar entries not yet on the publications page.

After editing, rebuild the root pages and push:

```bash
python3 build.py
git add -A && git commit -m "Update site" && git push
```

GitHub Pages serves the repository root (`.nojekyll` disables Jekyll).

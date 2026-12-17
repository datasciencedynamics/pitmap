# pitmap documentation source

Sphinx source for https://datasciencedynamics.github.io/pitmap/. Lives on the
`docs` branch; the package itself is on `main`. Pushing here rebuilds the site
into `gh-pages`.

Local preview:

```bash
pip install -r requirements.txt    # pitmap from PyPI + Sphinx packages
sphinx-build -b html docs docs/_build/html
```

To document unreleased changes on `main`, install your local checkout instead:

```bash
pip install -e ../pitmap -r docs/requirements.txt
```

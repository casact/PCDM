"""Sphinx configuration for PCDM."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

project = "PCDM"
copyright = "2022, Gene Dan"
author = "Gene Dan"

extensions = ["myst_parser", "docs._extensions.diagram"]
exclude_patterns = ["_build", "frontend", "Thumbs.db", ".DS_Store"]
html_theme = "pydata_sphinx_theme"
html_title = "PCDM"
html_context = {"default_mode": "light"}
templates_path = ["_templates"]
html_static_path = ["_static"]
html_css_files = ["dictionary.css", "home.css"]
html_show_sourcelink = False
html_sidebars = {"index": [], "model/**": []}

htmlhelp_basename = "PCDMdoc"
latex_documents = [("index", "PCDM.tex", "PCDM Documentation", author, "manual")]
man_pages = [("index", "pcdm", "PCDM Documentation", [author], 1)]
texinfo_documents = [
    ("index", "PCDM", "PCDM Documentation", author, "PCDM", "Property Casualty Data Model", "Miscellaneous"),
]
epub_title = project
epub_exclude_files = ["search.html"]

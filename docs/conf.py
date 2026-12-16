"""Sphinx configuration for PCDM."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

project = "PCDM"
copyright = "2022, Gene Dan"
author = "Gene Dan"

extensions = [
    "myst_parser",
    "sphinx.ext.githubpages",
    "docs._extensions.diagram",
    "docs._extensions.notices",
]
exclude_patterns = ["_build", "frontend", "Thumbs.db", ".DS_Store"]
html_theme = "pydata_sphinx_theme"
html_title = "PCDM"
html_baseurl = "https://casact.github.io/pcdm/"
html_context = {"default_mode": "light"}
templates_path = ["_templates"]
html_static_path = ["_static"]
html_css_files = ["cas.css", "dictionary.css", "home.css"]
html_js_files = [("color-mode.js", {"defer": "defer"})]
html_logo = "_static/images/cas-logo-horiz-reverse.png"
html_favicon = "_static/images/favicon.png"
html_show_sourcelink = False
html_theme_options = {
    "logo": {"alt_text": "Casualty Actuarial Society", "link": "https://casact.github.io/"},
    "navbar_start": ["navbar-logo"],
    "navbar_center": ["navbar-nav"],
    "navbar_end": ["navbar-icon-links"],
    "navbar_align": "left",
    "navbar_persistent": ["search-button", "color-mode"],
    "header_links_before_dropdown": 6,
    "icon_links": [
        {"name": "GitHub", "url": "https://github.com/casact/PCDM", "icon": "fa-brands fa-github"},
        {
            "name": "LinkedIn",
            "url": "https://www.linkedin.com/company/casualty-actuarial-society",
            "icon": "fa-brands fa-linkedin",
        },
        {
            "name": "Facebook",
            "url": "https://www.facebook.com/CasualtyActuarialSociety",
            "icon": "fa-brands fa-facebook",
        },
        {
            "name": "Instagram",
            "url": "https://www.instagram.com/cas.act",
            "icon": "fa-brands fa-instagram",
        },
        {
            "name": "YouTube",
            "url": "https://www.youtube.com/user/CASwebmaster",
            "icon": "fa-brands fa-youtube",
        },
    ],
    "show_toc_level": 2,
    "show_prev_next": False,
    "secondary_sidebar_items": ["page-toc"],
    "footer_start": [],
    "footer_end": ["licenses-link"],
}
html_sidebars = {"index": [], "model/**": []}

htmlhelp_basename = "PCDMdoc"
latex_documents = [("index", "PCDM.tex", "PCDM Documentation", author, "manual")]
man_pages = [("index", "pcdm", "PCDM Documentation", [author], 1)]
texinfo_documents = [
    (
        "index",
        "PCDM",
        "PCDM Documentation",
        author,
        "PCDM",
        "Property Casualty Data Model",
        "Miscellaneous",
    ),
]
epub_title = project
epub_exclude_files = ["search.html"]

# PCDM
[![PyPI version](https://badge.fury.io/py/pcdm.svg)](https://badge.fury.io/py/pcdm)

Property Casualty Data Model

[Documentation](https://casact.github.io/pcdm/) · [Data model](https://casact.github.io/pcdm/model/) · [Data dictionary](https://casact.github.io/pcdm/dictionary/)

PCDM is a [SQLAlchemy](https://www.sqlalchemy.org/) implementation of [Object Management Group's Property Casualty Data Model](https://www.omg.org/spec/PC/About-PC/). The Property Casualty Data Model is a relational database schema that closely resembles the backend of an insurance company. This package allows you to deploy a SQLite database within seconds for testing, and can be tweaked to support Postgres and other relational database systems.

PCDM contains 256 tables from 13 subject area models (SAMs):

1. Party - all persons, organizations, and groups involved in the insurance agreement
2. Account and Agreement - customer, insurer, and vendor agreements
3. Policy - policy information
4. Claim - claim information
5. Assessment - information pertaining to assesment (credit scoring, appraisals)
6. Agreement Role - roles involved in agreements (providers, producers, suppliers)
7. Claim Role - roles involved in claims (claimaints, adjusters)
8. Staffing Role - roles involved in staffing (employees and contractors)
9. Party Subtype - groupings and subgroupings of parties
10. Insurable Object - things that can be insured (vehicles, structures)
11. Money - transaction information
12. Event - event information
13. Product - product information (line of business, limits, coverage)

![](docs/pcdmcdm.png)

## Distribution

According to the [Object Management Group](https://www.omg.org/gettingstarted/overview.htm#Free):

>Anyone can download specifications from the OMG website for free, write software implementations that conform to the specifications, and use them, give them away, or sell them. Neither OMG membership nor license is required for this.


## Installation and Deployment

This repository requires sqlalchemy, so install it if you don't have it:

```
pip3 install sqlalchemy
```

or
```
pip3 install -r requirements.txt
```

The file deploy_sqlite contains a script that can be used to deploy a SQLite database:

```
git clone https://github.com/casact/PCDM.git
cd PCDM
python3 deploy_sqlite.py
```

## PyPI

This package is also available on PyPI:

```
pip3 install pcdm
```

## Building the documentation

Use Python 3.12 and Node.js 22.12 or newer. From the repository root, run

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r docs/requirements.txt
npm ci --prefix docs/frontend
npm run build --prefix docs/frontend
make -C docs dirhtml SPHINXOPTS="-W"
mkdir -p docs/_build/preview
ln -sfn ../dirhtml docs/_build/preview/pcdm
python -m http.server 8000 --bind 127.0.0.1 --directory docs/_build/preview
```

Open the [homepage](http://127.0.0.1:8000/pcdm/) or the
[conceptual data model](http://127.0.0.1:8000/pcdm/model/) to explore
business relationships. Edit [concepts.yaml](docs/concepts.yaml) to update
its concepts, relationships and layout. The interactive map and text view
use the same data.

Open [the Claim diagram](http://127.0.0.1:8000/pcdm/model/claim/#claim_coverage)
and select `policy_coverage_detail` to cross into Policy. The diagram shows
the selected table and its direct relationships. The
[data dictionary](http://127.0.0.1:8000/pcdm/dictionary/) works without JavaScript.
For a text-only build, skip both npm commands.

Sphinx reads SQLAlchemy metadata without running `deploy_sqlite.py`. Edit
[domains.yaml](docs/domains.yaml) to assign each table to one subject area.
Use [definitions.yaml](docs/definitions.yaml) for descriptions keyed by
`table` or `table.column`. Each of the 13 subject areas has an interactive
diagram and a dictionary index. The `start` table in each domain sets the
initial selection. All 256 tables have individual dictionary pages.

Run `python -m docs._extensions.schema_exporter` to validate the mappings and
refresh `docs/_static/explorer/schema.json` and
`docs/_build/missing-definitions.txt` independently. Sphinx also runs this
step and regenerates `docs/dictionary/` on each build.

## Checking and publishing the documentation

After a full build, run the same checks as the [documentation workflow](.github/workflows/docs.yml).
The browser test starts its own local server under `/pcdm/`.

```sh
python -m unittest discover -s tests
npm test --prefix docs/frontend
python -m pip install -r tests/requirements-pages.txt
python -m playwright install --with-deps chromium --only-shell
python tests/check_pages.py
```

For the first deployment, select **GitHub Actions** as the source in
[Settings → Pages](https://github.com/casact/PCDM/settings/pages).
Pull requests build and test the site. A push to `master` or a manual run
of **Documentation** on `master` publishes `docs/_build/dirhtml/` as the
root of the project site. GitHub Pages supplies the project path.

The workflow checks the lowercase [homepage](https://casact.github.io/pcdm/)
and nested pages after publishing. For the first release, follow **Data model**
→ **Claim** and select `policy_coverage_detail`. Open its dictionary entry
and follow **View in Policy diagram** to confirm the link restores that table.

# Contributing

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run
the commands below from the root of your [PCDM checkout](https://github.com/casact/pcdm).

## Building the documentation

The interactive diagrams require Node.js 22.12 or newer. For a text-only
build, skip both npm commands.

```sh
uv sync --locked --group docs
npm ci --prefix docs/frontend
npm run build --prefix docs/frontend
uv run --group docs make -C docs dirhtml SPHINXOPTS="-W"
mkdir -p docs/_build/preview
ln -sfn ../dirhtml docs/_build/preview/pcdm
uv run python -m http.server 8000 --bind 127.0.0.1 --directory docs/_build/preview
```

Open the [homepage](http://127.0.0.1:8000/pcdm/) or the
[conceptual data model](http://127.0.0.1:8000/pcdm/model/) to explore
business relationships. Edit [concepts.yaml](https://github.com/casact/pcdm/blob/master/docs/concepts.yaml) to update
its concepts, relationships and layout. The interactive map and text view
use the same data.

Open [the Claim diagram](http://127.0.0.1:8000/pcdm/model/claim/#claim_coverage)
and select `policy_coverage_detail` to cross into Policy. The diagram shows
the selected table and its direct relationships. The
[data dictionary](http://127.0.0.1:8000/pcdm/dictionary/) works without JavaScript.

### Update the data dictionary

Sphinx reads SQLAlchemy metadata without creating a database. Edit
[domains.yaml](https://github.com/casact/pcdm/blob/master/docs/domains.yaml) to assign each table to one subject area.
Use [definitions.yaml](https://github.com/casact/pcdm/blob/master/docs/definitions.yaml) for descriptions keyed by
`table` or `table.column`. Each of the 13 subject areas has an interactive
diagram and a dictionary index. The `start` table in each domain sets the
initial selection. All 256 tables have individual dictionary pages.

Run `uv run --group docs python -m docs._extensions.schema_exporter` to validate the mappings and
refresh `docs/_static/explorer/schema.json` and
`docs/_build/missing-definitions.txt` independently. Sphinx also runs this
step and regenerates `docs/dictionary/` on each build.

## Testing and coverage

### Install the pre-push hook

Run `uv run --locked pre-commit install` once per clone to install the
[`pre-push` hook](https://github.com/casact/pcdm/blob/master/.pre-commit-config.yaml). Each push checks Ruff linting and
formatting, ty, and pytest with 100% statement and branch coverage. Commits
do not run these checks. Pushes that touch `docs/frontend/` also run the
explorer tests. Install their dependencies with `npm ci --prefix docs/frontend`.

To run all checks manually, including the explorer tests, use
`uv run --locked pre-commit run --hook-stage pre-push --all-files`.

### Run the Python suite

Run the Python suite with `uv run --locked --group test --all-extras pytest`.
To run one module, append its path, such as `tests/test_docs.py`.

### Check linting, types and coverage

The [Codecov workflow](https://github.com/casact/pcdm/blob/master/.github/workflows/codecov.yml) requires 100% statement
and branch coverage for the Python package and the Sphinx
extensions. Install all extras so the tests can exercise each optional driver.
The suite runs without cloud accounts and combines coverage from the CLI
subprocesses with the main test run. GitHub Actions uploads the combined LCOV
report to [Codecov](https://codecov.io/gh/casact/pcdm) on pull requests, pushes
to `master` and manual runs. The workflow uses the `CODECOV_TOKEN` repository
secret when available and falls back to GitHub OIDC for trusted runs.
The Codecov action handles public fork pull requests without a secret.

```sh
uv sync --locked --all-extras --all-groups
uv run --no-sync ruff check
uv run --no-sync ruff format --check
uv run --no-sync ty check --error-on-warning
uv run --no-sync coverage erase
uv run --no-sync coverage run -m pytest
uv run --no-sync coverage combine
uv run --no-sync coverage report
```

Use `uv run --no-sync ruff check --fix` to apply safe lint fixes and
`uv run --no-sync ruff format` to format the Python code.

Run `uv run --no-sync coverage html` for a line-by-line report in
`htmlcov/index.html`.

### Test the interactive diagrams

After a full documentation build, run the
[frontend and browser checks](https://github.com/casact/pcdm/blob/master/.github/workflows/docs.yml). They exercise
diagram interactions, run the explorer’s SQL examples against an in-memory
SQLite database and serve the site locally under `/pcdm/`.

```sh
uv sync --locked --group test
npm test --prefix docs/frontend
uv run --no-sync playwright install --with-deps chromium --only-shell
uv run --no-sync python tests/check_pages.py
```

### Test database deployments

The Python suite checks SQL previews offline, including Snowflake, and tests
embedded databases. The [deployment workflow](https://github.com/casact/pcdm/blob/master/.github/workflows/databases.yml)
also checks H2, HyperSQL and disposable database services. To reproduce a server check, set
`PCDM_TEST_DATABASE_URL` to an **empty, disposable** PostgreSQL, MySQL, MariaDB,
Percona, Dolt, TiDB, Citus, YugabyteDB, Firebird, ClickHouse, SQL Server,
CockroachDB, MonetDB, H2, HyperSQL, Oracle, Db2, Redshift, Fabric or Spanner
database, or a BigQuery dataset. For local Spanner testing, set
`SPANNER_EMULATOR_HOST` before creating the test database and running the check.
Set `CLASSPATH` for the JDBC engines. For Databricks, use a disposable Unity Catalog schema and set
`DATABRICKS_TOKEN` as described in the [deployment guide](databases.md).
Run `uv run --all-extras python tests/check_database.py`. This creates the schema,
writes two rows, deploys again and checks the join. The tables and test data
remain in that database.

To also exercise PostgreSQL, set
`PCDM_TEST_POSTGRESQL_URL` to a test database URL with permission to create
schemas. Run `uv run --locked --group test --extra postgresql pytest tests/test_deploy.py::test_postgresql_schema`.
The test rolls back its temporary schema when it closes the connection.

### Update dependencies

Manage Python dependencies in [pyproject.toml](https://github.com/casact/pcdm/blob/master/pyproject.toml). Run
`uv lock` after editing them and commit [uv.lock](https://github.com/casact/pcdm/blob/master/uv.lock) with the change.

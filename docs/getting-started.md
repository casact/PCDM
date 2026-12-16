# Getting started

## Create an empty database

To explore the schema without installing anything, open the
[data model](model/index.rst) or [data dictionary](dictionary/index.rst).

To try the query below, install [uv](https://docs.astral.sh/uv/getting-started/installation/)
and clone the repository. uv manages Python and the virtual environment.
Leave `PCDM_DATABASE_URL` unset to create `pcdm.db` in the current directory.

```sh
git clone https://github.com/casact/pcdm.git
cd pcdm
uv sync --locked
uv run pcdm-deploy --apply --target sqlite
```

## Trace a claim to its policy

Open `pcdm.db` in a SQLite client. This query returns a row for each coverage
link and keeps claims that have no coverage link yet. An empty database
returns zero rows. You can follow the same joins in the
[Claim diagram](model/claim.md) by selecting `policy_coverage_detail`
and then `policy`.

```sql
SELECT c.claim_id, c.company_claim_number, p.policy_number,
       d.coverage_description, d.effective_date, d.expiration_date
FROM claim AS c
LEFT JOIN claim_coverage AS cc ON cc.claim_id = c.claim_id
LEFT JOIN policy_coverage_detail AS d
    ON d.policy_coverage_detail_id = cc.policy_coverage_detail_id
LEFT JOIN policy AS p ON p.policy_id = d.policy_id;
```

Both foreign keys in [claim_coverage](dictionary/claim_coverage.rst) allow
nulls. A missing policy number alone cannot tell you which link is missing.
Add `cc.claim_coverage_id`, `cc.policy_coverage_detail_id` and `d.policy_id` to
the select list to inspect the path.

The dates in this query describe the individual coverage. To compare them
with the policy term, also select `p.effective_date` and `p.expiration_date`.

## Deploy to other databases

Run `uv run pcdm-deploy --list` to see every target. You can preview the
SQL offline or create the schema directly. For example, DuckDB stores the
database in a single file.

```sh
uv run pcdm-deploy --ddl duckdb > pcdm-duckdb.sql
PCDM_DATABASE_URL='duckdb:///pcdm.duckdb' uv run --extra duckdb pcdm-deploy --apply
```

See [Database deployment](databases.md) for the compatibility matrix,
connection settings and differences in how each database handles keys.

```{toctree}
:hidden:

databases
```

# Database deployment

Choose a target, preview its SQL and create the 256 tables in a new file or
an empty server database. All targets retain the model's 756 columns.
Use the [data dictionary](dictionary/index.rst) to look up the original
types and relationships.

## Compatibility matrix

**Verified** means a real engine accepted the full schema, a repeated
deployment preserved sample data and a query returned the expected result.
**Experimental** means the SQL passed offline checks and live deployment
still needs verification. **Analytical** layouts use the model's keys for
sorting and joins. The loader must enforce uniqueness and validate references.

Use the target name with `--ddl`. The extra installs the driver for `--apply`.
The URL examples omit passwords. Replace the sample host, user and database
with your connection settings.

| Database | Target | Extra | Deployment check | Example URL |
| --- | --- | --- | --- | --- |
| SQLite | `sqlite` | Built in | Verified | `sqlite:///pcdm.db` |
| PostgreSQL | `postgresql` | `postgresql` | Verified on 18 | `postgresql://user@host/pcdm` |
| MySQL Community | `mysql` | `mysql` | Verified on 8.4 | `mysql://user@host/pcdm` |
| MariaDB | `mariadb` | `mysql` | Verified on 11.8 | `mariadb://user@host/pcdm` |
| DuckDB | `duckdb` | `duckdb` | Verified on 1.5 | `duckdb:///pcdm.duckdb` |
| Percona Server for MySQL | `percona` | `mysql` | Verified on 8.4 | `percona://user@host/pcdm` |
| Firebird | `firebird` | `firebird` | Verified on 4.0 | `firebird://user@host:3050/pcdm` |
| libSQL | `libsql` | `libsql` | Verified locally | `libsql:///pcdm.libsql` |
| Dolt | `dolt` | `mysql` | Verified on 2.8 | `dolt://user@host/pcdm` |
| YugabyteDB YSQL | `yugabytedb` | `postgresql` | Verified on 2026.1, colocated | `yugabytedb://user@host:5433/pcdm` |
| TiDB | `tidb` | `mysql` | Verified on 8.5, UniStore | `tidb://user@host:4000/pcdm` |
| Citus | `citus` | `postgresql` | Verified on 15, single node | `citus://user@host/pcdm` |
| ClickHouse | `clickhouse` | `clickhouse` | Analytical, verified on 25.8 | `clickhouse://user@host:8123/pcdm` |
| Apache Doris | `doris` | `mysql` | Analytical, experimental | `doris://user@host:9030/pcdm` |
| StarRocks | `starrocks` | `mysql` | Analytical, experimental | `starrocks://user@host:9030/pcdm` |
| SQL Server | `mssql` | `mssql` | Experimental | `mssql://user@host:1433/pcdm` |
| Databricks | `databricks` | `databricks` | Experimental | `databricks://host?http_path=/sql/1.0/warehouses/id&catalog=main&schema=pcdm` |
| Snowflake | `snowflake` | `snowflake` | Experimental | `snowflake://user@account/PCDM/PUBLIC` |
| CockroachDB | `cockroachdb` | `cockroachdb` | Verified on 26.3, single node | `cockroachdb://user@host:26257/pcdm?sslmode=verify-full` |
| Oracle Database | `oracle` | `oracle` | Experimental, 23ai+ | `oracle://user@host:1521?service_name=FREEPDB1` |
| IBM Db2 LUW | `db2` | `odbc` | Experimental | `db2://PCDM_DB2` |
| Google BigQuery | `bigquery` | `bigquery` | Experimental | `bigquery://my-project/pcdm` |
| Amazon Redshift | `redshift` | `odbc` | Experimental | `redshift://PCDM_REDSHIFT` |
| Microsoft Fabric Warehouse | `fabric` | `odbc` | Experimental | `fabric://PCDM_FABRIC` |
| MonetDB | `monetdb` | `monetdb` | Verified on 11.55.11 | `monetdb://user@host:50000/db?schema=pcdm&tls=true` |
| Google Spanner | `spanner` | `spanner` | Emulator only, GoogleSQL | `spanner://my-project/my-instance/pcdm` |
| H2 | `h2` | `jdbc` | Verified on 2.4.240 | `h2:///pcdm-h2` |
| HyperSQL | `hsqldb` | `jdbc` | Verified on 2.7.4 | `hsqldb:///pcdm-hsql` |

## Database capabilities

**Keys** counts foreign keys in the exported schema. Enforced keys assume
normal integrity checking is enabled. Validate informational keys before
loading data because a query optimizer may assume they are correct.
**IDs** indicates whether PCDM generates eligible integer primary keys.
Supply all other keys, including string codes and shared parent IDs.

**DDL** describes how `--apply` runs table creation. *Transaction* groups
the statements for commit together. *Partial* means some changes can remain
after an error. The engine license column identifies the edition or license
family. Hosted services and separately installed drivers have their own terms.

| Database | Engine license or service | Keys | IDs | DDL |
| --- | --- | --- | --- | --- |
| SQLite | Public domain | 303 declared, checks off by default | Auto | Partial |
| PostgreSQL | PostgreSQL | 297 enforced | Auto | Transaction |
| MySQL Community | GPLv2 | 297 enforced | Auto | Partial |
| MariaDB | GPLv2 | 297 enforced | Auto | Partial |
| DuckDB | MIT | 297 enforced | Auto | Transaction |
| Percona Server for MySQL | GPLv2 | 297 enforced | Auto | Partial |
| Firebird | IPL / IDPL | 297 enforced | Auto | Transaction |
| libSQL | MIT | 297, enable per connection | Auto | Transaction |
| Dolt | Apache 2.0 | 297 enforced | Auto | Partial |
| YugabyteDB YSQL | Apache 2.0 core | 297 enforced | Auto | Partial |
| TiDB | Apache 2.0 | 297, version dependent | Auto | Partial |
| Citus | AGPLv3 extension | 297 enforced | Auto | Transaction |
| ClickHouse | Apache 2.0 | None | Supply | Partial |
| Apache Doris | Apache 2.0 | None | Supply | Partial |
| StarRocks | Apache 2.0 | None | Supply | Partial |
| SQL Server | Microsoft | 297 enforced | Auto | Transaction |
| Databricks | Hosted | 296 informational | Supply | Partial |
| Snowflake | Hosted | 297 informational | Auto | Partial |
| CockroachDB | [CockroachDB Software License](https://www.cockroachlabs.com/docs/stable/licensing-faqs) | 297 enforced | Auto | Partial |
| Oracle Database | Oracle, Free edition available | 297 enforced | Auto | Partial |
| IBM Db2 LUW | IBM, Community edition available | 297 enforced | Auto | Transaction |
| Google BigQuery | Hosted | 296 informational | Supply | Partial |
| Amazon Redshift | Hosted | 297 informational | Supply | Transaction |
| Microsoft Fabric Warehouse | Hosted | 297 informational | Supply | Partial |
| MonetDB | MPL 2.0 | 297 enforced | Auto | Transaction |
| Google Spanner | Hosted | 297 enforced | Supply | Partial |
| H2 | [MPL 2.0 or EPL 1.0](https://h2database.com/html/license.html) | 297 enforced | Auto | Partial |
| HyperSQL | [BSD-style licenses](https://www.hsqldb.org/web/hsqlLicense.html) | 297 enforced | Auto | Partial |

## Managed service candidates

These services may work with an existing target. PCDM has not verified
these hosted configurations. Check the provider's TLS, authentication and
schema permissions before using a disposable database to test.

| Service | Target to try |
| --- | --- |
| Amazon Aurora PostgreSQL or MySQL | `postgresql` or `mysql`, matching the engine |
| Amazon RDS | Match the installed engine, version and driver |
| Azure SQL Database | `mssql` |
| Azure Database for PostgreSQL | `postgresql` |
| Google Cloud SQL | `postgresql`, `mysql` or `mssql` |
| Google AlloyDB, Supabase or Neon | `postgresql` |

## Preview and apply

After [installing the project](getting-started.md), run these commands
from the repository root. SQL previews work without a database or credentials.
Only the Snowflake preview requires an extra.

```sh
uv run pcdm-deploy --list
uv run pcdm-deploy --ddl mysql > pcdm-mysql.sql
uv run pcdm-deploy --ddl clickhouse > pcdm-clickhouse.sql
```

To create a local SQLite database, run `uv run pcdm-deploy --apply --target sqlite`
with `PCDM_DATABASE_URL` unset. For other targets or a custom SQLite path,
set `PCDM_DATABASE_URL` in your environment. Keep
passwords in a secret manager and URL-encode special characters in credentials.
Server deployments require an existing database and permission to create
tables, keys and any necessary sequences. For example, with a MariaDB URL set,
run the following command.

```sh
uv run --extra mysql pcdm-deploy --apply
```

PCDM reads the target from the URL scheme. If your connection string uses
`mysql+pymysql://` or `postgresql+psycopg://`, choose a compatible target
explicitly. For example, when connecting to TiDB with a MySQL URL, run
`uv run --extra mysql pcdm-deploy --target tidb --apply`.

Use an empty schema for the first run. Repeating `--apply` creates missing
tables and preserves existing rows. It does not compare columns or migrate
older schemas. Some servers commit changes one table at a time. If deployment
stops partway through, check the error and the tables already created before
retrying.

## Database settings

### Embedded databases

SQLite works with the base installation. With `--target sqlite`, the default
file is `pcdm.db` in the current directory. A SQLite URL overrides that path.
DuckDB and libSQL each use a local
file. Use four slashes for an absolute Unix path, such as
`duckdb:////tmp/pcdm.duckdb`. DuckDB uses sequences to generate integer IDs.
The libSQL adapter supports local files only.

```sh
uv run pcdm-deploy --apply --target sqlite
PCDM_DATABASE_URL='sqlite:///claims.db' uv run pcdm-deploy --apply
PCDM_DATABASE_URL='duckdb:///pcdm.duckdb' uv run --extra duckdb pcdm-deploy --apply
PCDM_DATABASE_URL='libsql:///pcdm.libsql' uv run --extra libsql pcdm-deploy --apply
```

### MySQL and compatible servers

MySQL, MariaDB and Percona use InnoDB. Dolt and TiDB use their own default
storage engines. Connect to Dolt's SQL server with the desired database
selected. Check [TiDB foreign key support](https://docs.pingcap.com/tidb/stable/foreign-key/)
for your server version before relying on enforcement.

The model leaves string lengths unspecified. These deployments use
`VARCHAR(128)` for string keys and references and `TEXT` for other strings.
Check code lengths and collation before importing data.

### Firebird

Use Firebird 4 or later and an existing UTF-8 database. Supply a server alias
or a server-side path such as `firebird://user@host//data/pcdm.fdb`.
Firebird uses identity columns, `VARCHAR(128)` codes and text blobs.
The exported script is for one run in an empty database. For repeated runs,
`--apply` checks the catalog and skips existing tables.

### PostgreSQL

The SQL preview uses the PostgreSQL dialect bundled with SQLAlchemy.
The `postgresql` extra installs Psycopg for deployment. This example
uses local PostgreSQL authentication and a database named `pcdm`.

```sh
uv run pcdm-deploy --ddl postgresql > pcdm-postgresql.sql
PCDM_DATABASE_URL='postgresql+psycopg:///pcdm' uv run --extra postgresql pcdm-deploy --apply
```

### CockroachDB

Use a CockroachDB SQL endpoint with the TLS parameters supplied by your
cluster. The SQL preview uses PostgreSQL syntax. Direct deployment uses
[the CockroachDB dialect](https://pypi.org/project/sqlalchemy-cockroachdb/)
with Psycopg and commits one schema change at a time. For a provider URL
starting with `postgresql://`, select the target explicitly.

```sh
uv run --extra cockroachdb pcdm-deploy --target cockroachdb --apply
```

The local check used a temporary single-node development cluster. Review
the [cluster licensing rules](https://www.cockroachlabs.com/docs/stable/licensing-faqs)
before production use.

### Oracle Database and IBM Db2 (experimental)

For Oracle 23ai or later, use an existing empty user schema and a service
name in the URL. The [Thin driver](https://python-oracledb.readthedocs.io/en/latest/user_guide/installation.html)
requires no Oracle Client installation. The script uses
[CREATE TABLE IF NOT EXISTS](https://docs.oracle.com/en/database/oracle/oracle-database/26/sqlrf/CREATE-TABLE.html),
identity columns, `VARCHAR2(128 CHAR)` codes and CLOB text. Load the two
occurrence times as intervals since midnight with zero days.

For Db2 on Linux, UNIX or Windows, configure an authenticated IBM ODBC
data source with the intended database and current schema. Use its name
in `PCDM_DATABASE_URL`. The `odbc` extra installs pyodbc. Install the driver
manager and vendor driver separately. The SQL file is for an empty schema.
Direct deployment checks `SYSCAT.TABLES` to skip existing tables.

```sh
uv run pcdm-deploy --ddl oracle > pcdm-oracle.sql
PCDM_DATABASE_URL='db2://PCDM_DB2' uv run --extra odbc pcdm-deploy --apply
```

### MonetDB

Choose an existing empty schema with `?schema=pcdm`. Use `&tls=true` for a
TLS endpoint. The [Python client](https://pypi.org/project/pymonetdb/)
uses the server's default schema if you omit the schema parameter. Each
foreign key gets a distinct name so both references on
`reinsurance_agreement.agreement_id` can be enforced.

### H2 and HyperSQL

Use Java 17 or later with a local file prefix. Set `CLASSPATH` **before**
launching Python. Download the [H2](https://h2database.com/html/download.html)
or [HyperSQL](https://hsqldb.org/) JDBC jar separately. The `jdbc` extra
provides JPype. Use a different file prefix for each engine.

```sh
CLASSPATH=/path/to/h2-2.4.240.jar PCDM_DATABASE_URL='h2:///pcdm-h2' uv run --extra jdbc pcdm-deploy --apply
CLASSPATH=/path/to/hsqldb-2.7.4.jar PCDM_DATABASE_URL='hsqldb:///pcdm-hsql' uv run --extra jdbc pcdm-deploy --apply
```

These local development files use the embedded engine's initial `SA` user
with an empty password. Keep them in a private directory. For a secured
server, export the SQL and run it through your authenticated JDBC client.

### BigQuery and Spanner

Set up [Application Default Credentials](https://cloud.google.com/docs/authentication/provide-credentials-adc)
for your project. Keep credentials out of both URLs. PCDM uses an existing
BigQuery dataset or Spanner GoogleSQL database. Supply explicit integer IDs.

```sh
PCDM_DATABASE_URL='bigquery://my-project/pcdm' uv run --extra bigquery pcdm-deploy --apply
PCDM_DATABASE_URL='spanner://my-project/my-instance/pcdm' uv run --extra spanner pcdm-deploy --apply
```

BigQuery runs the script with the dataset set as the default. When using
the exported script, set the default dataset in your client. [BigQuery
keys](https://cloud.google.com/bigquery/docs/primary-foreign-keys) are
informational. BigQuery disallows self-references, so validate
`geographic_location.parent_geographic_location_id` on load.

Spanner applies the ordered DDL as one schema update and waits for it to
finish. [Foreign keys](https://cloud.google.com/spanner/docs/foreign-keys/overview)
are enforced. Store occurrence times as `HH:MM:SS.ffffff` text. Testing used
the [Spanner emulator](https://cloud.google.com/spanner/docs/emulator).
Hosted quotas, IAM and performance still need verification.

### Redshift and Fabric Warehouse (experimental)

Use explicit IDs and check primary and foreign keys during ingestion.
[Redshift](https://docs.aws.amazon.com/redshift/latest/dg/t_Defining_constraints.html)
uses an [Amazon ODBC data source](https://docs.aws.amazon.com/redshift/latest/mgmt/odbc20-configuration-options.html).
Configure authentication, TLS with hostname verification and a dedicated
schema first in the user's search path. Install the driver manager and vendor
driver separately, then use the `odbc` extra with `redshift://PCDM_REDSHIFT`. Text is limited to
65,535 bytes, with 128 bytes for codes.

For [Fabric Warehouse](https://learn.microsoft.com/fabric/data-warehouse/table-constraints),
configure an authenticated Microsoft ODBC data source for the warehouse
and use `fabric://PCDM_FABRIC`. Tables are created in `dbo`. Each guarded
batch adds informational keys with `ALTER TABLE`. If a batch fails after
table creation, inspect and complete that table's missing constraints
before retrying. Text is limited to 8,000 bytes, with 128 bytes for codes.

### YugabyteDB and Citus

Use the YSQL endpoint for YugabyteDB. The test used a single node with
a colocated database. Each table creation runs in autocommit
mode. For Citus, connect to the coordinator with the extension already enabled.
Choose a dedicated empty schema ahead of `public` in the search path.
PCDM uses [Citus reference tables](https://docs.citusdata.com/en/stable/develop/reference_ddl.html)
for the 74 tables referenced by foreign keys. The remaining 182 tables
are distributed by their primary key. Integer keys use 64 bits. Review the
cost of copying parent tables to every worker before loading production data.
Existing tables keep their current placement.

### Analytical databases

Supply explicit IDs when loading data. All 303 relationships appear in SQL
comments. None become foreign key constraints. Validate duplicates and
orphaned references in your loading process. Store the two occurrence times
as text in `HH:MM:SS.ffffff` format.

* ClickHouse uses MergeTree tables ordered by the original primary key,
  `Date32` for dates and nullable types for optional fields. Use an HTTP
  endpoint or append `?secure=true` for HTTPS.
* Apache Doris and StarRocks use their MySQL protocol endpoints. The
  duplicate key layouts put the original primary key first and use it
  for hash distribution. The scripts assume one bucket and one replica
  for a single-node trial. Adjust those settings in the exported SQL before
  a cluster deployment. Non-key strings use `STRING` in Doris and
  `VARCHAR(65533)` in StarRocks.

### SQL Server (experimental)

Generate a T-SQL script without installing a driver. To apply the schema
directly, install [Microsoft's ODBC Driver 18 for SQL Server](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)
and an ODBC driver manager such as unixODBC on Linux. The `mssql` extra
installs the Python adapter, pyodbc.

```sh
uv run pcdm-deploy --ddl mssql > pcdm-mssql.sql
uv run --extra mssql pcdm-deploy --apply
```

Set `PCDM_DATABASE_URL` before applying. For Windows integrated
authentication, an example is `mssql://localhost:1433/pcdm`. To choose a
different installed driver, append the [SQLAlchemy driver parameter](https://docs.sqlalchemy.org/en/20/dialects/mssql.html#hostname-connections),
for example `?driver=ODBC+Driver+17+for+SQL+Server`.

PCDM creates tables in the login's default schema. Each statement checks
for an existing table with `OBJECT_ID`. The script uses `IDENTITY` for
generated integer IDs and declares 297 foreign keys. It uses `NVARCHAR(128)`
for string keys and references because SQL Server [limits index key types](https://learn.microsoft.com/en-us/sql/t-sql/statements/create-index-transact-sql).
Other text uses `NVARCHAR(MAX)`. Omit generated IDs when inserting rows.

### Databricks (experimental)

Generate Delta SQL offline or run it in a Databricks SQL warehouse. Select
an existing Unity Catalog catalog and an empty schema with permission to
create and read tables. Use a warehouse that supports [Delta TIME columns](https://docs.databricks.com/aws/en/sql/language-manual/data-types/time-type).
The two occurrence times use `TIME(6)`.

```sh
uv run pcdm-deploy --ddl databricks > pcdm-databricks.sql
```

For direct deployment, supply a personal access token through the
`DATABRICKS_TOKEN` environment variable. Keep it out of the URL.
Use the server hostname and HTTP path from the warehouse connection details
with the [Databricks SQL Connector for Python](https://docs.databricks.com/aws/en/dev-tools/python-sql-connector).

```sh
export PCDM_DATABASE_URL='databricks://host?http_path=/sql/1.0/warehouses/id&catalog=main&schema=pcdm'
uv run --extra databricks pcdm-deploy --apply
```

Supply explicit IDs. Unity Catalog records the 256 primary keys and 296
foreign keys as [informational constraints](https://docs.databricks.com/aws/en/tables/constraints).
Validate uniqueness and references during ingestion. Databricks
[allows one foreign key per set of child columns](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-ddl-create-table-constraint).
PCDM keeps the reference from `reinsurance_agreement.agreement_id` to
`agreement.agreement_id` and records the additional link to `policy.policy_id`
in a SQL comment. The original relationship remains in the dictionary.

### Snowflake (experimental)

You can generate the full script on your computer without an account.
The `snowflake` extra installs the [Snowflake SQLAlchemy dialect](https://docs.snowflake.com/en/developer-guide/sqlalchemy/sqlalchemy).

```sh
uv run --extra snowflake pcdm-deploy --ddl snowflake > pcdm-snowflake.sql
```

The script has been compiled offline. A live Snowflake deployment still
needs verification. To try it, use an existing account or a
[Snowflake trial](https://docs.snowflake.com/en/user-guide/admin-trial-account).
Choose a database and an empty schema where your role can create tables.
Run the SQL file in a worksheet, or supply a Snowflake SQLAlchemy URL through
`PCDM_DATABASE_URL` and run `uv run --extra snowflake pcdm-deploy --apply`.
Include the database and schema in the URL. Keep credentials out of source
control and shell history.

## How the keys differ

The model and dictionary describe 303 references. The original SQLite
deployment retains all 303 declarations. Six point to columns that can repeat,
so enabling SQLite foreign key checks can produce a foreign key mismatch.
The other relational scripts start with 297 references to unique or primary
keys and list the remaining six in comments. Databricks and BigQuery each omit one additional
constraint as described above. The deployment command reports all omitted
references on standard error.

| Referencing table | Columns kept for joins without a foreign key constraint |
| --- | --- |
| `party_relationship_role` | `party_id`, `related_party_id`, `relationship_type_code`, `relationship_begin_date` |
| `policy` | `agreement_id` still references `agreement.agreement_id`. Only the reference to `reinsurance_agreement.agreement_id` is omitted. |
| `policy_coverage_detail` | `coverage_part_code` |

PostgreSQL enforces the 297 declared foreign keys. On
[standard Snowflake tables](https://docs.snowflake.com/en/sql-reference/constraints-overview),
primary and foreign keys describe relationships. Validate uniqueness and
referential integrity when loading data.

For a fresh deployment, check that the selected schema has 256 tables and
756 columns. Use `current_schema` in PostgreSQL and `CURRENT_SCHEMA()` in Snowflake.

```sql
SELECT COUNT(DISTINCT table_name) AS table_count, COUNT(*) AS column_count
FROM information_schema.columns
WHERE table_schema = CURRENT_SCHEMA();
```

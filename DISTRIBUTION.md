# PCDM license and distribution

PCDM source is available under the [Mozilla Public License 2.0](LICENSE).
Retain license notices and provide recipients of executable forms with access
to the matching covered source, including changes. See the
[Mozilla FAQ](https://www.mozilla.org/en-US/MPL/2.0/FAQ/).

The [site licenses page](https://casact.github.io/pcdm/licenses/) provides the
explorer source and third-party notices. The [OMG specification](https://www.omg.org/spec/PC/1.0/PDF)
and CAS branding have separate terms.

## Badge credits and trademarks

Database badges describe compatibility verified by PCDM's own tests.
The [SQLite square icon](https://commons.wikimedia.org/wiki/File:Sqlite-square-icon.svg)
by Loki 66, based on Mike Toews’s SVG of D. Richard Hipp’s logo, is reproduced
at badge size under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
PostgreSQL and the [Slonik elephant logo](https://www.postgresql.org/about/policies/trademarks/)
are registered trademarks of the PostgreSQL Community Association of Canada.
[MariaDB](https://mariadb.com/trademarks/) is a trademark of MariaDB plc.
Percona Server for MySQL is a trademark of Percona Inc.

The [pytest logo](https://github.com/pytest-dev/design/blob/master/pytest_logo/pytest_logo_notext.svg)
© 2016–2017 Vasily Kuznetsov and others is reproduced at badge size under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
The [Python Software Foundation](https://www.python.org/psf/trademarks/) owns the Python name and logo
and the registered trademarks for [PyPI and its blocks logo](https://pypi.org/trademarks/).
Node.js and the Node.js logo are trademarks of the [OpenJS Foundation](https://trademark-list.openjsf.org/).
TypeScript is a trademark of [Microsoft Corporation](https://www.microsoft.com/en-us/legal/intellectualproperty/trademarks).
React is a registered trademark of [LF Projects, LLC](https://lfprojects.org/policies/trademark-policy/).
The OSI keyhole logo is a registered trademark of the [Open Source Initiative](https://opensource.org/about/brand-and-trademark-guidelines).
PCDM is not affiliated with or endorsed by the Open Source Initiative.
Use of these marks does not imply sponsorship or endorsement by their owners.

## Python releases

The Python wheel contains PCDM source, metadata, the license and this guide.
Install database drivers as optional dependencies. Before distributing a container
or prebuilt Python environment, review the [packaging checklist](#optional-drivers-and-packaged-environments)
for native libraries, notices and source availability.

Build and inspect the Python wheel and source distribution from the repository root.

```sh
uv lock --check
uv build
uv run python tests/check_distribution.py --check-pypi
```

The check verifies the license expression, license text, distribution guide
and source inventory in both archives. It also confirms that optional drivers
remain separate. The last flag queries the public index without uploading anything.
Use a fresh version for each release. The historical 0.1.0 source archive
lacks a standalone license file. Its wheel contains the MPL text.
[PyPI forbids replacing a previously used filename](https://docs.pypi.org/publishing/troubleshooting/).

## Optional drivers and packaged environments

The project's wheel and source distribution ship no third-party drivers.
An image, standalone application or preinstalled environment can contain
additional software. For each platform you intend to distribute, inventory
the files installed with the selected extras. Keep complete license and
notice directories, including credits for bundled libraries. Check the
actual artifacts again when versions or platforms change.

| Component | What to check if you redistribute it |
| --- | --- |
| PostgreSQL, Citus, YugabyteDB and CockroachDB | The `postgresql` and `cockroachdb` extras use Psycopg and psycopg-binary under LGPL-3.0-only. For a combined work, review [LGPL section 4](https://spdx.org/licenses/LGPL-3.0-only.html). Include the applicable LGPL and GPL texts, notices and access to corresponding sources. Preserve the ability to replace or relink the library. Inspect [bundled client libraries](https://www.psycopg.org/psycopg3/docs/basic/install.html) such as libpq, OpenSSL, Kerberos and LDAP separately. |
| ClickHouse and Databricks | Keep certifi's MPL notices and corresponding source available when shipping certifi. |
| Databricks | Keep the pandas and NumPy wheel notices. Linux builds may include OpenBLAS and libgfortran. Read the [GCC runtime exception](https://www.gnu.org/licenses/gcc-exception-3.1-faq.html) alongside the GPL text. |
| SQL Server and hosted services | The Python adapter's license does not authorize redistribution of a native ODBC driver, database server or access to a hosted service. Review the provider's terms separately. |
| CockroachDB | Keep the [SQLAlchemy adapter](https://pypi.org/project/sqlalchemy-cockroachdb/) Apache 2.0 license. The [database license](https://www.cockroachlabs.com/docs/stable/licensing-faqs) is separate. Only a local development node was tested. |
| Oracle | [python-oracledb](https://github.com/oracle/python-oracledb/blob/main/LICENSE.txt) offers UPL 1.0 or Apache 2.0. Keep LICENSE, NOTICE and THIRD_PARTY_LICENSES together. Thin mode avoids shipping Oracle Client. |
| Db2, Amazon Redshift and Microsoft Fabric | The `odbc` extra uses [pyodbc](https://github.com/mkleehammer/pyodbc) under MIT-0. Provide your own ODBC data source. Obtain the IBM, Amazon or Microsoft driver under its vendor terms. |
| BigQuery and Spanner | The [Google Cloud Python clients](https://github.com/googleapis/google-cloud-python) are Apache 2.0. Keep notices for dependencies, including gRPC and the native CRC library, and inspect each platform's wheels. |
| MonetDB | [pymonetdb](https://pypi.org/project/pymonetdb/) is MPL 2.0. Preserve the license and provide access to matching source and covered changes. |
| H2 and HyperSQL | Keep Apache 2.0 and NOTICE from [JPype](https://github.com/jpype-project/jpype). The Java runtime and JDBC jars are separate installations. Review the [H2 dual license](https://h2database.com/html/license.html) or both [HyperSQL notices](https://www.hsqldb.org/web/hsqlLicense.html) before bundling. |
| Build and test tools | Distribute only the required runtime. Browser binaries, Node and native build tools have separate terms if bundled. |

## Website releases

Follow the [documentation build instructions](https://casact.github.io/pcdm/contributing/#building-the-documentation).
Vite emits license texts from the modules in the browser bundle. Sphinx
combines them with the font and theme notices and publishes the matching
explorer and schema source. Run `uv run --no-sync python tests/check_pages.py`
on the completed site. Open **Licenses** to inspect the actual downloads.

When updating dependencies, check these inputs.

- **Explorer.** Check `docs/_static/explorer/licenses.json` after a frontend
  build. For an elkjs change, update the source revisions in
  [the worker notices](docs/_notices/elkjs.txt) and [licenses page](docs/licenses.rst).
  Check the upstream release and Gradle inputs for new terms. Keep original
  notices and access to source under the [EPL](https://spdx.org/licenses/EPL-2.0.html).
- **Theme.** Check the emitted source maps against the matching PyData
  theme release's npm lockfile. Refresh [browser notices](docs/_notices/theme.txt)
  from the packages verified against that lockfile. Sphinx, Pygments and
  PyData license texts come from the installed distributions.
- **Fonts.** Check both styles' embedded copyright and reserved names.
  Source Sans 3 version 3.052 carries Adobe's 2023 notice. The accompanying
  file also retains [Adobe's 3.052R license](https://github.com/adobe-fonts/source-sans/blob/3.052R/LICENSE.md).
  Keep the Montserrat and Source Sans 3 notices with their font files.
- **Branding.** The logo and favicon match the [CAS site assets](https://github.com/casact/casact.github.io/tree/44698fb2ebc8b9640db4f14837d86bc3bfc70ef9/docs/_static/images).
  They identify CAS on this project site. Obtain authorization or replace
  the branding before using it for a separate site.
- **Model.** [OMG permits implementations](https://www.omg.org/gettingstarted/overview.htm).
  Check the [specification's terms](https://www.omg.org/spec/PC/1.0/PDF)
  before reproducing source text or artwork. The README uses the original
  Version 4f diagram in `docs/pcdmcdm.png`. To regenerate the documentation
  fallback image in `docs/conceptual-model-preview.png` after a full site build, run
  `uv run --no-sync python tests/check_pages.py --render-preview`.

### Publish and verify the site

For the first deployment, select **GitHub Actions** as the source in
[Settings → Pages](https://github.com/casact/PCDM/settings/pages).
Pull requests build and test the site. A push to `master` or a manual run
of **Documentation** on `master` publishes `docs/_build/dirhtml/` as the
root of the project site. GitHub Pages supplies the project path.

The workflow checks the lowercase [homepage](https://casact.github.io/pcdm/)
and nested pages after publishing. For the first release, follow **Data model**
→ **Claim** and select `policy_coverage_detail`. Open its dictionary entry
and follow **View in Policy diagram** to confirm the link restores that table.

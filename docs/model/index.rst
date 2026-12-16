:html_theme.sidebar_secondary.remove:

.. _conceptual-model:

Conceptual data model
=====================

.. pcdm-diagram::
   :domain: conceptual

Subject areas
-------------

Each diagram shows the tables in one subject area and their links to
other areas. The selected table and its direct connections stand out.
More distant tables and lines appear lighter. Click anywhere on a table
to focus it. A table from another subject area opens in its own diagram.

Open **Related areas** to see which subject areas share foreign keys
with this one. Areas linked to the selected table appear first. If
several tables connect to an area, expand its name to choose one.

Use **Show all fields** to expand the tables. Drag tables to rearrange
them. **Fit view** shows the whole diagram, **Center selected table**
brings the current table back into view, and **Reset layout** restores
the original positions. See the :doc:`data dictionary </dictionary/index>`
for full field definitions.

Use **Fields** and **SQL** in the side panel to switch between field
definitions and queries you can copy into a SQLite client. Select a
relationship line to inspect the fields it connects or see how to join
the two tables and count matching rows.

Read the symbols next to a table to see how many of its rows can match
one row at the other end. A circle means zero is allowed, a bar means one,
and a crow’s foot means many. For example, a claim can have zero or more
``claim_coverage`` rows. Each of those rows can refer to zero or one claim
because ``claim_id`` is nullable.

The diagrams use the keys declared in the SQLAlchemy models. A reference
to a field without a uniqueness constraint can match multiple rows on
that value. This applies to individual fields such as
``policy_coverage_part.coverage_part_code``.

.. include:: ../_build/domains.inc

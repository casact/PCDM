:html_theme.sidebar_secondary.remove:

.. _conceptual-model:

Conceptual data model
=====================

.. pcdm-diagram::
   :domain: conceptual

Subject areas
-------------

Choose a subject area to explore its tables. Each diagram shows the
selected table and its direct foreign key relationships. Follow a table
name to continue into a related subject area, or browse the
:doc:`data dictionary </dictionary/index>` for field definitions.

Use **Show all fields** to expand the tables. On larger diagrams, use
**Fit view** to see every connection or **Reset layout** to return to the
selected table.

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

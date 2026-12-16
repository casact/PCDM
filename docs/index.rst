:html_theme.sidebar_secondary.remove:

Property Casualty Data Model
============================

PCDM is a `SQLAlchemy <https://www.sqlalchemy.org/>`_ implementation of the
`Object Management Group’s Property Casualty Data Model <https://www.omg.org/spec/PC/About-PC/>`_.
Its relational schema mirrors the way an insurance company stores data.
Preview SQL or create an empty schema for one of the 28 targets in the
:doc:`database compatibility matrix <databases>`.

PCDM groups **256 tables into 13 subject areas**. In auto insurance, for
example, the Party tables identify the policyholder, the Insurable Object
tables describe the vehicle, and the Policy tables specify its coverage.
The Claim and Money tables track losses and payments.

.. pcdm-diagram::
   :domain: conceptual
   :static:

.. container:: pcdm-home

   .. container:: pcdm-tile pcdm-start

      :doc:`Getting started <getting-started>`

      Choose a database and run your first query.

   .. container:: pcdm-tile pcdm-model

      :doc:`Data model <model/index>`

      Explore how entities and tables connect in interactive diagrams.

   .. container:: pcdm-tile pcdm-dictionary

      :doc:`Data dictionary <dictionary/index>`

      Look up fields, data types and keys across all 256 tables.

.. toctree::
   :hidden:
   :maxdepth: 1

   PCDM <self>
   getting-started
   Data model <model/index>
   dictionary/index
   contributing

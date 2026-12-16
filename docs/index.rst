:html_theme.sidebar_secondary.remove:

Property Casualty Data Model
============================

PCDM is a `SQLAlchemy <https://www.sqlalchemy.org/>`_ implementation of the
`Object Management Group’s Property Casualty Data Model <https://www.omg.org/spec/PC/About-PC/>`_.
Its relational schema mirrors the way an insurance company stores data.
You can use PCDM to create a SQLite database in seconds for testing or
adapt it for PostgreSQL and other relational databases.

PCDM groups **256 tables into 13 subject areas**. In auto insurance, for
example, the Party tables identify the policyholder, the Insurable Object
tables describe the vehicle, and the Policy tables specify its coverage.
The Claim and Money tables track losses and payments.

.. toctree::
   :maxdepth: 1

   PCDM <self>
   getting-started
   Data model <model/index>
   dictionary/index

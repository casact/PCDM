"""Load the same model for deployment and documentation without connecting."""

from importlib import import_module
from typing import Any

from sqlalchemy import Column, Index, MetaData, PrimaryKeyConstraint, Table, UniqueConstraint

from pcdm.base import Base

MODULES: tuple[str, ...] = (
    "party",
    "account",
    "policy",
    "claim",
    "assessment",
    "agreementrole",
    "claimrole",
    "staffing",
    "partyst",
    "insurable",
    "money",
    "event",
    "product",
)


def load_metadata() -> MetaData:
    for module in MODULES:
        import_module(f"pcdm.{module}")
    return Base.metadata


def unique_keys(table: Table) -> set[tuple[Column[Any], ...]]:
    """Column tuples that can identify a single row in the model."""
    keys: list[PrimaryKeyConstraint | UniqueConstraint | Index] = [
        key
        for key in table.constraints
        if isinstance(key, (PrimaryKeyConstraint, UniqueConstraint))
    ]
    keys.extend(index for index in table.indexes if index.unique)
    return {tuple(key.columns) for key in keys}

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pcdm.base import Base

if TYPE_CHECKING:
    from pcdm.party import Grouping, Organization


class OrganizationUnit(Base):
    __tablename__ = "organization_unit"

    organization_unit_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    organization_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("organization.organization_id")
    )

    organization_unit_name: Mapped[str | None] = mapped_column(String)

    organization_unit_description: Mapped[str | None] = mapped_column(String)

    industry_code: Mapped[int | None] = mapped_column(Integer)

    accounting_code: Mapped[int | None] = mapped_column(Integer)

    work_site_type_code: Mapped[int | None] = mapped_column(Integer)

    organization: Mapped[Organization | None] = relationship(
        "Organization",
        primaryjoin="OrganizationUnit.organization_id == Organization.organization_id",
        back_populates="organization_unit",
    )

    field_organization_unit: Mapped[list[FieldOrganizationUnit]] = relationship(
        "FieldOrganizationUnit",
        primaryjoin="OrganizationUnit.organization_unit_id == FieldOrganizationUnit.organization_unit_id",
        back_populates="organization_unit",
    )

    administrative_organization_unit: Mapped[list[AdministrativeOrganizationUnit]] = relationship(
        "AdministrativeOrganizationUnit",
        primaryjoin="OrganizationUnit.organization_unit_id == AdministrativeOrganizationUnit.organization_unit_id",
        back_populates="organization_unit",
    )

    def __repr__(self) -> str:
        return (
            f"<OrganizationUnit(organization_id='{self.organization_id!s}', "
            f"organization_unit_name='{self.organization_unit_name!s}', "
            f"organization_unit_description='{self.organization_unit_description!s}', "
            f"industry_code='{self.industry_code!s}', "
            f"accounting_code='{self.accounting_code!s}', "
            f"work_site_type_code='{self.work_site_type_code!s}')>"
        )


class FieldOrganizationUnit(Base):
    __tablename__ = "field_organization_unit"

    field_organization_unit_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    organization_unit_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("organization_unit.organization_unit_id")
    )

    organization_unit: Mapped[OrganizationUnit | None] = relationship(
        "OrganizationUnit",
        primaryjoin="FieldOrganizationUnit.organization_unit_id == OrganizationUnit.organization_unit_id",
        back_populates="field_organization_unit",
    )

    territory: Mapped[list[Territory]] = relationship(
        "Territory",
        primaryjoin="FieldOrganizationUnit.field_organization_unit_id == Territory.field_organization_unit_id",
        back_populates="field_organization_unit",
    )

    def __repr__(self) -> str:
        return f"<FieldOrganizationUnit(organization_unit_id='{self.organization_unit_id!s}')>"


class Territory(Base):
    __tablename__ = "territory"

    territory_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    field_organization_unit_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("field_organization_unit.field_organization_unit_id")
    )

    field_organization_unit: Mapped[FieldOrganizationUnit | None] = relationship(
        "FieldOrganizationUnit",
        primaryjoin="Territory.field_organization_unit_id == FieldOrganizationUnit.field_organization_unit_id",
        back_populates="territory",
    )

    regional_office: Mapped[list[RegionalOffice]] = relationship(
        "RegionalOffice",
        primaryjoin="Territory.territory_id == RegionalOffice.territory_id",
        back_populates="territory",
    )

    def __repr__(self) -> str:
        return f"<Territory(field_organization_unit_id='{self.field_organization_unit_id!s}')>"


class RegionalOffice(Base):
    __tablename__ = "regional_office"

    regional_office_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    territory_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("territory.territory_id"))

    territory: Mapped[Territory | None] = relationship(
        "Territory",
        primaryjoin="RegionalOffice.territory_id == Territory.territory_id",
        back_populates="regional_office",
    )

    branch_office: Mapped[list[BranchOffice]] = relationship(
        "BranchOffice",
        primaryjoin="RegionalOffice.regional_office_id == BranchOffice.regional_office_id",
        back_populates="regional_office",
    )

    def __repr__(self) -> str:
        return f"<RegionalOffice(territory_id='{self.territory_id!s}')>"


class BranchOffice(Base):
    __tablename__ = "branch_office"

    branch_office_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    regional_office_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("regional_office.regional_office_id")
    )

    regional_office: Mapped[RegionalOffice | None] = relationship(
        "RegionalOffice",
        primaryjoin="BranchOffice.regional_office_id == RegionalOffice.regional_office_id",
        back_populates="branch_office",
    )

    def __repr__(self) -> str:
        return f"<BranchOffice(regional_office_id='{self.regional_office_id!s}')>"


class AdministrativeOrganizationUnit(Base):
    __tablename__ = "administrative_organization_unit"

    administrative_organization_unit_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    organization_unit_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("organization_unit.organization_unit_id")
    )

    organization_unit: Mapped[OrganizationUnit | None] = relationship(
        "OrganizationUnit",
        primaryjoin="AdministrativeOrganizationUnit.organization_unit_id == OrganizationUnit.organization_unit_id",
        back_populates="administrative_organization_unit",
    )

    department: Mapped[list[Department]] = relationship(
        "Department",
        primaryjoin="AdministrativeOrganizationUnit.administrative_organization_unit_id == Department.administrative_organization_unit_id",
        back_populates="administrative_organization_unit",
    )

    def __repr__(self) -> str:
        return (
            "<AdministrativeOrganizationUnit("
            f"organization_unit_id='{self.organization_unit_id!s}')>"
        )


class Department(Base):
    __tablename__ = "department"

    department_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    administrative_organization_unit_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("administrative_organization_unit.administrative_organization_unit_id")
    )

    administrative_organization_unit: Mapped[AdministrativeOrganizationUnit | None] = relationship(
        "AdministrativeOrganizationUnit",
        primaryjoin="Department.administrative_organization_unit_id == AdministrativeOrganizationUnit.administrative_organization_unit_id",
        back_populates="department",
    )

    def __repr__(self) -> str:
        return (
            "<Department("
            f"administrative_organization_unit_id='{self.administrative_organization_unit_id!s}')>"
        )


class ForProfitOrganization(Base):
    __tablename__ = "for_profit_organization"

    for_profit_organization_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    organization_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("organization.organization_id")
    )

    organization: Mapped[Organization | None] = relationship(
        "Organization",
        primaryjoin="ForProfitOrganization.organization_id == Organization.organization_id",
        back_populates="for_profit_organization",
    )

    def __repr__(self) -> str:
        return f"<ForProfitOrganization(organization_id='{self.organization_id!s}')>"


class GovernmentOrganization(Base):
    __tablename__ = "government_organization"

    government_organization_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    organization_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("organization.organization_id")
    )

    organization: Mapped[Organization | None] = relationship(
        "Organization",
        primaryjoin="GovernmentOrganization.organization_id == Organization.organization_id",
        back_populates="government_organization",
    )

    def __repr__(self) -> str:
        return f"<GovernmentOrganization(organization_id='{self.organization_id!s}')>"


class NotForProfitOrganization(Base):
    __tablename__ = "not_for_profit_organization"

    not_for_profit_organization_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    organization_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("organization.organization_id")
    )

    organization: Mapped[Organization | None] = relationship(
        "Organization",
        primaryjoin="NotForProfitOrganization.organization_id == Organization.organization_id",
        back_populates="not_for_profit_organization",
    )

    def __repr__(self) -> str:
        return f"<NotForProfitOrganization(organization_id='{self.organization_id!s}')>"


class ProfessionalGroup(Base):
    __tablename__ = "professional_group"

    professional_group_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    grouping_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("grouping.grouping_id"))

    grouping: Mapped[Grouping | None] = relationship(
        "Grouping",
        primaryjoin="ProfessionalGroup.grouping_id == Grouping.grouping_id",
        back_populates="professional_group",
    )

    def __repr__(self) -> str:
        return f"<ProfessionalGroup(grouping_id='{self.grouping_id!s}')>"


class Project(Base):
    __tablename__ = "project"

    project_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    grouping_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("grouping.grouping_id"))

    grouping: Mapped[Grouping | None] = relationship(
        "Grouping",
        primaryjoin="Project.grouping_id == Grouping.grouping_id",
        back_populates="project",
    )

    def __repr__(self) -> str:
        return f"<Project(grouping_id='{self.grouping_id!s}')>"


class Team(Base):
    __tablename__ = "team"

    team_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    grouping_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("grouping.grouping_id"))

    grouping: Mapped[Grouping | None] = relationship(
        "Grouping", primaryjoin="Team.grouping_id == Grouping.grouping_id", back_populates="team"
    )

    def __repr__(self) -> str:
        return f"<Team(grouping_id='{self.grouping_id!s}')>"

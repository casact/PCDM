from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pcdm.base import Base

if TYPE_CHECKING:
    from pcdm.account import StaffingAgreement
    from pcdm.party import Organization, PartyRole, Person


class StaffPositionAssignment(Base):
    __tablename__ = "staff_position_assignment"

    staff_position_assignment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    person_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("person.person_id"))

    organization_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("organization.organization_id")
    )

    staff_position_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("staff_position.staff_position_id")
    )

    begin_date: Mapped[date | None] = mapped_column(Date)

    end_date: Mapped[date | None] = mapped_column(Date)

    person: Mapped[Person | None] = relationship(
        "Person",
        primaryjoin="StaffPositionAssignment.person_id == Person.person_id",
        back_populates="staff_position_assignment",
    )

    organization: Mapped[Organization | None] = relationship(
        "Organization",
        primaryjoin="StaffPositionAssignment.organization_id == Organization.organization_id",
        back_populates="staff_position_assignment",
    )

    staff_position: Mapped[StaffPosition | None] = relationship(
        "StaffPosition",
        primaryjoin="StaffPositionAssignment.staff_position_id == StaffPosition.staff_position_id",
        back_populates="staff_position_assignment",
    )

    def __repr__(self) -> str:
        return (
            f"<StaffPositionAssignment(person_id='{self.person_id!s}', "
            f"organization_id='{self.organization_id!s}', "
            f"staff_position_id='{self.staff_position_id!s}', "
            f"begin_date='{self.begin_date!s}', "
            f"end_date='{self.end_date!s}')>"
        )


class StaffPosition(Base):
    __tablename__ = "staff_position"

    staff_position_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    staff_position_name: Mapped[str | None] = mapped_column(String)

    staff_position_description: Mapped[str | None] = mapped_column(String)

    staff_classification_code: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("staff_classification.staff_classification_code")
    )

    staff_position_assignment: Mapped[list[StaffPositionAssignment]] = relationship(
        "StaffPositionAssignment",
        primaryjoin="StaffPosition.staff_position_id == StaffPositionAssignment.staff_position_id",
        back_populates="staff_position",
    )

    staff_classification: Mapped[StaffClassification | None] = relationship(
        "StaffClassification",
        primaryjoin="StaffPosition.staff_classification_code == StaffClassification.staff_classification_code",
        back_populates="staff_position",
    )

    def __repr__(self) -> str:
        return (
            f"<StaffPosition(staff_position_name='{self.staff_position_name!s}', "
            f"staff_position_description='{self.staff_position_description!s}', "
            f"staff_classification_code='{self.staff_classification_code!s}')>"
        )


class StaffClassification(Base):
    __tablename__ = "staff_classification"

    staff_classification_code: Mapped[int] = mapped_column(Integer, primary_key=True)

    staff_classification_name: Mapped[str | None] = mapped_column(String)

    staff_classification_description: Mapped[str | None] = mapped_column(String)

    staff_position: Mapped[list[StaffPosition]] = relationship(
        "StaffPosition",
        primaryjoin="StaffClassification.staff_classification_code == StaffPosition.staff_classification_code",
        back_populates="staff_classification",
    )

    def __repr__(self) -> str:
        return (
            "<StaffClassification("
            f"staff_classification_name='{self.staff_classification_name!s}', "
            f"staff_classification_description='{self.staff_classification_description!s}')>"
        )


class StaffingOrganization(Base):
    __tablename__ = "staffing_organization"

    staffing_organization_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="StaffingOrganization.party_role_code == PartyRole.party_role_code",
        back_populates="staffing_organization",
    )

    def __repr__(self) -> str:
        return f"<StaffingOrganization(party_role_code='{self.party_role_code!s}')>"


class Staff(Base):
    __tablename__ = "staff"

    staff_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="Staff.party_role_code == PartyRole.party_role_code",
        back_populates="staff",
    )

    def __repr__(self) -> str:
        return f"<Staff(party_role_code='{self.party_role_code!s}')>"


class EmploymentAgreement(Base):
    __tablename__ = "employment_agreement"

    employment_agreement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    staffing_agreement_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("staffing_agreement.staffing_agreement_id")
    )

    staffing_agreement: Mapped[StaffingAgreement | None] = relationship(
        "StaffingAgreement",
        primaryjoin="EmploymentAgreement.staffing_agreement_id == StaffingAgreement.staffing_agreement_id",
        back_populates="employment_agreement",
    )

    def __repr__(self) -> str:
        return f"<EmploymentAgreement(staffing_agreement_id='{self.staffing_agreement_id!s}')>"


class ConsultantContract(Base):
    __tablename__ = "consultant_contract"

    consultant_contract_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    staffing_agreement_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("staffing_agreement.staffing_agreement_id")
    )

    staffing_agreement: Mapped[StaffingAgreement | None] = relationship(
        "StaffingAgreement",
        primaryjoin="ConsultantContract.staffing_agreement_id == StaffingAgreement.staffing_agreement_id",
        back_populates="consultant_contract",
    )

    def __repr__(self) -> str:
        return f"<ConsultantContract(staffing_agreement_id='{self.staffing_agreement_id!s}')>"


class ThirdPartyStaffingAgreement(Base):
    __tablename__ = "third_party_staffing_agreement"

    third_party_staffing_agreement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    staffing_agreement_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("staffing_agreement.staffing_agreement_id")
    )

    staffing_agreement: Mapped[StaffingAgreement | None] = relationship(
        "StaffingAgreement",
        primaryjoin="ThirdPartyStaffingAgreement.staffing_agreement_id == StaffingAgreement.staffing_agreement_id",
        back_populates="third_party_staffing_agreement",
    )

    def __repr__(self) -> str:
        return (
            f"<ThirdPartyStaffingAgreement(staffing_agreement_id='{self.staffing_agreement_id!s}')>"
        )

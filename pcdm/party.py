from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pcdm.base import Base

if TYPE_CHECKING:
    from pcdm.account import (
        AccountAgreement,
        AccountPartyRole,
        AgencyContract,
        AutoRepairShopContract,
        BrokerageContract,
        CommercialAgreement,
        CommutationAgreement,
        DerivativeContract,
        FinancialAccountAgreement,
        GroupAgreement,
        IndividualAgreement,
        IntermediaryAgreement,
        Policy,
        Provider,
        ProviderAgreement,
        ReinsuranceAgreement,
        StaffingAgreement,
    )
    from pcdm.agreementrole import StaffRole
    from pcdm.assessment import (
        AgreementAssessment,
        AssessmentPartyRole,
        ClaimAssessment,
        ObjectAssessment,
        PartyAssessment,
    )
    from pcdm.claim import (
        ArbitrationPartyRole,
        Catastrophe,
        ClaimAmount,
        ClaimArbitration,
        ClaimCoverage,
        ClaimFolder,
        ClaimLitigation,
        LitigationPartyRole,
        Occurrence,
    )
    from pcdm.claimrole import Adjuster, ClaimRole
    from pcdm.insurable import (
        BodyObject,
        FarmEquipment,
        HouseholdContent,
        ManufacturedObject,
        Structure,
        TransportationClass,
        Vehicle,
        WorkersCompClass,
    )
    from pcdm.partyst import (
        ForProfitOrganization,
        GovernmentOrganization,
        NotForProfitOrganization,
        OrganizationUnit,
        ProfessionalGroup,
        Project,
        Team,
    )
    from pcdm.policy import (
        LocationAddress,
        PhysicalLocation,
        PolicyAmount,
        PolicyCoverageDetail,
        Product,
    )
    from pcdm.product import CompanyJurisdiction, RatingTerritoryGeographicLocation, State
    from pcdm.staffing import Staff, StaffingOrganization, StaffPositionAssignment


class Person(Base):
    __tablename__ = "person"

    person_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    prefix_name: Mapped[str | None] = mapped_column(String)

    first_name: Mapped[str | None] = mapped_column(String)

    middle_name: Mapped[str | None] = mapped_column(String)

    last_name: Mapped[str | None] = mapped_column(String)

    suffix_name: Mapped[str | None] = mapped_column(String)

    full_legal_name: Mapped[str | None] = mapped_column(String)

    nickname: Mapped[str | None] = mapped_column(String)

    birth_date: Mapped[date | None] = mapped_column(Date)

    birth_place_name: Mapped[str | None] = mapped_column(String)

    gender_code: Mapped[str | None] = mapped_column(String)

    person_profession: Mapped[list[PersonProfession]] = relationship(
        "PersonProfession",
        primaryjoin="Person.person_id == PersonProfession.person_id",
        back_populates="person",
    )

    staff_work_assignment: Mapped[list[StaffWorkAssignment]] = relationship(
        "StaffWorkAssignment",
        primaryjoin="Person.person_id == StaffWorkAssignment.person_id",
        back_populates="person",
    )

    household_person: Mapped[list[HouseholdPerson]] = relationship(
        "HouseholdPerson",
        primaryjoin="Person.person_id == HouseholdPerson.person_id",
        back_populates="person",
    )

    party: Mapped[Party | None] = relationship(
        "Party", primaryjoin="Person.party_id == Party.party_id", back_populates="person"
    )

    household_person_role: Mapped[list[HouseholdPersonRole]] = relationship(
        "HouseholdPersonRole",
        primaryjoin="Person.person_id == HouseholdPersonRole.person_id",
        back_populates="person",
    )

    party_assessment: Mapped[list[PartyAssessment]] = relationship(
        "PartyAssessment",
        primaryjoin="Person.person_id == PartyAssessment.person_id",
        back_populates="person",
    )

    staff_position_assignment: Mapped[list[StaffPositionAssignment]] = relationship(
        "StaffPositionAssignment",
        primaryjoin="Person.person_id == StaffPositionAssignment.person_id",
        back_populates="person",
    )

    def __repr__(self) -> str:
        return (
            f"<Person(prefix_name='{self.prefix_name!s}', "
            f"first_name='{self.first_name!s}', "
            f"middle_name='{self.middle_name!s}', "
            f"last_name='{self.last_name!s}', "
            f"suffix_name='{self.suffix_name!s}', "
            f"full_legal_name='{self.full_legal_name!s}', "
            f"nickname='{self.nickname!s}', "
            f"birth_date='{self.birth_date!s}', "
            f"birth_place_name='{self.birth_place_name!s}', "
            f"gender_code='{self.gender_code!s}', "
            ")>"
        )


class PersonProfession(Base):
    __tablename__ = "person_profession"

    person_profession_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    person_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("person.person_id"))

    profession_name: Mapped[str | None] = mapped_column(String)

    person: Mapped[Person | None] = relationship(
        "Person",
        primaryjoin="PersonProfession.person_id == Person.person_id",
        back_populates="person_profession",
    )

    def __repr__(self) -> str:
        return (
            f"<PersonProfession(person_id='{self.person_id!s}', "
            f"profession_name='{self.profession_name!s}', "
            ")>"
        )


class Organization(Base):
    __tablename__ = "organization"

    organization_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    organization_type_code: Mapped[int | None] = mapped_column(Integer)

    organization_name: Mapped[str | None] = mapped_column(String)

    alternate_name: Mapped[str | None] = mapped_column(String)

    acronym_name: Mapped[str | None] = mapped_column(String)

    industry_type_code: Mapped[str | None] = mapped_column(String)

    industry_code: Mapped[str | None] = mapped_column(String)

    dun_and_bradstreet_id: Mapped[str | None] = mapped_column(String)

    organization_description: Mapped[str | None] = mapped_column(String)

    staff_work_assignment: Mapped[list[StaffWorkAssignment]] = relationship(
        "StaffWorkAssignment",
        primaryjoin="Organization.organization_id == StaffWorkAssignment.organization_id",
        back_populates="organization",
    )

    party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="Organization.party_id == Party.party_id",
        back_populates="organization",
    )

    staff_position_assignment: Mapped[list[StaffPositionAssignment]] = relationship(
        "StaffPositionAssignment",
        primaryjoin="Organization.organization_id == StaffPositionAssignment.organization_id",
        back_populates="organization",
    )

    organization_unit: Mapped[list[OrganizationUnit]] = relationship(
        "OrganizationUnit",
        primaryjoin="Organization.organization_id == OrganizationUnit.organization_id",
        back_populates="organization",
    )

    for_profit_organization: Mapped[list[ForProfitOrganization]] = relationship(
        "ForProfitOrganization",
        primaryjoin="Organization.organization_id == ForProfitOrganization.organization_id",
        back_populates="organization",
    )

    government_organization: Mapped[list[GovernmentOrganization]] = relationship(
        "GovernmentOrganization",
        primaryjoin="Organization.organization_id == GovernmentOrganization.organization_id",
        back_populates="organization",
    )

    not_for_profit_organization: Mapped[list[NotForProfitOrganization]] = relationship(
        "NotForProfitOrganization",
        primaryjoin="Organization.organization_id == NotForProfitOrganization.organization_id",
        back_populates="organization",
    )

    def __repr__(self) -> str:
        return (
            f"<Organization(party_id='{self.party_id!s}', "
            f"organization_type_code='{self.organization_type_code!s}', "
            f"organization_name='{self.organization_name!s}', "
            f"alternate_name='{self.alternate_name!s}', "
            f"acronym_name='{self.acronym_name!s}', "
            f"industry_type_code='{self.industry_type_code!s}', "
            f"industry_code='{self.industry_code!s}', "
            f"dun_and_bradstreet_id='{self.dun_and_bradstreet_id!s}', "
            f"organization_description='{self.organization_description!s}', "
            ")>"
        )


class HouseholdPerson(Base):
    __tablename__ = "household_person"
    household_person_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    household_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("household.household_id"))

    person_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("person.person_id"))

    household: Mapped[Household | None] = relationship(
        "Household",
        primaryjoin="HouseholdPerson.household_id == Household.household_id",
        back_populates="household_person",
    )

    person: Mapped[Person | None] = relationship(
        "Person",
        primaryjoin="HouseholdPerson.person_id == Person.person_id",
        back_populates="household_person",
    )

    def __repr__(self) -> str:
        return (
            f"<HouseholdPerson(household_id='{self.household_id!s}', "
            f"person_id='{self.person_id!s}', "
            ")>"
        )


class HouseholdPersonRole(Base):
    __tablename__ = "household_person_role"

    household_person_role_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    household_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("household.household_id"))

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    begin_date: Mapped[date | None] = mapped_column(Date)

    person_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("person.person_id"))

    end_date: Mapped[date | None] = mapped_column(Date)

    household: Mapped[Household | None] = relationship(
        "Household",
        primaryjoin="HouseholdPersonRole.household_id == Household.household_id",
        back_populates="household_person_role",
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="HouseholdPersonRole.party_role_code == PartyRole.party_role_code",
        back_populates="household_person_role",
    )

    person: Mapped[Person | None] = relationship(
        "Person",
        primaryjoin="HouseholdPersonRole.person_id == Person.person_id",
        back_populates="household_person_role",
    )

    def __repr__(self) -> str:
        return (
            f"<HouseholdPersonRole(household_id='{self.household_id!s}', "
            f"party_role_code='{self.party_role_code!s}', "
            f"begin_date='{self.begin_date!s}', "
            f"person_id='{self.person_id!s}', "
            f"end_date='{self.end_date!s}', "
            ")>"
        )


class Household(Base):
    __tablename__ = "household"

    household_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    grouping_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("grouping.grouping_id"))

    household_person: Mapped[list[HouseholdPerson]] = relationship(
        "HouseholdPerson",
        primaryjoin="Household.household_id == HouseholdPerson.household_id",
        back_populates="household",
    )

    grouping: Mapped[Grouping | None] = relationship(
        "Grouping",
        primaryjoin="Household.grouping_id == Grouping.grouping_id",
        back_populates="household",
    )

    household_person_role: Mapped[list[HouseholdPersonRole]] = relationship(
        "HouseholdPersonRole",
        primaryjoin="Household.household_id == HouseholdPersonRole.household_id",
        back_populates="household",
    )

    household_content: Mapped[list[HouseholdContent]] = relationship(
        "HouseholdContent",
        primaryjoin="Household.household_id == HouseholdContent.household_id",
        back_populates="household",
    )

    def __repr__(self) -> str:
        return f"<Household(grouping_id='{self.grouping_id!s}', )>"


class StaffWorkAssignment(Base):
    __tablename__ = "staff_work_assignment"

    staff_work_assignment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    person_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("person.person_id"))

    organization_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("organization.organization_id")
    )

    grouping_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("grouping.grouping_id"))

    begin_date: Mapped[date | None] = mapped_column(Date)
    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )
    end_date: Mapped[date | None] = mapped_column(Date)

    person: Mapped[Person | None] = relationship(
        "Person",
        primaryjoin="StaffWorkAssignment.person_id == Person.person_id",
        back_populates="staff_work_assignment",
    )

    organization: Mapped[Organization | None] = relationship(
        "Organization",
        primaryjoin="StaffWorkAssignment.organization_id == Organization.organization_id",
        back_populates="staff_work_assignment",
    )

    grouping: Mapped[Grouping | None] = relationship(
        "Grouping",
        primaryjoin="StaffWorkAssignment.grouping_id == Grouping.grouping_id",
        back_populates="staff_work_assignment",
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="StaffWorkAssignment.party_role_code == PartyRole.party_role_code",
        back_populates="staff_work_assignment",
    )

    def __repr__(self) -> str:
        return (
            f"<StaffWorkAssignment(person_id='{self.person_id!s}', "
            f"organization_id='{self.organization_id!s}', "
            f"grouping_id='{self.grouping_id!s}', "
            f"begin_date='{self.begin_date!s}', "
            f"party_role_code='{self.party_role_code!s}', "
            f"end_date='{self.end_date!s}', "
            ")>"
        )


class Grouping(Base):
    __tablename__ = "grouping"

    grouping_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    grouping_name: Mapped[str | None] = mapped_column(String)

    staff_work_assignment: Mapped[list[StaffWorkAssignment]] = relationship(
        "StaffWorkAssignment",
        primaryjoin="Grouping.grouping_id == StaffWorkAssignment.grouping_id",
        back_populates="grouping",
    )

    party: Mapped[Party | None] = relationship(
        "Party", primaryjoin="Grouping.party_id == Party.party_id", back_populates="grouping"
    )

    household: Mapped[list[Household]] = relationship(
        "Household",
        primaryjoin="Grouping.grouping_id == Household.grouping_id",
        back_populates="grouping",
    )

    professional_group: Mapped[list[ProfessionalGroup]] = relationship(
        "ProfessionalGroup",
        primaryjoin="Grouping.grouping_id == ProfessionalGroup.grouping_id",
        back_populates="grouping",
    )

    project: Mapped[list[Project]] = relationship(
        "Project",
        primaryjoin="Grouping.grouping_id == Project.grouping_id",
        back_populates="grouping",
    )

    team: Mapped[list[Team]] = relationship(
        "Team", primaryjoin="Grouping.grouping_id == Team.grouping_id", back_populates="grouping"
    )

    def __repr__(self) -> str:
        return f"<Grouping(party_id='{self.party_id!s}', grouping_name='{self.grouping_name!s}', )>"


class PartyRole(Base):
    __tablename__ = "party_role"

    party_role_code: Mapped[str] = mapped_column(String, primary_key=True)

    party_role_name: Mapped[str | None] = mapped_column(String)

    party_role_description: Mapped[str | None] = mapped_column(String)

    staff_work_assignment: Mapped[list[StaffWorkAssignment]] = relationship(
        "StaffWorkAssignment",
        primaryjoin="PartyRole.party_role_code == StaffWorkAssignment.party_role_code",
        back_populates="party_role",
    )

    party_relationship_role: Mapped[list[PartyRelationshipRole]] = relationship(
        "PartyRelationshipRole",
        primaryjoin="PartyRole.party_role_code == PartyRelationshipRole.party_role_code",
        back_populates="party_role",
    )

    insurable_object_party_role: Mapped[list[InsurableObjectPartyRole]] = relationship(
        "InsurableObjectPartyRole",
        primaryjoin="PartyRole.party_role_code == InsurableObjectPartyRole.party_role_code",
        back_populates="party_role",
    )

    claim_party_role: Mapped[list[ClaimPartyRole]] = relationship(
        "ClaimPartyRole",
        primaryjoin="PartyRole.party_role_code == ClaimPartyRole.party_role_code",
        back_populates="party_role",
    )

    agreement_party_role: Mapped[list[AgreementPartyRole]] = relationship(
        "AgreementPartyRole",
        primaryjoin="PartyRole.party_role_code == AgreementPartyRole.party_role_code",
        back_populates="party_role",
    )

    household_person_role: Mapped[list[HouseholdPersonRole]] = relationship(
        "HouseholdPersonRole",
        primaryjoin="PartyRole.party_role_code == HouseholdPersonRole.party_role_code",
        back_populates="party_role",
    )

    account_party_role: Mapped[list[AccountPartyRole]] = relationship(
        "AccountPartyRole",
        primaryjoin="PartyRole.party_role_code == AccountPartyRole.party_role_code",
        back_populates="party_role",
    )

    provider: Mapped[list[Provider]] = relationship(
        "Provider",
        primaryjoin="PartyRole.party_role_code == Provider.party_role_code",
        back_populates="party_role",
    )

    arbitration_party_role: Mapped[list[ArbitrationPartyRole]] = relationship(
        "ArbitrationPartyRole",
        primaryjoin="PartyRole.party_role_code == ArbitrationPartyRole.party_role_code",
        back_populates="party_role",
    )

    litigation_party_role: Mapped[list[LitigationPartyRole]] = relationship(
        "LitigationPartyRole",
        primaryjoin="PartyRole.party_role_code == LitigationPartyRole.party_role_code",
        back_populates="party_role",
    )

    assessment_party_role: Mapped[list[AssessmentPartyRole]] = relationship(
        "AssessmentPartyRole",
        primaryjoin="PartyRole.party_role_code == AssessmentPartyRole.party_role_code",
        back_populates="party_role",
    )

    claim_role: Mapped[list[ClaimRole]] = relationship(
        "ClaimRole",
        primaryjoin="PartyRole.party_role_code == ClaimRole.party_role_code",
        back_populates="party_role",
    )

    adjuster: Mapped[list[Adjuster]] = relationship(
        "Adjuster",
        primaryjoin="PartyRole.party_role_code == Adjuster.party_role_code",
        back_populates="party_role",
    )

    staffing_organization: Mapped[list[StaffingOrganization]] = relationship(
        "StaffingOrganization",
        primaryjoin="PartyRole.party_role_code == StaffingOrganization.party_role_code",
        back_populates="party_role",
    )

    staff: Mapped[list[Staff]] = relationship(
        "Staff",
        primaryjoin="PartyRole.party_role_code == Staff.party_role_code",
        back_populates="party_role",
    )

    staff_role: Mapped[list[StaffRole]] = relationship(
        "StaffRole",
        primaryjoin="PartyRole.party_role_code == StaffRole.party_role_code",
        back_populates="party_role",
    )

    def __repr__(self) -> str:
        return (
            f"<PartyRole(party_role_name='{self.party_role_name!s}', "
            f"party_role_description='{self.party_role_description!s}', "
            ")>"
        )


class Party(Base):
    __tablename__ = "party"

    party_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_name: Mapped[str | None] = mapped_column(String)

    party_type_code: Mapped[str | None] = mapped_column(String)

    begin_date: Mapped[date | None] = mapped_column(Date)

    end_date: Mapped[date | None] = mapped_column(Date)

    person: Mapped[list[Person]] = relationship(
        "Person", primaryjoin="Party.party_id == Person.party_id", back_populates="party"
    )

    grouping: Mapped[list[Grouping]] = relationship(
        "Grouping", primaryjoin="Party.party_id == Grouping.party_id", back_populates="party"
    )

    organization: Mapped[list[Organization]] = relationship(
        "Organization",
        primaryjoin="Party.party_id == Organization.party_id",
        back_populates="party",
    )

    party_relationship: Mapped[list[PartyRelationship]] = relationship(
        "PartyRelationship",
        primaryjoin="Party.party_id == PartyRelationship.party_id",
        back_populates="party",
    )

    related_party_relationship: Mapped[list[PartyRelationship]] = relationship(
        "PartyRelationship",
        primaryjoin="Party.party_id == PartyRelationship.related_party_id",
        back_populates="related_party",
    )

    legal_jurisdiction_party_identity: Mapped[list[LegalJurisdictionPartyIdentity]] = relationship(
        "LegalJurisdictionPartyIdentity",
        primaryjoin="Party.party_id == LegalJurisdictionPartyIdentity.party_id",
        back_populates="party",
    )

    party_communication: Mapped[list[PartyCommunication]] = relationship(
        "PartyCommunication",
        primaryjoin="Party.party_id == PartyCommunication.party_id",
        back_populates="party",
    )

    insurable_object_party_role: Mapped[list[InsurableObjectPartyRole]] = relationship(
        "InsurableObjectPartyRole",
        primaryjoin="Party.party_id == InsurableObjectPartyRole.party_id",
        back_populates="party",
    )

    party_preference: Mapped[list[PartyPreference]] = relationship(
        "PartyPreference",
        primaryjoin="Party.party_id == PartyPreference.party_id",
        back_populates="party",
    )

    agreement_party_role: Mapped[list[AgreementPartyRole]] = relationship(
        "AgreementPartyRole",
        primaryjoin="Party.party_id == AgreementPartyRole.party_id",
        back_populates="party",
    )

    account_party_role: Mapped[list[AccountPartyRole]] = relationship(
        "AccountPartyRole",
        primaryjoin="Party.party_id == AccountPartyRole.party_id",
        back_populates="party",
    )

    arbitration_party_role: Mapped[list[ArbitrationPartyRole]] = relationship(
        "ArbitrationPartyRole",
        primaryjoin="Party.party_id == ArbitrationPartyRole.party_id",
        back_populates="party",
    )

    litigation_party_role: Mapped[list[LitigationPartyRole]] = relationship(
        "LitigationPartyRole",
        primaryjoin="Party.party_id == LitigationPartyRole.party_id",
        back_populates="party",
    )

    assessment_party_role: Mapped[list[AssessmentPartyRole]] = relationship(
        "AssessmentPartyRole",
        primaryjoin="Party.party_id == AssessmentPartyRole.party_id",
        back_populates="party",
    )

    party_assessment: Mapped[list[PartyAssessment]] = relationship(
        "PartyAssessment",
        primaryjoin="Party.party_id == PartyAssessment.party_id",
        back_populates="party",
    )

    claim_party_role: Mapped[list[ClaimPartyRole]] = relationship(
        "ClaimPartyRole",
        primaryjoin="Party.party_id == ClaimPartyRole.party_id",
        back_populates="party",
    )

    def __repr__(self) -> str:
        return (
            f"<Party(party_name='{self.party_name!s}', "
            f"party_type_code='{self.party_type_code!s}', "
            f"begin_date='{self.begin_date!s}', "
            f"end_date='{self.end_date!s}', "
            ")>"
        )


class PartyRelationship(Base):
    __tablename__ = "party_relationship"

    party_relationship_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    related_party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    relationship_type_code: Mapped[str | None] = mapped_column(String)

    begin_date: Mapped[date | None] = mapped_column(Date)

    end_date: Mapped[date | None] = mapped_column(Date)

    party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="PartyRelationship.party_id == Party.party_id",
        back_populates="party_relationship",
    )

    related_party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="PartyRelationship.related_party_id == Party.party_id",
        back_populates="related_party_relationship",
    )

    party_relationship_role: Mapped[list[PartyRelationshipRole]] = relationship(
        "PartyRelationshipRole",
        primaryjoin="PartyRelationship.party_id == PartyRelationshipRole.party_id",
        back_populates="party_relationship",
        viewonly=True,
    )

    related_party_relationship_role: Mapped[list[PartyRelationshipRole]] = relationship(
        "PartyRelationshipRole",
        primaryjoin="PartyRelationship.related_party_id == PartyRelationshipRole.related_party_id",
        back_populates="related_party_relationship",
        viewonly=True,
    )

    party_relationship_role_type_code: Mapped[list[PartyRelationshipRole]] = relationship(
        "PartyRelationshipRole",
        primaryjoin="PartyRelationship.relationship_type_code == PartyRelationshipRole.relationship_type_code",
        back_populates="party_relationship_type_code",
        viewonly=True,
    )

    party_relationship_role_begin_date: Mapped[list[PartyRelationshipRole]] = relationship(
        "PartyRelationshipRole",
        primaryjoin="PartyRelationship.begin_date == PartyRelationshipRole.relationship_begin_date",
        back_populates="party_relationship_begin_date",
        viewonly=True,
    )

    def __repr__(self) -> str:
        return (
            f"<PartyRelationship(party_id='{self.party_id!s}', "
            f"relationship_type_code='{self.relationship_type_code!s}', "
            f"begin_date='{self.begin_date!s}', "
            f"end_date='{self.end_date!s}', "
            ")>"
        )


class PartyRelationshipRole(Base):
    __tablename__ = "party_relationship_role"

    party_relationship_role_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party_relationship.party_id"))

    related_party_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("party_relationship.related_party_id")
    )

    relationship_type_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_relationship.relationship_type_code")
    )

    relationship_begin_date: Mapped[date | None] = mapped_column(
        Date, ForeignKey("party_relationship.begin_date")
    )

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    role_begin_date: Mapped[date | None] = mapped_column(Date)

    party_relationship: Mapped[list[PartyRelationship]] = relationship(
        "PartyRelationship",
        primaryjoin="PartyRelationshipRole.party_id == PartyRelationship.party_id",
        back_populates="party_relationship_role",
        viewonly=True,
        uselist=True,
    )

    related_party_relationship: Mapped[list[PartyRelationship]] = relationship(
        "PartyRelationship",
        primaryjoin="PartyRelationshipRole.related_party_id == PartyRelationship.related_party_id",
        back_populates="related_party_relationship_role",
        viewonly=True,
        uselist=True,
    )

    party_relationship_type_code: Mapped[list[PartyRelationship]] = relationship(
        "PartyRelationship",
        primaryjoin="PartyRelationshipRole.relationship_type_code == PartyRelationship.relationship_type_code",
        back_populates="party_relationship_role_type_code",
        viewonly=True,
        uselist=True,
    )

    party_relationship_begin_date: Mapped[list[PartyRelationship]] = relationship(
        "PartyRelationship",
        primaryjoin="PartyRelationshipRole.relationship_begin_date == PartyRelationship.begin_date",
        back_populates="party_relationship_role_begin_date",
        viewonly=True,
        uselist=True,
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="PartyRelationshipRole.party_role_code == PartyRole.party_role_code",
        back_populates="party_relationship_role",
    )

    def __repr__(self) -> str:
        return (
            f"<PartyRelationshipRole(party_id='{self.party_id!s}', "
            f"related_party_id='{self.related_party_id!s}', "
            f"relationship_type_code='{self.relationship_type_code!s}', "
            f"relationship_begin_date='{self.relationship_begin_date!s}', "
            f"party_role_code='{self.party_role_code!s}', "
            f"role_begin_date='{self.role_begin_date!s}', "
            ")>"
        )


class LegalJurisdictionPartyIdentity(Base):
    __tablename__ = "legal_jurisdiction_party_identity"

    legal_jurisdiction_party_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    legal_jurisdiction_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("legal_jurisdiction.legal_jurisdiction_id")
    )

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    legal_identity_type_code: Mapped[str | None] = mapped_column(String)
    legal_classification_code: Mapped[str | None] = mapped_column(String)

    party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="LegalJurisdictionPartyIdentity.party_id == Party.party_id",
        back_populates="legal_jurisdiction_party_identity",
    )

    legal_jurisdiction: Mapped[LegalJurisdiction | None] = relationship(
        "LegalJurisdiction",
        primaryjoin="LegalJurisdictionPartyIdentity.legal_jurisdiction_id == LegalJurisdiction.legal_jurisdiction_id",
        back_populates="legal_jurisdiction_party_identity",
    )

    def __repr__(self) -> str:
        return (
            "<LegalJurisdictionPartyIdentity("
            f"legal_jurisdiction_id='{self.legal_jurisdiction_id!s}', "
            f"party_id='{self.party_id!s}', "
            f"legal_identity_type_code='{self.legal_identity_type_code!s}', "
            f"legal_classification_code='{self.legal_classification_code!s}', "
            ")>"
        )


class LegalJurisdiction(Base):
    __tablename__ = "legal_jurisdiction"

    legal_jurisdiction_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    legal_jurisdiction_name: Mapped[str | None] = mapped_column(String)
    legal_jurisdiction_description: Mapped[str | None] = mapped_column(String)
    rules_preference_description: Mapped[str | None] = mapped_column(String)

    legal_jurisdiction_party_identity: Mapped[list[LegalJurisdictionPartyIdentity]] = relationship(
        "LegalJurisdictionPartyIdentity",
        primaryjoin="LegalJurisdiction.legal_jurisdiction_id == LegalJurisdictionPartyIdentity.legal_jurisdiction_id",
        back_populates="legal_jurisdiction",
    )

    def __repr__(self) -> str:
        return (
            f"<LegalJurisdiction(legal_jurisdiction_name='{self.legal_jurisdiction_name!s}', "
            f"legal_jurisdiction_description='{self.legal_jurisdiction_description!s}', "
            f"rules_preference_description='{self.rules_preference_description!s}', "
            ")>"
        )


class PartyCommunication(Base):
    __tablename__ = "party_communication"

    party_communication_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    communication_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("communication_identity.communication_id")
    )

    party_locality_code: Mapped[int | None] = mapped_column(Integer)

    begin_date: Mapped[date | None] = mapped_column(Date)

    end_date: Mapped[date | None] = mapped_column(Date)

    preference_sequence_number: Mapped[int | None] = mapped_column(Integer)

    preference_day_and_time_group_code: Mapped[int | None] = mapped_column(Integer)

    party_routing_description: Mapped[str | None] = mapped_column(String)

    party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="PartyCommunication.party_id == Party.party_id",
        back_populates="party_communication",
    )

    communication: Mapped[CommunicationIdentity | None] = relationship(
        "CommunicationIdentity",
        primaryjoin="PartyCommunication.communication_id == CommunicationIdentity.communication_id",
        back_populates="party_communication",
    )

    def __repr__(self) -> str:
        return (
            f"<PartyCommunication(party_id='{self.party_id!s}', "
            f"communication_id='{self.communication_id!s}', "
            f"party_locality_code='{self.party_locality_code!s}', "
            f"begin_date='{self.begin_date!s}', "
            f"end_date='{self.end_date!s}', "
            f"preference_sequence_number='{self.preference_sequence_number!s}', "
            f"preference_day_and_time_group_code='{self.preference_day_and_time_group_code!s}', "
            f"party_routing_description='{self.party_routing_description!s}', "
            ")>"
        )


class CommunicationIdentity(Base):
    __tablename__ = "communication_identity"

    communication_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    communication_type_code: Mapped[str | None] = mapped_column(String)
    communication_value: Mapped[str | None] = mapped_column(String)
    communication_qualifier_value: Mapped[str | None] = mapped_column(String)

    geographic_location_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("geographic_location.geographic_location_id")
    )

    party_communication: Mapped[list[PartyCommunication]] = relationship(
        "PartyCommunication",
        primaryjoin="CommunicationIdentity.communication_id == PartyCommunication.communication_id",
        back_populates="communication",
    )
    geographic_location: Mapped[GeographicLocation | None] = relationship(
        "GeographicLocation",
        primaryjoin="CommunicationIdentity.geographic_location_id == GeographicLocation.geographic_location_id",
        back_populates="communication_identity",
    )

    def __repr__(self) -> str:
        return (
            f"<CommunicationIdentity(communication_type_code='{self.communication_type_code!s}', "
            f"communication_value='{self.communication_value!s}', "
            f"communication_qualifier_value='{self.communication_qualifier_value!s}', "
            f"geographic_location_id='{self.geographic_location_id!s}', "
            ")>"
        )


class GeographicLocation(Base):
    __tablename__ = "geographic_location"

    geographic_location_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    geographic_location_type_code: Mapped[str | None] = mapped_column(String)

    location_code: Mapped[str | None] = mapped_column(String)

    location_name: Mapped[str | None] = mapped_column(String)

    location_number: Mapped[str | None] = mapped_column(String)

    state_code: Mapped[str | None] = mapped_column(String, ForeignKey("state.state_code"))

    parent_geographic_location_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("geographic_location.geographic_location_id")
    )

    location_address_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("location_address.location_address_id")
    )

    physical_location_identifier: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("physical_location.physical_location_id")
    )

    geographic_location_parent: Mapped[GeographicLocation | None] = relationship(
        "GeographicLocation",
        primaryjoin="GeographicLocation.parent_geographic_location_id == GeographicLocation.geographic_location_id",
        back_populates="geographic_location_parent_u",
        remote_side=[geographic_location_id],
    )

    geographic_location_parent_u: Mapped[list[GeographicLocation]] = relationship(
        "GeographicLocation",
        primaryjoin="GeographicLocation.geographic_location_id == GeographicLocation.parent_geographic_location_id",
        back_populates="geographic_location_parent",
    )

    communication_identity: Mapped[list[CommunicationIdentity]] = relationship(
        "CommunicationIdentity",
        primaryjoin="GeographicLocation.geographic_location_id == CommunicationIdentity.geographic_location_id",
        back_populates="geographic_location",
    )

    insurable_object: Mapped[list[InsurableObject]] = relationship(
        "InsurableObject",
        primaryjoin="GeographicLocation.geographic_location_id == InsurableObject.geographic_location_id",
        back_populates="geographic_location",
    )

    policy: Mapped[list[Policy]] = relationship(
        "Policy",
        primaryjoin="GeographicLocation.geographic_location_id == Policy.geographic_location_id",
        back_populates="geographic_location",
    )

    policy_amount: Mapped[list[PolicyAmount]] = relationship(
        "PolicyAmount",
        primaryjoin="GeographicLocation.geographic_location_id == PolicyAmount.geographic_location_id",
        back_populates="geographic_location",
    )

    location_address: Mapped[LocationAddress | None] = relationship(
        "LocationAddress",
        primaryjoin="GeographicLocation.location_address_id == LocationAddress.location_address_id",
        back_populates="geographic_location",
    )

    physical_location: Mapped[PhysicalLocation | None] = relationship(
        "PhysicalLocation",
        primaryjoin="GeographicLocation.physical_location_identifier == PhysicalLocation.physical_location_id",
        back_populates="geographic_location",
    )

    occurrence: Mapped[list[Occurrence]] = relationship(
        "Occurrence",
        primaryjoin="GeographicLocation.geographic_location_id == Occurrence.geographic_location_id",
        back_populates="geographic_location",
    )

    rating_territory_geographic_location: Mapped[list[RatingTerritoryGeographicLocation]] = (
        relationship(
            "RatingTerritoryGeographicLocation",
            primaryjoin="GeographicLocation.geographic_location_id == RatingTerritoryGeographicLocation.geographic_location_id",
            back_populates="geographic_location",
        )
    )

    state: Mapped[State | None] = relationship(
        "State",
        primaryjoin="GeographicLocation.state_code == State.state_code",
        back_populates="geographic_location",
    )

    company_jurisdiction: Mapped[list[CompanyJurisdiction]] = relationship(
        "CompanyJurisdiction",
        primaryjoin="GeographicLocation.geographic_location_id == CompanyJurisdiction.geographic_location_id",
        back_populates="geographic_location",
    )

    def __repr__(self) -> str:
        return (
            "<GeographicLocation("
            f"geographic_location_type_code='{self.geographic_location_type_code!s}', "
            f"location_code='{self.location_code!s}', "
            f"location_name='{self.location_name!s}', "
            f"location_number='{self.location_number!s}', "
            f"state_code='{self.state_code!s}', "
            f"parent_geographic_location_id='{self.parent_geographic_location_id!s}', "
            f"location_address_id='{self.location_address_id!s}', "
            f"physical_location_identifier='{self.physical_location_identifier!s}', "
            ")>"
        )


class InsurableObject(Base):
    __tablename__ = "insurable_object"

    insurable_object_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    insurable_object_type_code: Mapped[int | None] = mapped_column(Integer)

    geographic_location_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("geographic_location.geographic_location_id")
    )

    geographic_location: Mapped[GeographicLocation | None] = relationship(
        "GeographicLocation",
        primaryjoin="InsurableObject.geographic_location_id == GeographicLocation.geographic_location_id",
        back_populates="insurable_object",
    )

    claim: Mapped[list[Claim]] = relationship(
        "Claim",
        primaryjoin="InsurableObject.insurable_object_id == Claim.insurable_object_id",
        back_populates="insurable_object",
    )

    insurable_object_party_role: Mapped[list[InsurableObjectPartyRole]] = relationship(
        "InsurableObjectPartyRole",
        primaryjoin="InsurableObject.insurable_object_id == InsurableObjectPartyRole.insurable_object_id",
        back_populates="insurable_object",
    )

    policy_coverage_detail: Mapped[list[PolicyCoverageDetail]] = relationship(
        "PolicyCoverageDetail",
        primaryjoin="InsurableObject.insurable_object_id == PolicyCoverageDetail.insurable_object_id",
        back_populates="insurable_object",
    )

    policy_amount: Mapped[list[PolicyAmount]] = relationship(
        "PolicyAmount",
        primaryjoin="InsurableObject.insurable_object_id == PolicyAmount.insurable_object_id",
        back_populates="insurable_object",
    )

    object_assessment: Mapped[list[ObjectAssessment]] = relationship(
        "ObjectAssessment",
        primaryjoin="InsurableObject.insurable_object_id == ObjectAssessment.insurable_object_id",
        back_populates="insurable_object",
    )

    vehicle: Mapped[list[Vehicle]] = relationship(
        "Vehicle",
        primaryjoin="InsurableObject.insurable_object_id == Vehicle.insurable_object_id",
        back_populates="insurable_object",
    )

    manufactured_object: Mapped[list[ManufacturedObject]] = relationship(
        "ManufacturedObject",
        primaryjoin="InsurableObject.insurable_object_id == ManufacturedObject.insurable_object_id",
        back_populates="insurable_object",
    )

    farm_equipment: Mapped[list[FarmEquipment]] = relationship(
        "FarmEquipment",
        primaryjoin="InsurableObject.insurable_object_id == FarmEquipment.insurable_object_id",
        back_populates="insurable_object",
    )

    body_object: Mapped[list[BodyObject]] = relationship(
        "BodyObject",
        primaryjoin="InsurableObject.insurable_object_id == BodyObject.insurable_object_id",
        back_populates="insurable_object",
    )

    workers_comp_class: Mapped[list[WorkersCompClass]] = relationship(
        "WorkersCompClass",
        primaryjoin="InsurableObject.insurable_object_id == WorkersCompClass.insurable_object_id",
        back_populates="insurable_object",
    )

    structure: Mapped[list[Structure]] = relationship(
        "Structure",
        primaryjoin="InsurableObject.insurable_object_id == Structure.insurable_object_id",
        back_populates="insurable_object",
    )

    transportation_class: Mapped[list[TransportationClass]] = relationship(
        "TransportationClass",
        primaryjoin="InsurableObject.insurable_object_id == TransportationClass.insurable_object_id",
        back_populates="insurable_object",
    )

    def __repr__(self) -> str:
        return (
            f"<InsurableObject(insurable_object_type_code='{self.insurable_object_type_code!s}', "
            f"geographic_location_id='{self.geographic_location_id!s}', "
            ")>"
        )


class Claim(Base):
    __tablename__ = "claim"

    claim_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    occurrence_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("occurrence.occurrence_id")
    )

    catastrophe_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("catastrophe.catastrophe_id")
    )

    insurable_object_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("insurable_object.insurable_object_id")
    )

    company_claim_number: Mapped[int | None] = mapped_column(Integer)

    company_subclaim_number: Mapped[int | None] = mapped_column(Integer)

    claim_description: Mapped[str | None] = mapped_column(String)

    claim_open_date: Mapped[date | None] = mapped_column(Date)

    claim_close_date: Mapped[date | None] = mapped_column(Date)

    claim_reopen_date: Mapped[date | None] = mapped_column(Date)

    claim_status_code: Mapped[str | None] = mapped_column(String)

    claim_reported_date: Mapped[date | None] = mapped_column(Date)

    claims_made_date: Mapped[date | None] = mapped_column(Date)

    entry_in_to_claims_made_program_date: Mapped[date | None] = mapped_column(Date)

    insurable_object: Mapped[InsurableObject | None] = relationship(
        "InsurableObject",
        primaryjoin="Claim.insurable_object_id == InsurableObject.insurable_object_id",
        back_populates="claim",
    )

    occurrence: Mapped[Occurrence | None] = relationship(
        "Occurrence",
        primaryjoin="Claim.occurrence_id == Occurrence.occurrence_id",
        back_populates="claim",
    )

    catastrophe: Mapped[Catastrophe | None] = relationship(
        "Catastrophe",
        primaryjoin="Claim.catastrophe_id == Catastrophe.catastrophe_id",
        back_populates="claim",
    )

    claim_coverage: Mapped[list[ClaimCoverage]] = relationship(
        "ClaimCoverage",
        primaryjoin="Claim.claim_id == ClaimCoverage.claim_id",
        back_populates="claim",
    )

    claim_amount: Mapped[list[ClaimAmount]] = relationship(
        "ClaimAmount", primaryjoin="Claim.claim_id == ClaimAmount.claim_id", back_populates="claim"
    )

    claim_folder: Mapped[list[ClaimFolder]] = relationship(
        "ClaimFolder", primaryjoin="Claim.claim_id == ClaimFolder.claim_id", back_populates="claim"
    )

    arbitration_party_role: Mapped[list[ArbitrationPartyRole]] = relationship(
        "ArbitrationPartyRole",
        primaryjoin="Claim.claim_id == ArbitrationPartyRole.claim_id",
        back_populates="claim",
    )

    claim_litigation: Mapped[list[ClaimLitigation]] = relationship(
        "ClaimLitigation",
        primaryjoin="Claim.claim_id == ClaimLitigation.claim_id",
        back_populates="claim",
    )

    claim_arbitration: Mapped[list[ClaimArbitration]] = relationship(
        "ClaimArbitration",
        primaryjoin="Claim.claim_id == ClaimArbitration.claim_id",
        back_populates="claim",
    )

    litigation_party_role: Mapped[list[LitigationPartyRole]] = relationship(
        "LitigationPartyRole",
        primaryjoin="Claim.claim_id == LitigationPartyRole.claim_id",
        back_populates="claim",
    )

    claim_assessment: Mapped[list[ClaimAssessment]] = relationship(
        "ClaimAssessment",
        primaryjoin="Claim.claim_id == ClaimAssessment.claim_id",
        back_populates="claim",
    )

    def __repr__(self) -> str:
        return (
            f"<Claim(occurrence_id='{self.occurrence_id!s}', "
            f"catastrophe_id='{self.catastrophe_id!s}', "
            f"insurable_object_id='{self.insurable_object_id!s}', "
            f"company_claim_number='{self.company_claim_number!s}', "
            f"company_subclaim_number='{self.company_subclaim_number!s}', "
            f"claim_description='{self.claim_description!s}', "
            f"claim_open_date='{self.claim_open_date!s}', "
            f"claim_close_date='{self.claim_close_date!s}', "
            f"claim_reopen_date='{self.claim_reopen_date!s}', "
            f"claim_status_code='{self.claim_status_code!s}', "
            f"claim_reported_date='{self.claim_reported_date!s}', "
            f"claims_made_date='{self.claims_made_date!s}', "
            f"entry_in_to_claims_made_program_date='{self.entry_in_to_claims_made_program_date!s}', "
            ")>"
        )


class InsurableObjectPartyRole(Base):
    __tablename__ = "insurable_object_party_role"

    insurable_object_party_role_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    insurable_object_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("insurable_object.insurable_object_id")
    )

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    effective_date: Mapped[date | None] = mapped_column(Date)

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    expiration_date: Mapped[date | None] = mapped_column(Date)

    insurable_object: Mapped[InsurableObject | None] = relationship(
        "InsurableObject",
        primaryjoin="InsurableObjectPartyRole.insurable_object_id == InsurableObject.insurable_object_id",
        back_populates="insurable_object_party_role",
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="InsurableObjectPartyRole.party_role_code == PartyRole.party_role_code",
        back_populates="insurable_object_party_role",
    )

    party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="InsurableObjectPartyRole.party_id == Party.party_id",
        back_populates="insurable_object_party_role",
    )

    def __repr__(self) -> str:
        return (
            f"<InsurableObjectPartyRole(insurable_object_id='{self.insurable_object_id!s}', "
            f"party_role_code='{self.party_role_code!s}', "
            f"effective_date='{self.effective_date!s}', "
            f"party_id='{self.party_id!s}', "
            f"expiration_date='{self.expiration_date!s}', "
            ")>"
        )


class ClaimPartyRole(Base):
    __tablename__ = "claim_party_role"

    claim_party_role_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    begin_date: Mapped[date | None] = mapped_column(Date)

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    end_date: Mapped[date | None] = mapped_column(Date)

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="ClaimPartyRole.party_role_code == PartyRole.party_role_code",
        back_populates="claim_party_role",
    )

    party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="ClaimPartyRole.party_id == Party.party_id",
        back_populates="claim_party_role",
    )

    def __repr__(self) -> str:
        return (
            f"<ClaimPartyRole(party_role_code='{self.party_role_code!s}', "
            f"begin_date='{self.begin_date!s}', "
            f"party_id='{self.party_id!s}', "
            f"end_date='{self.end_date!s}', "
            ")>"
        )


class PartyPreference(Base):
    __tablename__ = "party_preference"

    party_id: Mapped[int] = mapped_column(Integer, ForeignKey("party.party_id"), primary_key=True)

    preferred_language_code: Mapped[int | None] = mapped_column(Integer)

    party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="PartyPreference.party_id == Party.party_id",
        back_populates="party_preference",
    )

    def __repr__(self) -> str:
        return f"<PartyPreference(preferred_language_code='{self.preferred_language_code!s}', )>"


class Agreement(Base):
    __tablename__ = "agreement"

    agreement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_type_code: Mapped[int | None] = mapped_column(Integer)

    agreement_name: Mapped[str | None] = mapped_column(String)

    agreement_original_inception_date: Mapped[date | None] = mapped_column(Date)

    product_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("product.product_id"))

    agreement_party_role: Mapped[list[AgreementPartyRole]] = relationship(
        "AgreementPartyRole",
        primaryjoin="Agreement.agreement_id == AgreementPartyRole.agreement_id",
        back_populates="agreement",
    )

    account_agreement: Mapped[list[AccountAgreement]] = relationship(
        "AccountAgreement",
        primaryjoin="Agreement.agreement_id == AccountAgreement.agreement_id",
        back_populates="agreement",
    )

    policy: Mapped[list[Policy]] = relationship(
        "Policy",
        primaryjoin="Agreement.agreement_id == Policy.agreement_id",
        back_populates="agreement",
    )

    agency_contract: Mapped[list[AgencyContract]] = relationship(
        "AgencyContract",
        primaryjoin="Agreement.agreement_id == AgencyContract.agreement_id",
        back_populates="agreement",
    )

    reinsurance_agreement: Mapped[list[ReinsuranceAgreement]] = relationship(
        "ReinsuranceAgreement",
        primaryjoin="Agreement.agreement_id == ReinsuranceAgreement.agreement_id",
        back_populates="agreement",
    )

    commercial_agreement: Mapped[list[CommercialAgreement]] = relationship(
        "CommercialAgreement",
        primaryjoin="Agreement.agreement_id == CommercialAgreement.agreement_id",
        back_populates="agreement",
    )

    brokerage_contract: Mapped[list[BrokerageContract]] = relationship(
        "BrokerageContract",
        primaryjoin="Agreement.agreement_id == BrokerageContract.agreement_id",
        back_populates="agreement",
    )

    financial_account_agreement: Mapped[list[FinancialAccountAgreement]] = relationship(
        "FinancialAccountAgreement",
        primaryjoin="Agreement.agreement_id == FinancialAccountAgreement.agreement_id",
        back_populates="agreement",
    )

    derivative_contract: Mapped[list[DerivativeContract]] = relationship(
        "DerivativeContract",
        primaryjoin="Agreement.agreement_id == DerivativeContract.agreement_id",
        back_populates="agreement",
    )

    intermediary_agreement: Mapped[list[IntermediaryAgreement]] = relationship(
        "IntermediaryAgreement",
        primaryjoin="Agreement.agreement_id == IntermediaryAgreement.agreement_id",
        back_populates="agreement",
    )

    group_agreement: Mapped[list[GroupAgreement]] = relationship(
        "GroupAgreement",
        primaryjoin="Agreement.agreement_id == GroupAgreement.agreement_id",
        back_populates="agreement",
    )

    commutation_agreement: Mapped[list[CommutationAgreement]] = relationship(
        "CommutationAgreement",
        primaryjoin="Agreement.agreement_id == CommutationAgreement.agreement_id",
        back_populates="agreement",
    )

    provider_agreement: Mapped[list[ProviderAgreement]] = relationship(
        "ProviderAgreement",
        primaryjoin="Agreement.agreement_id == ProviderAgreement.agreement_id",
        back_populates="agreement",
    )

    individual_agreement: Mapped[list[IndividualAgreement]] = relationship(
        "IndividualAgreement",
        primaryjoin="Agreement.agreement_id == IndividualAgreement.agreement_id",
        back_populates="agreement",
    )

    auto_repair_shop_contract: Mapped[list[AutoRepairShopContract]] = relationship(
        "AutoRepairShopContract",
        primaryjoin="Agreement.agreement_id == AutoRepairShopContract.agreement_id",
        back_populates="agreement",
    )

    staffing_agreement: Mapped[list[StaffingAgreement]] = relationship(
        "StaffingAgreement",
        primaryjoin="Agreement.agreement_id == StaffingAgreement.agreement_id",
        back_populates="agreement",
    )

    product: Mapped[Product | None] = relationship(
        "Product",
        primaryjoin="Agreement.product_id == Product.product_id",
        back_populates="agreement",
    )

    agreement_assessment: Mapped[list[AgreementAssessment]] = relationship(
        "AgreementAssessment",
        primaryjoin="Agreement.agreement_id == AgreementAssessment.agreement_id",
        back_populates="agreement",
    )

    def __repr__(self) -> str:
        return (
            f"<Agreement(agreement_type_code='{self.agreement_type_code!s}', "
            f"agreement_name='{self.agreement_name!s}', "
            f"agreement_original_inception_date='{self.agreement_original_inception_date!s}', "
            f"product_id='{self.product_id!s}', "
            ")>"
        )


class AgreementPartyRole(Base):
    __tablename__ = "agreement_party_role"

    agreement_party_role_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    effective_date: Mapped[date | None] = mapped_column(Date)

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    expiration_date: Mapped[date | None] = mapped_column(Date)

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="AgreementPartyRole.agreement_id == Agreement.agreement_id",
        back_populates="agreement_party_role",
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="AgreementPartyRole.party_role_code == PartyRole.party_role_code",
        back_populates="agreement_party_role",
    )

    party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="AgreementPartyRole.party_id == Party.party_id",
        back_populates="agreement_party_role",
    )

    def __repr__(self) -> str:
        return (
            f"<AgreementPartyRole(agreement_id='{self.agreement_id!s}', "
            f"party_role_code='{self.party_role_code!s}', "
            f"effective_date='{self.effective_date!s}', "
            f"party_id='{self.party_id!s}', "
            f"expiration_date='{self.expiration_date!s}', "
            ")>"
        )

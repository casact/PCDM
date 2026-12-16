from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pcdm.base import Base

if TYPE_CHECKING:
    from pcdm.account import Policy
    from pcdm.claim import ClaimCoverage
    from pcdm.event import (
        Binding,
        BusinessEvent,
        Cancel,
        ClaimEvent,
        Endorsement,
        LifeEvent,
        NewBusiness,
        PreQualification,
        Quote,
        Reinstatement,
        Renewal,
    )
    from pcdm.money import (
        AssumedPolicyAmount,
        CededPolicyAmount,
        CreditPolicyAmount,
        DebitPolicyAmount,
        DirectPolicyAmount,
        Fee,
        Premium,
        Surcharge,
        Tax,
    )
    from pcdm.party import Agreement, GeographicLocation, InsurableObject
    from pcdm.product import (
        CoverageGroup,
        CoverageLevel,
        CoverageType,
        LineOfBusiness,
        ProductCoverage,
    )


class Product(Base):
    __tablename__ = "product"

    product_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    line_of_business_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("line_of_business.line_of_business_id")
    )

    licensed_product_name: Mapped[str | None] = mapped_column(String)

    product_description: Mapped[str | None] = mapped_column(String)

    agreement: Mapped[list[Agreement]] = relationship(
        "Agreement",
        primaryjoin="Product.product_id == Agreement.product_id",
        back_populates="product",
    )

    line_of_business: Mapped[LineOfBusiness | None] = relationship(
        "LineOfBusiness",
        primaryjoin="Product.line_of_business_id == LineOfBusiness.line_of_business_id",
        back_populates="product",
    )

    product_coverage: Mapped[list[ProductCoverage]] = relationship(
        "ProductCoverage",
        primaryjoin="Product.product_id == ProductCoverage.product_id",
        back_populates="product",
    )

    def __repr__(self) -> str:
        return (
            f"<Product(line_of_business_id='{self.line_of_business_id!s}', "
            f"licensed_product_name='{self.licensed_product_name!s}', "
            f"product_description='{self.product_description!s}')>"
        )


class PolicyRelationship(Base):
    __tablename__ = "policy_relationship"

    policy_relationship_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    relationship_code: Mapped[int | None] = mapped_column(Integer)

    effective_date: Mapped[date | None] = mapped_column(Date)

    policy_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("policy.policy_id"))

    related_policy_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("policy.policy_id"))

    expiration_date: Mapped[date | None] = mapped_column(Date)

    policy: Mapped[Policy | None] = relationship(
        "Policy",
        primaryjoin="PolicyRelationship.policy_id == Policy.policy_id",
        back_populates="policy_relationship",
    )

    related_policy: Mapped[Policy | None] = relationship(
        "Policy",
        primaryjoin="PolicyRelationship.related_policy_id == Policy.policy_id",
        back_populates="related_policy_relationship",
    )

    def __repr__(self) -> str:
        return (
            f"<PolicyRelationship(relationship_code='{self.relationship_code!s}', "
            f"effective_date='{self.effective_date!s}', "
            f"policy_id='{self.policy_id!s}', "
            f"related_policy_id='{self.related_policy_id!s}', "
            f"expiration_date='{self.expiration_date!s}')>"
        )


class Event(Base):
    __tablename__ = "event"

    event_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_event: Mapped[list[PolicyEvent]] = relationship(
        "PolicyEvent", primaryjoin="Event.event_id == PolicyEvent.event_id", back_populates="event"
    )

    business_event: Mapped[list[BusinessEvent]] = relationship(
        "BusinessEvent",
        primaryjoin="Event.event_id == BusinessEvent.event_id",
        back_populates="event",
    )

    life_event: Mapped[list[LifeEvent]] = relationship(
        "LifeEvent", primaryjoin="Event.event_id == LifeEvent.event_id", back_populates="event"
    )

    claim_event: Mapped[list[ClaimEvent]] = relationship(
        "ClaimEvent", primaryjoin="Event.event_id == ClaimEvent.event_id", back_populates="event"
    )


class PolicyEvent(Base):
    __tablename__ = "policy_event"

    policy_event_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    event_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("event.event_id"))

    event_date: Mapped[date | None] = mapped_column(Date)

    effective_date: Mapped[date | None] = mapped_column(Date)

    event_type_code: Mapped[int | None] = mapped_column(Integer)

    event_sub_type_code: Mapped[int | None] = mapped_column(Integer)

    policy_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("policy.policy_id"))

    event: Mapped[Event | None] = relationship(
        "Event", primaryjoin="PolicyEvent.event_id == Event.event_id", back_populates="policy_event"
    )

    policy: Mapped[Policy | None] = relationship(
        "Policy",
        primaryjoin="PolicyEvent.policy_id == Policy.policy_id",
        back_populates="policy_event",
    )

    pre_qualification: Mapped[list[PreQualification]] = relationship(
        "PreQualification",
        primaryjoin="PolicyEvent.policy_event_id == PreQualification.policy_event_id",
        back_populates="policy_event",
    )

    quote_id: Mapped[list[Quote]] = relationship(
        "Quote",
        primaryjoin="PolicyEvent.policy_event_id == Quote.policy_event_id",
        back_populates="policy_event",
    )

    binding: Mapped[list[Binding]] = relationship(
        "Binding",
        primaryjoin="PolicyEvent.policy_event_id == Binding.policy_event_id",
        back_populates="policy_event",
    )

    new_business: Mapped[list[NewBusiness]] = relationship(
        "NewBusiness",
        primaryjoin="PolicyEvent.policy_event_id == NewBusiness.policy_event_id",
        back_populates="policy_event",
    )

    endorsement: Mapped[list[Endorsement]] = relationship(
        "Endorsement",
        primaryjoin="PolicyEvent.policy_event_id == Endorsement.policy_event_id",
        back_populates="policy_event",
    )

    cancel: Mapped[list[Cancel]] = relationship(
        "Cancel",
        primaryjoin="PolicyEvent.policy_event_id == Cancel.policy_event_id",
        back_populates="policy_event",
    )

    reinstatement: Mapped[list[Reinstatement]] = relationship(
        "Reinstatement",
        primaryjoin="PolicyEvent.policy_event_id == Reinstatement.policy_event_id",
        back_populates="policy_event",
    )

    renewal: Mapped[list[Renewal]] = relationship(
        "Renewal",
        primaryjoin="PolicyEvent.policy_event_id == Renewal.policy_event_id",
        back_populates="policy_event",
    )

    def __repr__(self) -> str:
        return (
            f"<PolicyEvent(event_id='{self.event_id!s}', "
            f"event_date='{self.event_date!s}', "
            f"event_type_code='{self.event_type_code!s}', "
            f"event_sub_type_code='{self.event_sub_type_code!s}', "
            f"policy_id='{self.policy_id!s}')>"
        )


class PolicyCoveragePart(Base):
    __tablename__ = "policy_coverage_part"

    policy_coverage_part_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    coverage_part_code: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("coverage_part.coverage_part_code")
    )

    policy_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("policy.policy_id"))

    coverage_part: Mapped[CoveragePart | None] = relationship(
        "CoveragePart",
        primaryjoin="PolicyCoveragePart.coverage_part_code == CoveragePart.coverage_part_code",
        back_populates="policy_coverage_part",
    )

    policy: Mapped[Policy | None] = relationship(
        "Policy",
        primaryjoin="PolicyCoveragePart.policy_id == Policy.policy_id",
        back_populates="policy_coverage_part",
    )

    policy_coverage_detail: Mapped[list[PolicyCoverageDetail]] = relationship(
        "PolicyCoverageDetail",
        primaryjoin="PolicyCoveragePart.coverage_part_code == PolicyCoverageDetail.coverage_part_code",
        back_populates="policy_coverage_part",
        viewonly=True,
    )

    def __repr__(self) -> str:
        return (
            f"<PolicyCoveragePart(coverage_part_code='{self.coverage_part_code!s}', "
            f"policy_id='{self.policy_id!s}')>"
        )


class CoveragePart(Base):
    __tablename__ = "coverage_part"

    coverage_part_code: Mapped[int] = mapped_column(Integer, primary_key=True)

    coverage_part_name: Mapped[str | None] = mapped_column(String)

    policy_coverage_part: Mapped[list[PolicyCoveragePart]] = relationship(
        "PolicyCoveragePart",
        primaryjoin="CoveragePart.coverage_part_code == PolicyCoveragePart.coverage_part_code",
        back_populates="coverage_part",
    )

    coverage: Mapped[list[Coverage]] = relationship(
        "Coverage",
        primaryjoin="CoveragePart.coverage_part_code == Coverage.coverage_part_code",
        back_populates="coverage_part",
    )

    policy_coverage_detail: Mapped[list[PolicyCoverageDetail]] = relationship(
        "PolicyCoverageDetail",
        primaryjoin="CoveragePart.coverage_part_code == PolicyCoverageDetail.coverage_part_code",
        foreign_keys="PolicyCoverageDetail.coverage_part_code",
        viewonly=True,
    )

    def __repr__(self) -> str:
        return f"<CoveragePart(coverage_part_name='{self.coverage_part_name!s}')>"


class Coverage(Base):
    __tablename__ = "coverage"

    coverage_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    coverage_part_code: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("coverage_part.coverage_part_code")
    )

    coverage_type_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("coverage_type.coverage_type_id")
    )

    coverage_name: Mapped[str | None] = mapped_column(String)

    coverage_description: Mapped[str | None] = mapped_column(String)

    coverage_group_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("coverage_group.coverage_group_id")
    )

    coverage_part: Mapped[CoveragePart | None] = relationship(
        "CoveragePart",
        primaryjoin="Coverage.coverage_part_code == CoveragePart.coverage_part_code",
        back_populates="coverage",
    )

    policy_coverage_detail_part_code: Mapped[list[PolicyCoverageDetail]] = relationship(
        "PolicyCoverageDetail",
        primaryjoin="Coverage.coverage_part_code == PolicyCoverageDetail.coverage_part_code",
        back_populates="coverage_coverage_part",
        viewonly=True,
        foreign_keys="PolicyCoverageDetail.coverage_part_code",
    )

    policy_coverage_detail: Mapped[list[PolicyCoverageDetail]] = relationship(
        "PolicyCoverageDetail",
        primaryjoin="Coverage.coverage_id == PolicyCoverageDetail.coverage_id",
        back_populates="coverage",
    )

    coverage_type: Mapped[CoverageType | None] = relationship(
        "CoverageType",
        primaryjoin="Coverage.coverage_type_id == CoverageType.coverage_type_id",
        back_populates="coverage",
    )

    coverage_group: Mapped[CoverageGroup | None] = relationship(
        "CoverageGroup",
        primaryjoin="Coverage.coverage_group_id == CoverageGroup.coverage_group_id",
        back_populates="coverage",
    )

    product_coverage: Mapped[list[ProductCoverage]] = relationship(
        "ProductCoverage",
        primaryjoin="Coverage.coverage_id == ProductCoverage.coverage_id",
        back_populates="coverage",
    )

    coverage_level: Mapped[list[CoverageLevel]] = relationship(
        "CoverageLevel",
        primaryjoin="Coverage.coverage_id == CoverageLevel.coverage_id",
        back_populates="coverage",
    )

    def __repr__(self) -> str:
        return (
            f"<Coverage(coverage_part_code='{self.coverage_part_code!s}', "
            f"coverage_type_id='{self.coverage_type_id!s}', "
            f"coverage_name='{self.coverage_name!s}', "
            f"coverage_description='{self.coverage_description!s}', "
            f"coverage_group_id='{self.coverage_group_id!s}')>"
        )


class PolicyCoverageDetail(Base):
    __tablename__ = "policy_coverage_detail"

    policy_coverage_detail_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    effective_date: Mapped[date | None] = mapped_column(
        Date
    )  # removed from primary key - does not add to uniqueness

    policy_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("policy.policy_id"))

    coverage_part_code: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_coverage_part.coverage_part_code")
    )

    coverage_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("coverage.coverage_id"))

    insurable_object_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("insurable_object.insurable_object_id")
    )

    expiration_date: Mapped[date | None] = mapped_column(Date)

    coverage_inclusion_exclusion_code: Mapped[int | None] = mapped_column(Integer)

    coverage_description: Mapped[str | None] = mapped_column(String)

    policy: Mapped[Policy | None] = relationship(
        "Policy",
        primaryjoin="PolicyCoverageDetail.policy_id == Policy.policy_id",
        back_populates="policy_coverage_detail",
    )

    policy_coverage_part: Mapped[list[PolicyCoveragePart]] = relationship(
        "PolicyCoveragePart",
        primaryjoin="PolicyCoverageDetail.coverage_part_code == PolicyCoveragePart.coverage_part_code",
        back_populates="policy_coverage_detail",
        viewonly=True,
        uselist=True,
    )

    coverage_coverage_part: Mapped[list[Coverage]] = relationship(
        "Coverage",
        primaryjoin="PolicyCoverageDetail.coverage_part_code == Coverage.coverage_part_code",
        back_populates="policy_coverage_detail_part_code",
        viewonly=True,
        uselist=True,
        foreign_keys="PolicyCoverageDetail.coverage_part_code",
    )

    coverage: Mapped[Coverage | None] = relationship(
        "Coverage",
        primaryjoin="PolicyCoverageDetail.coverage_id == Coverage.coverage_id",
        back_populates="policy_coverage_detail",
    )

    insurable_object: Mapped[InsurableObject | None] = relationship(
        "InsurableObject",
        primaryjoin="PolicyCoverageDetail.insurable_object_id == InsurableObject.insurable_object_id",
        back_populates="policy_coverage_detail",
    )

    policy_limit: Mapped[list[PolicyLimit]] = relationship(
        "PolicyLimit",
        primaryjoin="PolicyCoverageDetail.policy_coverage_detail_id == PolicyLimit.policy_coverage_detail_id",
        back_populates="policy_coverage_detail",
    )

    policy_deductible: Mapped[list[PolicyDeductible]] = relationship(
        "PolicyDeductible",
        primaryjoin="PolicyCoverageDetail.policy_coverage_detail_id == PolicyDeductible.policy_coverage_detail_id",
        back_populates="policy_coverage_detail",
    )

    policy_amount: Mapped[list[PolicyAmount]] = relationship(
        "PolicyAmount",
        primaryjoin="PolicyCoverageDetail.policy_coverage_detail_id == PolicyAmount.policy_coverage_detail_id",
        back_populates="policy_coverage_detail",
    )

    claim_coverage: Mapped[list[ClaimCoverage]] = relationship(
        "ClaimCoverage",
        primaryjoin="PolicyCoverageDetail.policy_coverage_detail_id == ClaimCoverage.policy_coverage_detail_id",
        back_populates="policy_coverage_detail",
    )

    def __repr__(self) -> str:
        return (
            f"<PolicyCoverageDetail(effective_date='{self.effective_date!s}', "
            f"policy_id='{self.policy_id!s}', "
            f"coverage_part_code='{self.coverage_part_code!s}', "
            f"coverage_id='{self.coverage_id!s}', "
            f"insurable_object_id='{self.insurable_object_id!s}', "
            f"expiration_date='{self.expiration_date!s}', "
            f"coverage_inclusion_exclusion_code='{self.coverage_inclusion_exclusion_code!s}', "
            f"coverage_description='{self.coverage_description!s}')>"
        )


class PolicyForm(Base):
    __tablename__ = "policy_form"

    policy_form_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("policy.policy_id"))

    policy_form_number: Mapped[str | None] = mapped_column(String)

    form_value: Mapped[str | None] = mapped_column(String)

    policy: Mapped[Policy | None] = relationship(
        "Policy",
        primaryjoin="PolicyForm.policy_id == Policy.policy_id",
        back_populates="policy_form",
    )

    def __repr__(self) -> str:
        return (
            f"<PolicyForm(policy_id='{self.policy_id!s}', "
            f"policy_form_number='{self.policy_form_number!s}', "
            f"form_value='{self.form_value!s}')>"
        )


class PolicyLimit(Base):
    __tablename__ = "policy_limit"

    policy_limit_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_coverage_detail_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_coverage_detail.policy_coverage_detail_id")
    )

    # effective date removed, can be looked up in coverage detail

    limit_type_code: Mapped[int | None] = mapped_column(Integer)

    limit_basis_code: Mapped[int | None] = mapped_column(Integer)

    limit_value: Mapped[float | None] = mapped_column(Float)

    policy_coverage_detail: Mapped[PolicyCoverageDetail | None] = relationship(
        "PolicyCoverageDetail",
        primaryjoin="PolicyLimit.policy_coverage_detail_id == PolicyCoverageDetail.policy_coverage_detail_id",
        back_populates="policy_limit",
    )

    def __repr__(self) -> str:
        return (
            f"<PolicyLimit(policy_coverage_detail_id='{self.policy_coverage_detail_id!s}', "
            f"limit_type_code='{self.limit_type_code!s}', "
            f"limit_basis_code='{self.limit_basis_code!s}', "
            f"limit_value='{self.limit_value!s}', "
            ")>"
        )


class PolicyDeductible(Base):
    __tablename__ = "policy_deductible"

    policy_deductible_identifier: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_coverage_detail_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_coverage_detail.policy_coverage_detail_id")
    )

    # effective date removed - can be looked up from policy coverage detail

    deductible_type_code: Mapped[int | None] = mapped_column(Integer)

    deductible_basis_code: Mapped[int | None] = mapped_column(Integer)

    deductible_value: Mapped[float | None] = mapped_column(Float)

    policy_coverage_detail: Mapped[PolicyCoverageDetail | None] = relationship(
        "PolicyCoverageDetail",
        primaryjoin="PolicyDeductible.policy_coverage_detail_id == PolicyCoverageDetail.policy_coverage_detail_id",
        back_populates="policy_deductible",
    )

    def __repr__(self) -> str:
        return (
            f"<PolicyDeductible(policy_coverage_detail_id='{self.policy_coverage_detail_id!s}', "
            f"deductible_type_code='{self.deductible_type_code!s}', "
            f"deductible_basis_code='{self.deductible_basis_code!s}', "
            f"deductible_value='{self.deductible_value!s}', "
            ")>"
        )


class PolicyAmount(Base):
    __tablename__ = "policy_amount"

    policy_amount_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("policy.policy_id"))

    policy_coverage_detail_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_coverage_detail.policy_coverage_detail_id")
    )

    insurable_object_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("insurable_object.insurable_object_id")
    )

    geographic_location_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("geographic_location.geographic_location_id")
    )

    # effective date removed, can be looked up in policy coverage detail

    earning_begin_date: Mapped[date | None] = mapped_column(Date)

    earning_end_date: Mapped[date | None] = mapped_column(Date)

    insurance_type_code: Mapped[int | None] = mapped_column(Integer)

    amount_type_code: Mapped[int | None] = mapped_column(Integer)

    policy_amount: Mapped[float | None] = mapped_column(Float)

    policy: Mapped[Policy | None] = relationship(
        "Policy",
        primaryjoin="PolicyAmount.policy_id == Policy.policy_id",
        back_populates="policy_amount",
    )

    policy_coverage_detail: Mapped[PolicyCoverageDetail | None] = relationship(
        "PolicyCoverageDetail",
        primaryjoin="PolicyAmount.policy_coverage_detail_id == PolicyCoverageDetail.policy_coverage_detail_id",
        back_populates="policy_amount",
    )

    insurable_object: Mapped[InsurableObject | None] = relationship(
        "InsurableObject",
        primaryjoin="PolicyAmount.insurable_object_id == InsurableObject.insurable_object_id",
        back_populates="policy_amount",
    )

    geographic_location: Mapped[GeographicLocation | None] = relationship(
        "GeographicLocation",
        primaryjoin="PolicyAmount.geographic_location_id == GeographicLocation.geographic_location_id",
        back_populates="policy_amount",
    )

    premium: Mapped[list[Premium]] = relationship(
        "Premium",
        primaryjoin="PolicyAmount.policy_amount_id == Premium.policy_amount_id",
        back_populates="policy_amount",
    )

    tax: Mapped[list[Tax]] = relationship(
        "Tax",
        primaryjoin="PolicyAmount.policy_amount_id == Tax.policy_amount_id",
        back_populates="policy_amount",
    )

    surcharge: Mapped[list[Surcharge]] = relationship(
        "Surcharge",
        primaryjoin="PolicyAmount.policy_amount_id == Surcharge.policy_amount_id",
        back_populates="policy_amount",
    )

    fee: Mapped[list[Fee]] = relationship(
        "Fee",
        primaryjoin="PolicyAmount.policy_amount_id == Fee.policy_amount_id",
        back_populates="policy_amount",
    )

    direct_policy_amount: Mapped[list[DirectPolicyAmount]] = relationship(
        "DirectPolicyAmount",
        primaryjoin="PolicyAmount.policy_amount_id == DirectPolicyAmount.policy_amount_id",
        back_populates="policy_amount",
    )

    assumed_policy_amount: Mapped[list[AssumedPolicyAmount]] = relationship(
        "AssumedPolicyAmount",
        primaryjoin="PolicyAmount.policy_amount_id == AssumedPolicyAmount.policy_amount_id",
        back_populates="policy_amount",
    )

    ceded_policy_amount: Mapped[list[CededPolicyAmount]] = relationship(
        "CededPolicyAmount",
        primaryjoin="PolicyAmount.policy_amount_id == CededPolicyAmount.policy_amount_id",
        back_populates="policy_amount",
    )

    credit_policy_amount: Mapped[list[CreditPolicyAmount]] = relationship(
        "CreditPolicyAmount",
        primaryjoin="PolicyAmount.policy_amount_id == CreditPolicyAmount.policy_amount_id",
        back_populates="policy_amount",
    )

    debit_policy_amount: Mapped[list[DebitPolicyAmount]] = relationship(
        "DebitPolicyAmount",
        primaryjoin="PolicyAmount.policy_amount_id == DebitPolicyAmount.policy_amount_id",
        back_populates="policy_amount",
    )

    def __repr__(self) -> str:
        return (
            f"<PolicyAmount(policy_id='{self.policy_id!s}', "
            f"policy_coverage_detail_id='{self.policy_coverage_detail_id!s}', "
            f"insurable_object_id='{self.insurable_object_id!s}', "
            f"geographic_location_id='{self.geographic_location_id!s}', "
            f"earning_begin_date='{self.earning_begin_date!s}', "
            f"earning_end_date='{self.earning_end_date!s}', "
            f"insurance_type_code='{self.insurance_type_code!s}', "
            f"amount_type_code='{self.amount_type_code!s}', "
            f"policy_amount='{self.policy_amount!s}')>"
        )


class LocationAddress(Base):
    __tablename__ = "location_address"

    location_address_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    line_1_address: Mapped[str | None] = mapped_column(String)

    line_2_address: Mapped[str | None] = mapped_column(String)

    municipality_name: Mapped[str | None] = mapped_column(String)

    state_code: Mapped[str | None] = mapped_column(String)

    postal_code: Mapped[str | None] = mapped_column(String)

    country_code: Mapped[str | None] = mapped_column(String)

    begin_date: Mapped[date | None] = mapped_column(Date)

    end_date: Mapped[date | None] = mapped_column(Date)

    geographic_location: Mapped[list[GeographicLocation]] = relationship(
        "GeographicLocation",
        primaryjoin="LocationAddress.location_address_id == GeographicLocation.location_address_id",
        back_populates="location_address",
    )

    physical_location: Mapped[list[PhysicalLocation]] = relationship(
        "PhysicalLocation",
        primaryjoin="LocationAddress.location_address_id == PhysicalLocation.location_address_id",
        back_populates="location_address",
    )

    def __repr__(self) -> str:
        return (
            f"<LocationAddress(line_1_address='{self.line_1_address!s}', "
            f"line_2_address='{self.line_2_address!s}', "
            f"municipality_name='{self.municipality_name!s}', "
            f"state_code='{self.state_code!s}', "
            f"postal_code='{self.postal_code!s}', "
            f"country_code='{self.country_code!s}', "
            f"begin_date='{self.begin_date!s}', "
            f"end_date='{self.end_date!s}')>"
        )


class PhysicalLocation(Base):
    __tablename__ = "physical_location"

    physical_location_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    physical_location_name: Mapped[str | None] = mapped_column(String)

    latitude_value: Mapped[float | None] = mapped_column(Float)

    longitude_value: Mapped[float | None] = mapped_column(Float)

    altitude_value: Mapped[float | None] = mapped_column(Float)

    altitude_mean_sea_level_value: Mapped[float | None] = mapped_column(Float)

    horizontal_accuracy_value: Mapped[float | None] = mapped_column(Float)

    vertical_accuracy_value: Mapped[float | None] = mapped_column(Float)

    travel_direction_description: Mapped[str | None] = mapped_column(String)

    location_address_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("location_address.location_address_id")
    )

    location_address: Mapped[LocationAddress | None] = relationship(
        "LocationAddress",
        primaryjoin="PhysicalLocation.location_address_id == LocationAddress.location_address_id",
        back_populates="physical_location",
    )

    geographic_location: Mapped[list[GeographicLocation]] = relationship(
        "GeographicLocation",
        primaryjoin="PhysicalLocation.physical_location_id == GeographicLocation.physical_location_identifier",
        back_populates="physical_location",
    )

    def __repr__(self) -> str:
        return (
            f"<PhysicalLocation(physical_location_name='{self.physical_location_name!s}', "
            f"latitude_value='{self.latitude_value!s}', "
            f"longitude_value='{self.longitude_value!s}', "
            f"altitude_value='{self.altitude_value!s}', "
            f"altitude_mean_sea_level_value='{self.altitude_mean_sea_level_value!s}', "
            f"horizontal_accuracy_value='{self.horizontal_accuracy_value!s}', "
            f"vertical_accuracy_value='{self.vertical_accuracy_value!s}', "
            f"travel_direction_description='{self.travel_direction_description!s}', "
            f"location_address_id='{self.location_address_id!s}')>"
        )

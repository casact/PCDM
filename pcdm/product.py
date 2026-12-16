from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pcdm.base import Base

if TYPE_CHECKING:
    from pcdm.party import GeographicLocation
    from pcdm.policy import Coverage, Product


class LineOfBusiness(Base):
    __tablename__ = "line_of_business"

    line_of_business_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    line_of_business_name: Mapped[str | None] = mapped_column(String)

    line_of_business_description: Mapped[str | None] = mapped_column(String)

    line_of_business_code: Mapped[int | None] = mapped_column(Integer)

    line_of_business_group_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("line_of_business_group.line_of_business_group_id")
    )

    insurance_class_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("insurance_class.insurance_class_id")
    )

    product: Mapped[list[Product]] = relationship(
        "Product",
        primaryjoin="LineOfBusiness.line_of_business_id == Product.line_of_business_id",
        back_populates="line_of_business",
    )

    line_of_business_group: Mapped[LineOfBusinessGroup | None] = relationship(
        "LineOfBusinessGroup",
        primaryjoin="LineOfBusiness.line_of_business_group_id == LineOfBusinessGroup.line_of_business_group_id",
        back_populates="line_of_business",
    )

    insurance_class: Mapped[InsuranceClass | None] = relationship(
        "InsuranceClass",
        primaryjoin="LineOfBusiness.insurance_class_id == InsuranceClass.insurance_class_id",
        back_populates="line_of_business",
    )

    def __repr__(self) -> str:
        return (
            f"<LineOfBusiness(line_of_business_name='{self.line_of_business_name!s}', "
            f"line_of_business_description='{self.line_of_business_description!s}', "
            f"line_of_business_code='{self.line_of_business_code!s}', "
            f"line_of_business_group_id='{self.line_of_business_group_id!s}', "
            f"insurance_class_id='{self.insurance_class_id!s}')>"
        )


class LineOfBusinessGroup(Base):
    __tablename__ = "line_of_business_group"

    line_of_business_group_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    line_of_business_group_name: Mapped[str | None] = mapped_column(String)

    line_of_business_group_description: Mapped[str | None] = mapped_column(String)

    line_of_business: Mapped[list[LineOfBusiness]] = relationship(
        "LineOfBusiness",
        primaryjoin="LineOfBusinessGroup.line_of_business_group_id == LineOfBusiness.line_of_business_group_id",
        back_populates="line_of_business_group",
    )

    def __repr__(self) -> str:
        return (
            "<LineOfBusinessGroup("
            f"line_of_business_group_name='{self.line_of_business_group_name!s}', "
            f"line_of_business_group_description='{self.line_of_business_group_description!s}')>"
        )


class InsuranceClass(Base):
    __tablename__ = "insurance_class"

    insurance_class_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    insurance_class_name: Mapped[str | None] = mapped_column(String)

    insurance_class_description: Mapped[str | None] = mapped_column(String)

    line_of_business: Mapped[list[LineOfBusiness]] = relationship(
        "LineOfBusiness",
        primaryjoin="InsuranceClass.insurance_class_id == LineOfBusiness.insurance_class_id",
        back_populates="insurance_class",
    )

    def __repr__(self) -> str:
        return (
            f"<InsuranceClass(insurance_class_name='{self.insurance_class_name!s}', "
            f"insurance_class_description='{self.insurance_class_description!s}')>"
        )


class CoverageType(Base):
    __tablename__ = "coverage_type"

    coverage_type_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    coverage_type_name: Mapped[str | None] = mapped_column(String)

    coverage_type_description: Mapped[str | None] = mapped_column(String)

    coverage: Mapped[list[Coverage]] = relationship(
        "Coverage",
        primaryjoin="CoverageType.coverage_type_id == Coverage.coverage_type_id",
        back_populates="coverage_type",
    )

    def __repr__(self) -> str:
        return (
            f"<CoverageType(coverage_type_name='{self.coverage_type_name!s}', "
            f"coverage_type_description='{self.coverage_type_description!s}')>"
        )


class CoverageGroup(Base):
    __tablename__ = "coverage_group"

    coverage_group_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    coverage_group_name: Mapped[str | None] = mapped_column(String)

    coverage_group_description: Mapped[str | None] = mapped_column(String)

    coverage: Mapped[list[Coverage]] = relationship(
        "Coverage",
        primaryjoin="CoverageGroup.coverage_group_id == Coverage.coverage_group_id",
        back_populates="coverage_group",
    )

    def __repr__(self) -> str:
        return (
            f"<CoverageGroup(coverage_group_name='{self.coverage_group_name!s}', "
            f"coverage_group_description='{self.coverage_group_description!s}')>"
        )


class ProductCoverage(Base):
    __tablename__ = "product_coverage"

    product_coverage_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    product_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("product.product_id"))

    coverage_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("coverage.coverage_id"))

    product: Mapped[Product | None] = relationship(
        "Product",
        primaryjoin="ProductCoverage.product_id == Product.product_id",
        back_populates="product_coverage",
    )

    coverage: Mapped[Coverage | None] = relationship(
        "Coverage",
        primaryjoin="ProductCoverage.coverage_id == Coverage.coverage_id",
        back_populates="product_coverage",
    )

    def __repr__(self) -> str:
        return (
            f"<ProductCoverage(product_id='{self.product_id!s}', "
            f"coverage_id='{self.coverage_id!s}')>"
        )


class CoverageLevel(Base):
    __tablename__ = "coverage_level"

    coverage_level_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    coverage_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("coverage.coverage_id"))

    coverage_limit_type_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("coverage_limit_type.coverage_limit_type_id")
    )

    maximum_per_person_amount: Mapped[float | None] = mapped_column(Float)

    aggregate_limit_amount: Mapped[float | None] = mapped_column(Float)

    maximum_per_claim_amount: Mapped[float | None] = mapped_column(Float)

    deductible_rate: Mapped[float | None] = mapped_column(Float)

    coverage_label_name: Mapped[str | None] = mapped_column(String)

    coverage: Mapped[Coverage | None] = relationship(
        "Coverage",
        primaryjoin="CoverageLevel.coverage_id == Coverage.coverage_id",
        back_populates="coverage_level",
    )

    coverage_limit_type: Mapped[CoverageLimitType | None] = relationship(
        "CoverageLimitType",
        primaryjoin="CoverageLevel.coverage_limit_type_id == CoverageLimitType.coverage_limit_type_id",
        back_populates="coverage_level",
    )

    def __repr__(self) -> str:
        return (
            f"<CoverageLevel(coverage_id='{self.coverage_id!s}', "
            f"coverage_limit_type_id='{self.coverage_limit_type_id!s}', "
            f"maximum_per_person_amount='{self.maximum_per_person_amount!s}', "
            f"aggregate_limit_amount='{self.aggregate_limit_amount!s}', "
            f"maximum_per_claim_amount='{self.maximum_per_claim_amount!s}', "
            f"deductible_rate='{self.deductible_rate!s}', "
            f"coverage_label_name='{self.coverage_label_name!s}')>"
        )


class CoverageLimitType(Base):
    __tablename__ = "coverage_limit_type"

    coverage_limit_type_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    coverage_limit_name: Mapped[str | None] = mapped_column(String)

    coverage_limit_description: Mapped[str | None] = mapped_column(String)

    coverage_level: Mapped[list[CoverageLevel]] = relationship(
        "CoverageLevel",
        primaryjoin="CoverageLimitType.coverage_limit_type_id == CoverageLevel.coverage_limit_type_id",
        back_populates="coverage_limit_type",
    )

    def __repr__(self) -> str:
        return (
            f"<CoverageLimitType(coverage_limit_name='{self.coverage_limit_name!s}', "
            f"coverage_limit_description='{self.coverage_limit_description!s}')>"
        )


class RatingTerritoryGeographicLocation(Base):
    __tablename__ = "rating_territory_geographic_location"

    rating_territory_geographic_location_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    geographic_location_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("geographic_location.geographic_location_id")
    )

    rating_territory_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("rating_territory.rating_territory_id")
    )

    geographic_location: Mapped[GeographicLocation | None] = relationship(
        "GeographicLocation",
        primaryjoin="RatingTerritoryGeographicLocation.geographic_location_id == GeographicLocation.geographic_location_id",
        back_populates="rating_territory_geographic_location",
    )

    rating_territory: Mapped[RatingTerritory | None] = relationship(
        "RatingTerritory",
        primaryjoin="RatingTerritoryGeographicLocation.rating_territory_id == RatingTerritory.rating_territory_id",
        back_populates="rating_territory_geographic_location",
    )

    def __repr__(self) -> str:
        return (
            "<RatingTerritoryGeographicLocation("
            f"geographic_location_id='{self.geographic_location_id!s}', "
            f"rating_territory_id='{self.rating_territory_id!s}')>"
        )


class RatingTerritory(Base):
    __tablename__ = "rating_territory"

    rating_territory_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    rating_territory_assigning_organization_id: Mapped[int | None] = mapped_column(Integer)

    rating_territory_code: Mapped[int | None] = mapped_column(Integer)

    rating_territory_code_set_identifier: Mapped[int | None] = mapped_column(Integer)

    rating_territory_geographic_location: Mapped[list[RatingTerritoryGeographicLocation]] = (
        relationship(
            "RatingTerritoryGeographicLocation",
            primaryjoin="RatingTerritory.rating_territory_id == RatingTerritoryGeographicLocation.rating_territory_id",
            back_populates="rating_territory",
        )
    )

    def __repr__(self) -> str:
        return (
            "<RatingTerritory("
            f"rating_territory_assigning_organization_id='{self.rating_territory_assigning_organization_id!s}', "
            f"rating_territory_code='{self.rating_territory_code!s}', "
            f"rating_territory_code_set_identifier='{self.rating_territory_code_set_identifier!s}')>"
        )


class State(Base):
    __tablename__ = "state"

    state_code: Mapped[str] = mapped_column(String, primary_key=True)

    state_name: Mapped[str | None] = mapped_column(String)

    geographic_location: Mapped[list[GeographicLocation]] = relationship(
        "GeographicLocation",
        primaryjoin="State.state_code == GeographicLocation.state_code",
        back_populates="state",
    )

    def __repr__(self) -> str:
        return f"<State(state_name='{self.state_name!s}')>"


class CompanyJurisdiction(Base):
    __tablename__ = "company_jurisdiction"

    company_jurisdiction_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    company_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("company.company_id"))

    geographic_location_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("geographic_location.geographic_location_id")
    )

    company: Mapped[Company | None] = relationship(
        "Company",
        primaryjoin="CompanyJurisdiction.company_id == Company.company_id",
        back_populates="company_jurisdiction",
    )

    geographic_location: Mapped[GeographicLocation | None] = relationship(
        "GeographicLocation",
        primaryjoin="CompanyJurisdiction.geographic_location_id == GeographicLocation.geographic_location_id",
        back_populates="company_jurisdiction",
    )

    product_license: Mapped[list[ProductLicense]] = relationship(
        "ProductLicense",
        primaryjoin="CompanyJurisdiction.company_jurisdiction_id == ProductLicense.company_jurisdiction_id",
        back_populates="company_jurisdiction",
    )

    def __repr__(self) -> str:
        return (
            f"<CompanyJurisdiction(company_id='{self.company_id!s}', "
            f"geographic_location_id='{self.geographic_location_id!s}')>"
        )


class Company(Base):
    __tablename__ = "company"

    company_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    company_code: Mapped[int | None] = mapped_column(Integer)

    company_name: Mapped[str | None] = mapped_column(String)

    company_description: Mapped[str | None] = mapped_column(String)

    company_jurisdiction: Mapped[list[CompanyJurisdiction]] = relationship(
        "CompanyJurisdiction",
        primaryjoin="Company.company_id == CompanyJurisdiction.company_id",
        back_populates="company",
    )

    def __repr__(self) -> str:
        return (
            f"<Company(company_code='{self.company_code!s}', "
            f"company_name='{self.company_name!s}', "
            f"company_description='{self.company_description!s}')>"
        )


class ProductLicense(Base):
    __tablename__ = "product_license"

    product_license_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    company_jurisdiction_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("company_jurisdiction.company_jurisdiction_id")
    )

    effective_date: Mapped[date | None] = mapped_column(Date)

    expiration_date: Mapped[date | None] = mapped_column(Date)

    company_jurisdiction: Mapped[CompanyJurisdiction | None] = relationship(
        "CompanyJurisdiction",
        primaryjoin="ProductLicense.company_jurisdiction_id == CompanyJurisdiction.company_jurisdiction_id",
        back_populates="product_license",
    )

    def __repr__(self) -> str:
        return (
            f"<ProductLicense(company_jurisdiction_id='{self.company_jurisdiction_id!s}', "
            f"effective_date='{self.effective_date!s}', "
            f"expiration_date='{self.expiration_date!s}')>"
        )

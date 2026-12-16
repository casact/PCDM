from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pcdm.base import Base

if TYPE_CHECKING:
    from pcdm.party import Agreement, Claim, InsurableObject, Party, PartyRole, Person


class Assessment(Base):
    __tablename__ = "assessment"

    assessment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    begin_date: Mapped[date | None] = mapped_column(Date)

    end_date: Mapped[date | None] = mapped_column(Date)

    assessment_description: Mapped[str | None] = mapped_column(String)

    assessment_reason_description: Mapped[str | None] = mapped_column(String)

    assessment_party_role: Mapped[list[AssessmentPartyRole]] = relationship(
        "AssessmentPartyRole",
        primaryjoin="Assessment.assessment_id == AssessmentPartyRole.assessment_id",
        back_populates="assessment",
    )

    party_assessment: Mapped[list[PartyAssessment]] = relationship(
        "PartyAssessment",
        primaryjoin="Assessment.assessment_id == PartyAssessment.assessment_id",
        back_populates="assessment",
    )

    agreement_assessment: Mapped[list[AgreementAssessment]] = relationship(
        "AgreementAssessment",
        primaryjoin="Assessment.assessment_id == AgreementAssessment.assessment_id",
        back_populates="assessment",
    )

    object_assessment: Mapped[list[ObjectAssessment]] = relationship(
        "ObjectAssessment",
        primaryjoin="Assessment.assessment_id == ObjectAssessment.assessment_id",
        back_populates="assessment",
    )

    claim_assessment: Mapped[list[ClaimAssessment]] = relationship(
        "ClaimAssessment",
        primaryjoin="Assessment.assessment_id == ClaimAssessment.assessment_id",
        back_populates="assessment",
    )

    assessment_result: Mapped[list[AssessmentResult]] = relationship(
        "AssessmentResult",
        primaryjoin="Assessment.assessment_id == AssessmentResult.assessment_id",
        back_populates="assessment",
    )

    def __repr__(self) -> str:
        return (
            f"<Assessment(begin_date='{self.begin_date!s}', "
            f"end_date='{self.end_date!s}', "
            f"assessment_description='{self.assessment_description!s}', "
            f"assessment_reason_description='{self.assessment_reason_description!s}')>"
        )


class AssessmentPartyRole(Base):
    __tablename__ = "assessment_party_role"

    assessment_party_role_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    assessment_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment.assessment_id")
    )

    begin_date: Mapped[date | None] = mapped_column(Date)

    end_date: Mapped[date | None] = mapped_column(Date)

    party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="AssessmentPartyRole.party_id == Party.party_id",
        back_populates="assessment_party_role",
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="AssessmentPartyRole.party_role_code == PartyRole.party_role_code",
        back_populates="assessment_party_role",
    )

    assessment: Mapped[Assessment | None] = relationship(
        "Assessment",
        primaryjoin="AssessmentPartyRole.assessment_id == Assessment.assessment_id",
        back_populates="assessment_party_role",
    )

    def __repr__(self) -> str:
        return (
            f"<AssessmentPartyRole(party_id='{self.party_role_code!s}', "
            f"party_role_code='{self.party_id!s}', "
            f"assessment_id='{self.assessment_id!s}', "
            f"begin_date='{self.begin_date!s}', "
            f"end_date='{self.end_date!s}')>"
        )


class PartyAssessment(Base):
    __tablename__ = "party_assessment"

    party_assessment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    person_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("person.person_id"))

    assessment_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment.assessment_id")
    )

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    person: Mapped[Person | None] = relationship(
        "Person",
        primaryjoin="PartyAssessment.person_id == Person.person_id",
        back_populates="party_assessment",
    )

    assessment: Mapped[Assessment | None] = relationship(
        "Assessment",
        primaryjoin="PartyAssessment.assessment_id == Assessment.assessment_id",
        back_populates="party_assessment",
    )

    party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="PartyAssessment.party_id == Party.party_id",
        back_populates="party_assessment",
    )

    def __repr__(self) -> str:
        return (
            f"<PartyAssessment(person_id='{self.person_id!s}', "
            f"assessment_id='{self.assessment_id!s}', "
            f"party_id='{self.party_id!s}')>"
        )


class AgreementAssessment(Base):
    __tablename__ = "agreement_assessment"

    agreement_assessment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    assessment_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment.assessment_id")
    )

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="AgreementAssessment.agreement_id == Agreement.agreement_id",
        back_populates="agreement_assessment",
    )

    assessment: Mapped[Assessment | None] = relationship(
        "Assessment",
        primaryjoin="AgreementAssessment.assessment_id == Assessment.assessment_id",
        back_populates="agreement_assessment",
    )

    def __repr__(self) -> str:
        return (
            f"<AgreementAssessment(agreement_id='{self.agreement_id!s}', "
            f"assessment_id='{self.assessment_id!s}')>"
        )


class ObjectAssessment(Base):
    __tablename__ = "object_assessment"

    object_assessment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    insurable_object_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("insurable_object.insurable_object_id")
    )

    assessment_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment.assessment_id")
    )

    insurable_object: Mapped[InsurableObject | None] = relationship(
        "InsurableObject",
        primaryjoin="ObjectAssessment.insurable_object_id == InsurableObject.insurable_object_id",
        back_populates="object_assessment",
    )

    assessment: Mapped[Assessment | None] = relationship(
        "Assessment",
        primaryjoin="ObjectAssessment.assessment_id == Assessment.assessment_id",
        back_populates="object_assessment",
    )

    def __repr__(self) -> str:
        return (
            f"<ObjectAssessment(insurable_object_id='{self.insurable_object_id!s}', "
            f"assessment_id='{self.assessment_id!s}')>"
        )


class ClaimAssessment(Base):
    __tablename__ = "claim_assessment"

    claim_assessment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("claim.claim_id"))

    assessment_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment.assessment_id")
    )

    claim: Mapped[Claim | None] = relationship(
        "Claim",
        primaryjoin="ClaimAssessment.claim_id == Claim.claim_id",
        back_populates="claim_assessment",
    )

    assessment: Mapped[Assessment | None] = relationship(
        "Assessment",
        primaryjoin="ClaimAssessment.assessment_id == Assessment.assessment_id",
        back_populates="claim_assessment",
    )

    def __repr__(self) -> str:
        return (
            f"<ClaimAssessment(claim_id='{self.claim_id!s}', "
            f"assessment_id='{self.assessment_id!s}')>"
        )


class AssessmentResult(Base):
    __tablename__ = "assessment_result"

    assessment_result_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment.assessment_id")
    )

    assessment_result_type_code: Mapped[int | None] = mapped_column(Integer)

    assessment: Mapped[Assessment | None] = relationship(
        "Assessment",
        primaryjoin="AssessmentResult.assessment_id == Assessment.assessment_id",
        back_populates="assessment_result",
    )

    approval: Mapped[list[Approval]] = relationship(
        "Approval",
        primaryjoin="AssessmentResult.assessment_result_id == Approval.assessment_result_id",
        back_populates="assessment_result",
    )

    channel_score: Mapped[list[ChannelScore]] = relationship(
        "ChannelScore",
        primaryjoin="AssessmentResult.assessment_result_id == ChannelScore.assessment_result_id",
        back_populates="assessment_result",
    )

    customer_score: Mapped[list[CustomerScore]] = relationship(
        "CustomerScore",
        primaryjoin="AssessmentResult.assessment_result_id == CustomerScore.assessment_result_id",
        back_populates="assessment_result",
    )

    risk_factor_score: Mapped[list[RiskFactorScore]] = relationship(
        "RiskFactorScore",
        primaryjoin="AssessmentResult.assessment_result_id == RiskFactorScore.assessment_result_id",
        back_populates="assessment_result",
    )

    demographic_score: Mapped[list[DemographicScore]] = relationship(
        "DemographicScore",
        primaryjoin="AssessmentResult.assessment_result_id == DemographicScore.assessment_result_id",
        back_populates="assessment_result",
    )

    underwriting_assignment: Mapped[list[UnderwritingAssignment]] = relationship(
        "UnderwritingAssignment",
        primaryjoin="AssessmentResult.assessment_result_id == UnderwritingAssignment.assessment_result_id",
        back_populates="assessment_result",
    )

    credit_rating: Mapped[list[CreditRating]] = relationship(
        "CreditRating",
        primaryjoin="AssessmentResult.assessment_result_id == CreditRating.assessment_result_id",
        back_populates="assessment_result",
    )

    financial_valuation: Mapped[list[FinancialValuation]] = relationship(
        "FinancialValuation",
        primaryjoin="AssessmentResult.assessment_result_id == FinancialValuation.assessment_result_id",
        back_populates="assessment_result",
    )

    medical_condition: Mapped[list[MedicalCondition]] = relationship(
        "MedicalCondition",
        primaryjoin="AssessmentResult.assessment_result_id == MedicalCondition.assessment_result_id",
        back_populates="assessment_result",
    )

    financial_services_assessment: Mapped[list[FinancialServicesAssessment]] = relationship(
        "FinancialServicesAssessment",
        primaryjoin="AssessmentResult.assessment_result_id == FinancialServicesAssessment.assessment_result_id",
        back_populates="assessment_result",
    )

    fraud_assessment: Mapped[list[FraudAssessment]] = relationship(
        "FraudAssessment",
        primaryjoin="AssessmentResult.assessment_result_id == FraudAssessment.assessment_result_id",
        back_populates="assessment_result",
    )

    physical_object_assessment: Mapped[list[PhysicalObjectAssessment]] = relationship(
        "PhysicalObjectAssessment",
        primaryjoin="AssessmentResult.assessment_result_id == PhysicalObjectAssessment.assessment_result_id",
        back_populates="assessment_result",
    )

    place_assessment: Mapped[list[PlaceAssessment]] = relationship(
        "PlaceAssessment",
        primaryjoin="AssessmentResult.assessment_result_id == PlaceAssessment.assessment_result_id",
        back_populates="assessment_result",
    )

    claim_evaluation_result: Mapped[list[ClaimEvaluationResult]] = relationship(
        "ClaimEvaluationResult",
        primaryjoin="AssessmentResult.assessment_result_id == ClaimEvaluationResult.assessment_result_id",
        back_populates="assessment_result",
    )

    other_assessment_result: Mapped[list[OtherAssessmentResult]] = relationship(
        "OtherAssessmentResult",
        primaryjoin="AssessmentResult.assessment_result_id == OtherAssessmentResult.assessment_result_id",
        back_populates="assessment_result",
    )

    def __repr__(self) -> str:
        return (
            f"<AssessmentResult(assessment_id='{self.assessment_id!s}', "
            f"assessment_result_type_code='{self.assessment_result_type_code!s}')>"
        )


class Approval(Base):
    __tablename__ = "approval"

    approval_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="Approval.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="approval",
    )

    def __repr__(self) -> str:
        return f"<Approval(assessment_result_id='{self.assessment_result_id!s}')>"


class ChannelScore(Base):
    __tablename__ = "channel_score"

    channel_score_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="ChannelScore.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="channel_score",
    )

    def __repr__(self) -> str:
        return f"<ChannelScore(assessment_result_id='{self.assessment_result_id!s}')>"


class CustomerScore(Base):
    __tablename__ = "customer_score"

    customer_score_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="CustomerScore.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="customer_score",
    )

    def __repr__(self) -> str:
        return f"<CustomerScore(assessment_result_id='{self.assessment_result_id!s}')>"


class RiskFactorScore(Base):
    __tablename__ = "risk_factor_score"

    risk_factor_score_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="RiskFactorScore.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="risk_factor_score",
    )

    def __repr__(self) -> str:
        return f"<RiskFactorScore(assessment_result_id='{self.assessment_result_id!s}')>"


class DemographicScore(Base):
    __tablename__ = "demographic_score"

    demographic_score_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="DemographicScore.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="demographic_score",
    )

    def __repr__(self) -> str:
        return f"<DemographicScore(assessment_result_id='{self.assessment_result_id!s}')>"


class UnderwritingAssignment(Base):
    __tablename__ = "underwriting_assignment"

    underwriting_assignment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="UnderwritingAssignment.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="underwriting_assignment",
    )

    def __repr__(self) -> str:
        return f"<UnderwritingAssignment(assessment_result_id='{self.assessment_result_id!s}')>"


class CreditRating(Base):
    __tablename__ = "credit_rating"

    credit_rating_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="CreditRating.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="credit_rating",
    )

    def __repr__(self) -> str:
        return f"<CreditRating(assessment_result_id='{self.assessment_result_id!s}')>"


class FinancialValuation(Base):
    __tablename__ = "financial_valuation"

    financial_valuation_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="FinancialValuation.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="financial_valuation",
    )

    def __repr__(self) -> str:
        return f"<FinancialValuation(assessment_result_id='{self.assessment_result_id!s}')>"


class MedicalCondition(Base):
    __tablename__ = "medical_condition"

    medical_condition_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="MedicalCondition.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="medical_condition",
    )

    def __repr__(self) -> str:
        return f"<MedicalCondition(assessment_result_id='{self.assessment_result_id!s}')>"


class FinancialServicesAssessment(Base):
    __tablename__ = "financial_services_assessment"

    financial_services_assessment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="FinancialServicesAssessment.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="financial_services_assessment",
    )

    def __repr__(self) -> str:
        return (
            f"<FinancialServicesAssessment(assessment_result_id='{self.assessment_result_id!s}')>"
        )


class FraudAssessment(Base):
    __tablename__ = "fraud_assessment"

    fraud_assessment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="FraudAssessment.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="fraud_assessment",
    )

    def __repr__(self) -> str:
        return f"<FraudAssessment(assessment_result_id='{self.assessment_result_id!s}')>"


class PhysicalObjectAssessment(Base):
    __tablename__ = "physical_object_assessment"

    physical_object_assessment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="PhysicalObjectAssessment.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="physical_object_assessment",
    )

    def __repr__(self) -> str:
        return f"<PhysicalObjectAssessment(assessment_result_id='{self.assessment_result_id!s}')>"


class PlaceAssessment(Base):
    __tablename__ = "place_assessment"

    place_assessment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="PlaceAssessment.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="place_assessment",
    )

    def __repr__(self) -> str:
        return f"<PlaceAssessment(assessment_result_id='{self.assessment_result_id!s}')>"


class ClaimEvaluationResult(Base):
    __tablename__ = "claim_evaluation_result"

    claim_evaluation_result_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="ClaimEvaluationResult.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="claim_evaluation_result",
    )

    def __repr__(self) -> str:
        return f"<ClaimEvaluationResult(assessment_result_id='{self.assessment_result_id!s}')>"


class OtherAssessmentResult(Base):
    __tablename__ = "other_assessment_result"

    other_assessment_result_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    assessment_result_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("assessment_result.assessment_result_id")
    )

    assessment_result: Mapped[AssessmentResult | None] = relationship(
        "AssessmentResult",
        primaryjoin="OtherAssessmentResult.assessment_result_id == AssessmentResult.assessment_result_id",
        back_populates="other_assessment_result",
    )

    def __repr__(self) -> str:
        return f"<OtherAssessmentResult(assessment_result_id='{self.assessment_result_id!s}')>"

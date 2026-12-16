from __future__ import annotations

from datetime import date, time
from typing import TYPE_CHECKING

from sqlalchemy import Date, Float, ForeignKey, Integer, String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pcdm.base import Base

if TYPE_CHECKING:
    from pcdm.money import (
        AssumedClaimAmount,
        CededClaimAmount,
        ClaimPayment,
        ClaimReserve,
        CreditClaimAmount,
        DebitClaimAmount,
        DirectClaimAmount,
        Recovery,
    )
    from pcdm.party import Claim, GeographicLocation, Party, PartyRole
    from pcdm.policy import PolicyCoverageDetail


class Occurrence(Base):
    __tablename__ = "occurrence"

    occurrence_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    catastrophic_event_indicator: Mapped[int | None] = mapped_column(Integer)

    geographic_location_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("geographic_location.geographic_location_id")
    )

    occurrence_begin_date: Mapped[date | None] = mapped_column(Date)

    occurrence_begin_time: Mapped[time | None] = mapped_column(Time)

    occurrence_end_date: Mapped[date | None] = mapped_column(Date)

    occurrence_end_time: Mapped[time | None] = mapped_column(Time)

    occurrence_name = String

    geographic_location: Mapped[GeographicLocation | None] = relationship(
        "GeographicLocation",
        primaryjoin="Occurrence.geographic_location_id == GeographicLocation.geographic_location_id",
        back_populates="occurrence",
    )

    claim: Mapped[list[Claim]] = relationship(
        "Claim",
        primaryjoin="Occurrence.occurrence_id == Claim.occurrence_id",
        back_populates="occurrence",
    )

    def __repr__(self) -> str:
        return (
            f"<Occurrence(catastrophic_event_indicator='{self.catastrophic_event_indicator!s}', "
            f"geographic_location_id='{self.geographic_location_id!s}', "
            f"occurrence_begin_date='{self.occurrence_begin_date!s}', "
            f"occurrence_begin_time='{self.occurrence_begin_time!s}', "
            f"occurrence_end_date='{self.occurrence_end_date!s}', "
            f"occurrence_end_time='{self.occurrence_end_time!s}', "
            f"occurrence_name='{self.occurrence_name!s}')>"
        )


class Catastrophe(Base):
    __tablename__ = "catastrophe"

    catastrophe_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    catastrophe_type_code: Mapped[int | None] = mapped_column(Integer)

    catastrophe_name: Mapped[str | None] = mapped_column(String)

    industry_catastrophe_code: Mapped[int | None] = mapped_column(Integer)

    company_catastrophe_code: Mapped[int | None] = mapped_column(Integer)

    claim: Mapped[list[Claim]] = relationship(
        "Claim",
        primaryjoin="Catastrophe.catastrophe_id == Claim.catastrophe_id",
        back_populates="catastrophe",
    )

    def __repr__(self) -> str:
        return (
            f"<Catastrophe(catastrophe_type_code='{self.catastrophe_type_code!s}', "
            f"catastrophe_name='{self.catastrophe_name!s}', "
            f"industry_catastrophe_code='{self.industry_catastrophe_code!s}', "
            f"company_catastrophe_code='{self.company_catastrophe_code!s}')>"
        )


class ClaimCoverage(Base):
    __tablename__ = "claim_coverage"

    claim_coverage_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("claim.claim_id"))

    policy_coverage_detail_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_coverage_detail.policy_coverage_detail_id")
    )

    # remove effective date since can be found in policy coverage detail

    claim: Mapped[Claim | None] = relationship(
        "Claim",
        primaryjoin="ClaimCoverage.claim_id == Claim.claim_id",
        back_populates="claim_coverage",
    )

    policy_coverage_detail: Mapped[PolicyCoverageDetail | None] = relationship(
        "PolicyCoverageDetail",
        primaryjoin="ClaimCoverage.policy_coverage_detail_id == PolicyCoverageDetail.policy_coverage_detail_id",
        back_populates="claim_coverage",
    )

    def __repr__(self) -> str:
        return (
            f"<ClaimCoverage(claim_id='{self.claim_id!s}', "
            f"policy_coverage_detail_id='{self.policy_coverage_detail_id!s}')>"
        )


class ClaimAmount(Base):
    __tablename__ = "claim_amount"

    claim_amount_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("claim.claim_id"))

    claim_offer_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_offer.claim_offer_id")
    )

    event_date: Mapped[date | None] = mapped_column(Date)

    insurance_type_code: Mapped[int | None] = mapped_column(Integer)

    amount_type_code: Mapped[int | None] = mapped_column(Integer)

    claim_amount: Mapped[float | None] = mapped_column(Float)

    claim: Mapped[Claim | None] = relationship(
        "Claim", primaryjoin="ClaimAmount.claim_id == Claim.claim_id", back_populates="claim_amount"
    )

    claim_offer: Mapped[ClaimOffer | None] = relationship(
        "ClaimOffer",
        primaryjoin="ClaimAmount.claim_offer_id == ClaimOffer.claim_offer_id",
        back_populates="claim_amount",
    )

    credit_claim_amount: Mapped[list[CreditClaimAmount]] = relationship(
        "CreditClaimAmount",
        primaryjoin="ClaimAmount.claim_amount_id == CreditClaimAmount.claim_amount_id",
        back_populates="claim_amount",
    )

    debit_claim_amount: Mapped[list[DebitClaimAmount]] = relationship(
        "DebitClaimAmount",
        primaryjoin="ClaimAmount.claim_amount_id == DebitClaimAmount.claim_amount_id",
        back_populates="claim_amount",
    )

    direct_claim_amount: Mapped[list[DirectClaimAmount]] = relationship(
        "DirectClaimAmount",
        primaryjoin="ClaimAmount.claim_amount_id == DirectClaimAmount.claim_amount_id",
        back_populates="claim_amount",
    )

    assumed_claim_amount: Mapped[list[AssumedClaimAmount]] = relationship(
        "AssumedClaimAmount",
        primaryjoin="ClaimAmount.claim_amount_id == AssumedClaimAmount.claim_amount_id",
        back_populates="claim_amount",
    )

    ceded_claim_amount: Mapped[list[CededClaimAmount]] = relationship(
        "CededClaimAmount",
        primaryjoin="ClaimAmount.claim_amount_id == CededClaimAmount.claim_amount_id",
        back_populates="claim_amount",
    )

    claim_reserve: Mapped[list[ClaimReserve]] = relationship(
        "ClaimReserve",
        primaryjoin="ClaimAmount.claim_amount_id == ClaimReserve.claim_amount_id",
        back_populates="claim_amount",
    )

    claim_payment: Mapped[list[ClaimPayment]] = relationship(
        "ClaimPayment",
        primaryjoin="ClaimAmount.claim_amount_id == ClaimPayment.claim_amount_id",
        back_populates="claim_amount",
    )

    recovery: Mapped[list[Recovery]] = relationship(
        "Recovery",
        primaryjoin="ClaimAmount.claim_amount_id == Recovery.claim_amount_id",
        back_populates="claim_amount",
    )

    def __repr__(self) -> str:
        return (
            f"<ClaimAmount(claim_id='{self.claim_id!s}', "
            f"claim_offer_id='{self.claim_offer_id!s}', "
            f"event_date='{self.event_date!s}', "
            f"insurance_type_code='{self.insurance_type_code!s}', "
            f"amount_type_code='{self.amount_type_code!s}', "
            f"claim_amount='{self.claim_amount!s}')>"
        )


class ClaimOffer(Base):
    __tablename__ = "claim_offer"

    claim_offer_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_folder_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_folder.claim_folder_id")
    )

    # remove claim id since can be linked via claim folder

    arbitration_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("arbitration.arbitration_id")
    )

    litigation_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("litigation.litigation_id")
    )

    settlement_offer_amount: Mapped[float | None] = mapped_column(Float)

    settlement_offer_provision_description: Mapped[str | None] = mapped_column(String)

    claim_amount: Mapped[list[ClaimAmount]] = relationship(
        "ClaimAmount",
        primaryjoin="ClaimOffer.claim_offer_id == ClaimAmount.claim_offer_id",
        back_populates="claim_offer",
    )

    claim_folder: Mapped[ClaimFolder | None] = relationship(
        "ClaimFolder",
        primaryjoin="ClaimOffer.claim_folder_id == ClaimFolder.claim_folder_id",
        back_populates="claim_offer",
    )

    arbitration: Mapped[Arbitration | None] = relationship(
        "Arbitration",
        primaryjoin="ClaimOffer.arbitration_id == Arbitration.arbitration_id",
        back_populates="claim_offer",
    )

    litigation: Mapped[Litigation | None] = relationship(
        "Litigation",
        primaryjoin="ClaimOffer.litigation_id == Litigation.litigation_id",
        back_populates="claim_offer",
    )

    def __repr__(self) -> str:
        return (
            f"<ClaimOffer(claim_folder_id='{self.claim_folder_id!s}', "
            f"arbitration_id='{self.arbitration_id!s}', "
            f"litigation_id='{self.litigation_id!s}', "
            f"settlement_offer_amount='{self.settlement_offer_amount!s}', "
            f"settlement_offer_provision_description='{self.settlement_offer_provision_description!s}')>"
        )


class ClaimFolder(Base):
    __tablename__ = "claim_folder"

    claim_folder_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("claim.claim_id"))

    claim_folder_label_name: Mapped[str | None] = mapped_column(String)

    claim: Mapped[Claim | None] = relationship(
        "Claim", primaryjoin="ClaimFolder.claim_id == Claim.claim_id", back_populates="claim_folder"
    )

    claim_folder_document: Mapped[list[ClaimFolderDocument]] = relationship(
        "ClaimFolderDocument",
        primaryjoin="ClaimFolder.claim_folder_id == ClaimFolderDocument.claim_folder_id",
        back_populates="claim_folder",
    )

    claim_offer: Mapped[list[ClaimOffer]] = relationship(
        "ClaimOffer",
        primaryjoin="ClaimFolder.claim_folder_id == ClaimOffer.claim_folder_id",
        back_populates="claim_folder",
    )

    def __repr__(self) -> str:
        return (
            f"<ClaimFolder(claim_id='{self.claim_id!s}', "
            f"claim_folder_label_name='{self.claim_folder_label_name!s}', "
            ")>"
        )


class ClaimFolderDocument(Base):
    __tablename__ = "claim_folder_document"

    claim_folder_document_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # remove claim_id as can be found via claim folder

    claim_folder_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_folder.claim_folder_id")
    )

    document_sequence_number: Mapped[int | None] = mapped_column(Integer)

    document_link_value: Mapped[int | None] = mapped_column(Integer)

    claim_folder: Mapped[ClaimFolder | None] = relationship(
        "ClaimFolder",
        primaryjoin="ClaimFolderDocument.claim_folder_id == ClaimFolder.claim_folder_id",
        back_populates="claim_folder_document",
    )

    def __repr__(self) -> str:
        return (
            f"<ClaimFolderDocument(claim_folder_id='{self.claim_folder_id!s}', "
            f"document_sequence_number='{self.document_sequence_number!s}', "
            f"document_link_value='{self.document_link_value!s}')>"
        )


class Arbitration(Base):
    __tablename__ = "arbitration"

    arbitration_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    arbitration_description: Mapped[str | None] = mapped_column(String)

    claim_offer: Mapped[list[ClaimOffer]] = relationship(
        "ClaimOffer",
        primaryjoin="Arbitration.arbitration_id == ClaimOffer.arbitration_id",
        back_populates="arbitration",
    )

    arbitration_party_role: Mapped[list[ArbitrationPartyRole]] = relationship(
        "ArbitrationPartyRole",
        primaryjoin="Arbitration.arbitration_id == ArbitrationPartyRole.arbitration_id",
        back_populates="arbitration",
    )

    claim_arbitration: Mapped[list[ClaimArbitration]] = relationship(
        "ClaimArbitration",
        primaryjoin="Arbitration.arbitration_id == ClaimArbitration.arbitration_id",
        back_populates="arbitration",
    )

    def __repr__(self) -> str:
        return f"<Arbitration(arbitration_description='{self.arbitration_description!s}')>"


class Litigation(Base):
    __tablename__ = "litigation"

    litigation_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # remove court id, can be found via court jurisdiction table

    # remove jurisdiction id, can be found via court jurisdiction table

    court_jurisdiction_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("court_jurisdiction.court_jurisdiction_id")
    )

    litigation_description: Mapped[str | None] = mapped_column(String)

    claim_offer: Mapped[list[ClaimOffer]] = relationship(
        "ClaimOffer",
        primaryjoin="Litigation.litigation_id == ClaimOffer.litigation_id",
        back_populates="litigation",
    )

    claim_litigation: Mapped[list[ClaimLitigation]] = relationship(
        "ClaimLitigation",
        primaryjoin="Litigation.litigation_id == ClaimLitigation.litigation_id",
        back_populates="litigation",
    )

    court_jurisdiction: Mapped[CourtJurisdiction | None] = relationship(
        "CourtJurisdiction",
        primaryjoin="Litigation.court_jurisdiction_id == CourtJurisdiction.court_jurisdiction_id",
        back_populates="litigation",
    )

    litigation_party_role: Mapped[list[LitigationPartyRole]] = relationship(
        "LitigationPartyRole",
        primaryjoin="Litigation.litigation_id == LitigationPartyRole.litigation_id",
        back_populates="litigation",
    )

    def __repr__(self) -> str:
        return (
            f"<Litigation(court_jurisdiction_id='{self.court_jurisdiction_id!s}', "
            f"litigation_description='{self.litigation_description!s}')>"
        )


class ArbitrationPartyRole(Base):
    __tablename__ = "arbitration_party_role"

    arbitration_party_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    arbitration_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("arbitration.arbitration_id")
    )

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    begin_date: Mapped[date | None] = mapped_column(Date)

    claim_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("claim.claim_id"))

    end_date: Mapped[date | None] = mapped_column(Date)

    arbitration: Mapped[Arbitration | None] = relationship(
        "Arbitration",
        primaryjoin="ArbitrationPartyRole.arbitration_id == Arbitration.arbitration_id",
        back_populates="arbitration_party_role",
    )

    party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="ArbitrationPartyRole.party_id == Party.party_id",
        back_populates="arbitration_party_role",
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="ArbitrationPartyRole.party_role_code == PartyRole.party_role_code",
        back_populates="arbitration_party_role",
    )

    claim: Mapped[Claim | None] = relationship(
        "Claim",
        primaryjoin="ArbitrationPartyRole.claim_id == Claim.claim_id",
        back_populates="arbitration_party_role",
    )

    def __repr__(self) -> str:
        return (
            f"<ArbitrationPartyRole(arbitration_id='{self.arbitration_id!s}', "
            f"party_id='{self.party_id!s}', "
            f"party_role_code='{self.party_role_code!s}', "
            f"begin_date='{self.begin_date!s}', "
            f"claim_id='{self.claim_id!s}, "
            f"'end_date='{self.end_date!s}')>"
        )


class ClaimLitigation(Base):
    __tablename__ = "claim_litigation"

    claim_litigation_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("claim.claim_id"))

    litigation_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("litigation.litigation_id")
    )

    claim: Mapped[Claim | None] = relationship(
        "Claim",
        primaryjoin="ClaimLitigation.claim_id == Claim.claim_id",
        back_populates="claim_litigation",
    )

    litigation: Mapped[Litigation | None] = relationship(
        "Litigation",
        primaryjoin="ClaimLitigation.litigation_id == Litigation.litigation_id",
        back_populates="claim_litigation",
    )

    def __repr__(self) -> str:
        return (
            f"<ClaimLitigation(claim_id='{self.claim_id!s}', "
            f"litigation_id='{self.litigation_id!s}')>"
        )


class ClaimArbitration(Base):
    __tablename__ = "claim_arbitration"

    claim_arbitration_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("claim.claim_id"))

    arbitration_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("arbitration.arbitration_id")
    )

    claim: Mapped[Claim | None] = relationship(
        "Claim",
        primaryjoin="ClaimArbitration.claim_id == Claim.claim_id",
        back_populates="claim_arbitration",
    )

    arbitration: Mapped[Arbitration | None] = relationship(
        "Arbitration",
        primaryjoin="ClaimArbitration.arbitration_id == Arbitration.arbitration_id",
        back_populates="claim_arbitration",
    )

    def __repr__(self) -> str:
        return (
            f"<ClaimArbitration(claim_id='{self.claim_id!s}', "
            f"arbitration_id='{self.arbitration_id!s}')>"
        )


class CourtJurisdiction(Base):
    __tablename__ = "court_jurisdiction"

    court_jurisdiction_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    court_id: Mapped[int | None] = mapped_column(Integer)

    jurisdiction_id: Mapped[int | None] = mapped_column(Integer)

    litigation: Mapped[list[Litigation]] = relationship(
        "Litigation",
        primaryjoin="CourtJurisdiction.court_jurisdiction_id == Litigation.court_jurisdiction_id",
        back_populates="court_jurisdiction",
    )

    def __repr__(self) -> str:
        return (
            f"<CourtJurisdiction(court_id='{self.court_id!s}', "
            f"jurisdiction_id='{self.jurisdiction_id!s}')>"
        )


class LitigationPartyRole(Base):
    __tablename__ = "litigation_party_role"

    litigation_party_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    litigation_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("litigation.litigation_id")
    )

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    begin_date: Mapped[date | None] = mapped_column(Date)

    claim_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("claim.claim_id"))

    end_date: Mapped[date | None] = mapped_column(Date)

    litigation: Mapped[Litigation | None] = relationship(
        "Litigation",
        primaryjoin="LitigationPartyRole.litigation_id == Litigation.litigation_id",
        back_populates="litigation_party_role",
    )

    party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="LitigationPartyRole.party_id == Party.party_id",
        back_populates="litigation_party_role",
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="LitigationPartyRole.party_role_code == PartyRole.party_role_code",
        back_populates="litigation_party_role",
    )

    claim: Mapped[Claim | None] = relationship(
        "Claim",
        primaryjoin="LitigationPartyRole.claim_id == Claim.claim_id",
        back_populates="litigation_party_role",
    )

    def __repr__(self) -> str:
        return (
            f"<LitigationPartyRole(litigation_id='{self.litigation_id!s}', "
            f"party_id='{self.party_id!s}', "
            f"party_role_code='{self.party_role_code!s}', "
            f"begin_date='{self.begin_date!s}', "
            f"claim_id='{self.claim_id!s}, "
            f"'end_date='{self.end_date!s}')>"
        )

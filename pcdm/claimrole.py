from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pcdm.base import Base

if TYPE_CHECKING:
    from pcdm.account import Provider
    from pcdm.party import PartyRole


class Attorney(Base):
    __tablename__ = "attorney"

    attorney_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    provider_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("provider.provider_id"))

    provider: Mapped[Provider | None] = relationship(
        "Provider",
        primaryjoin="Attorney.provider_id == Provider.provider_id",
        back_populates="attorney",
    )

    def __repr__(self) -> str:
        return f"<Attorney(provider_id='{self.provider_id!s}')>"


class ClaimRole(Base):
    __tablename__ = "claim_role"

    claim_role_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="ClaimRole.party_role_code == PartyRole.party_role_code",
        back_populates="claim_role",
    )

    claimant: Mapped[list[Claimant]] = relationship(
        "Claimant",
        primaryjoin="ClaimRole.claim_role_id == Claimant.claim_role_id",
        back_populates="claim_role",
    )

    claim_representative: Mapped[list[ClaimRepresentative]] = relationship(
        "ClaimRepresentative",
        primaryjoin="ClaimRole.claim_role_id == ClaimRepresentative.claim_role_id",
        back_populates="claim_role",
    )

    claim_examiner: Mapped[list[ClaimExaminer]] = relationship(
        "ClaimExaminer",
        primaryjoin="ClaimRole.claim_role_id == ClaimExaminer.claim_role_id",
        back_populates="claim_role",
    )

    victim: Mapped[list[Victim]] = relationship(
        "Victim",
        primaryjoin="ClaimRole.claim_role_id == Victim.claim_role_id",
        back_populates="claim_role",
    )

    claim_witness: Mapped[list[ClaimWitness]] = relationship(
        "ClaimWitness",
        primaryjoin="ClaimRole.claim_role_id == ClaimWitness.claim_role_id",
        back_populates="claim_role",
    )

    claim_administrator: Mapped[list[ClaimAdministrator]] = relationship(
        "ClaimAdministrator",
        primaryjoin="ClaimRole.claim_role_id == ClaimAdministrator.claim_role_id",
        back_populates="claim_role",
    )

    claimee: Mapped[list[Claimee]] = relationship(
        "Claimee",
        primaryjoin="ClaimRole.claim_role_id == Claimee.claim_role_id",
        back_populates="claim_role",
    )

    claim_legal_expert: Mapped[list[ClaimLegalExpert]] = relationship(
        "ClaimLegalExpert",
        primaryjoin="ClaimRole.claim_role_id == ClaimLegalExpert.claim_role_id",
        back_populates="claim_role",
    )

    loss_payee: Mapped[list[LossPayee]] = relationship(
        "LossPayee",
        primaryjoin="ClaimRole.claim_role_id == LossPayee.claim_role_id",
        back_populates="claim_role",
    )

    claim_expert: Mapped[list[ClaimExpert]] = relationship(
        "ClaimExpert",
        primaryjoin="ClaimRole.claim_role_id == ClaimExpert.claim_role_id",
        back_populates="claim_role",
    )

    claim_fraud_examiner: Mapped[list[ClaimFraudExaminer]] = relationship(
        "ClaimFraudExaminer",
        primaryjoin="ClaimRole.claim_role_id == ClaimFraudExaminer.claim_role_id",
        back_populates="claim_role",
    )

    driver: Mapped[list[Driver]] = relationship(
        "Driver",
        primaryjoin="ClaimRole.claim_role_id == Driver.claim_role_id",
        back_populates="claim_role",
    )

    patient: Mapped[list[Patient]] = relationship(
        "Patient",
        primaryjoin="ClaimRole.claim_role_id == Patient.claim_role_id",
        back_populates="claim_role",
    )

    def __repr__(self) -> str:
        return f"<ClaimRole(party_role_code='{self.party_role_code!s}')>"


class Claimant(Base):
    __tablename__ = "claimant"

    claimant_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_role.claim_role_id")
    )

    claim_role: Mapped[ClaimRole | None] = relationship(
        "ClaimRole",
        primaryjoin="Claimant.claim_role_id == ClaimRole.claim_role_id",
        back_populates="claimant",
    )

    def __repr__(self) -> str:
        return f"<Claimant(claim_role_id='{self.claim_role_id!s}')>"


class ClaimRepresentative(Base):
    __tablename__ = "claim_representative"

    claim_representative_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_role.claim_role_id")
    )

    claim_role: Mapped[ClaimRole | None] = relationship(
        "ClaimRole",
        primaryjoin="ClaimRepresentative.claim_role_id == ClaimRole.claim_role_id",
        back_populates="claim_representative",
    )

    def __repr__(self) -> str:
        return f"<ClaimRepresentative(claim_role_id='{self.claim_role_id!s}')>"


class ClaimExaminer(Base):
    __tablename__ = "claim_examiner"

    claim_examiner_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_role.claim_role_id")
    )

    claim_role: Mapped[ClaimRole | None] = relationship(
        "ClaimRole",
        primaryjoin="ClaimExaminer.claim_role_id == ClaimRole.claim_role_id",
        back_populates="claim_examiner",
    )

    def __repr__(self) -> str:
        return f"<ClaimExaminer(claim_role_id='{self.claim_role_id!s}')>"


class Victim(Base):
    __tablename__ = "victim"

    victim_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_role.claim_role_id")
    )

    claim_role: Mapped[ClaimRole | None] = relationship(
        "ClaimRole",
        primaryjoin="Victim.claim_role_id == ClaimRole.claim_role_id",
        back_populates="victim",
    )

    def __repr__(self) -> str:
        return f"<Victim(claim_role_id='{self.claim_role_id!s}')>"


class ClaimWitness(Base):
    __tablename__ = "claim_witness"

    claim_witness_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_role.claim_role_id")
    )

    claim_role: Mapped[ClaimRole | None] = relationship(
        "ClaimRole",
        primaryjoin="ClaimWitness.claim_role_id == ClaimRole.claim_role_id",
        back_populates="claim_witness",
    )

    def __repr__(self) -> str:
        return f"<ClaimWitness(claim_role_id='{self.claim_role_id!s}')>"


class ClaimAdministrator(Base):
    __tablename__ = "claim_administrator"

    claim_administrator_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_role.claim_role_id")
    )

    claim_role: Mapped[ClaimRole | None] = relationship(
        "ClaimRole",
        primaryjoin="ClaimAdministrator.claim_role_id == ClaimRole.claim_role_id",
        back_populates="claim_administrator",
    )

    def __repr__(self) -> str:
        return f"<ClaimAdministrator(claim_role_id='{self.claim_role_id!s}')>"


class Claimee(Base):
    __tablename__ = "claimee"

    claimee_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_role.claim_role_id")
    )

    claim_role: Mapped[ClaimRole | None] = relationship(
        "ClaimRole",
        primaryjoin="Claimee.claim_role_id == ClaimRole.claim_role_id",
        back_populates="claimee",
    )

    def __repr__(self) -> str:
        return f"<Claimee(claim_role_id='{self.claim_role_id!s}')>"


class ClaimLegalExpert(Base):
    __tablename__ = "claim_legal_expert"

    claim_legal_expert_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_role.claim_role_id")
    )

    claim_role: Mapped[ClaimRole | None] = relationship(
        "ClaimRole",
        primaryjoin="ClaimLegalExpert.claim_role_id == ClaimRole.claim_role_id",
        back_populates="claim_legal_expert",
    )

    def __repr__(self) -> str:
        return f"<ClaimLegalExpert(claim_role_id='{self.claim_role_id!s}')>"


class LossPayee(Base):
    __tablename__ = "loss_payee"

    loss_payee_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_role.claim_role_id")
    )

    claim_role: Mapped[ClaimRole | None] = relationship(
        "ClaimRole",
        primaryjoin="LossPayee.claim_role_id == ClaimRole.claim_role_id",
        back_populates="loss_payee",
    )

    def __repr__(self) -> str:
        return f"<LossPayee(claim_role_id='{self.claim_role_id!s}')>"


class ClaimExpert(Base):
    __tablename__ = "claim_expert"

    claim_expert_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_role.claim_role_id")
    )

    claim_role: Mapped[ClaimRole | None] = relationship(
        "ClaimRole",
        primaryjoin="ClaimExpert.claim_role_id == ClaimRole.claim_role_id",
        back_populates="claim_expert",
    )

    def __repr__(self) -> str:
        return f"<ClaimExpert(claim_role_id='{self.claim_role_id!s}')>"


class ClaimFraudExaminer(Base):
    __tablename__ = "claim_fraud_examiner"

    claim_fraud_examiner_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_role.claim_role_id")
    )

    claim_role: Mapped[ClaimRole | None] = relationship(
        "ClaimRole",
        primaryjoin="ClaimFraudExaminer.claim_role_id == ClaimRole.claim_role_id",
        back_populates="claim_fraud_examiner",
    )

    def __repr__(self) -> str:
        return f"<ClaimFraudExaminer(claim_role_id='{self.claim_role_id!s}')>"


class Driver(Base):
    __tablename__ = "driver"

    driver_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_role.claim_role_id")
    )

    claim_role: Mapped[ClaimRole | None] = relationship(
        "ClaimRole",
        primaryjoin="Driver.claim_role_id == ClaimRole.claim_role_id",
        back_populates="driver",
    )

    def __repr__(self) -> str:
        return f"<Driver(claim_role_id='{self.claim_role_id!s}')>"


class Patient(Base):
    __tablename__ = "patient"

    patient_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_role.claim_role_id")
    )

    claim_role: Mapped[ClaimRole | None] = relationship(
        "ClaimRole",
        primaryjoin="Patient.claim_role_id == ClaimRole.claim_role_id",
        back_populates="patient",
    )

    inpatient: Mapped[list[Inpatient]] = relationship(
        "Inpatient",
        primaryjoin="Patient.patient_id == Inpatient.patient_id",
        back_populates="patient",
    )

    outpatient: Mapped[list[Outpatient]] = relationship(
        "Outpatient",
        primaryjoin="Patient.patient_id == Outpatient.patient_id",
        back_populates="patient",
    )

    def __repr__(self) -> str:
        return f"<Patient(claim_role_id='{self.claim_role_id!s}')>"


class Inpatient(Base):
    __tablename__ = "inpatient"

    inpatient_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    patient_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("patient.patient_id"))

    patient: Mapped[Patient | None] = relationship(
        "Patient",
        primaryjoin="Inpatient.patient_id == Patient.patient_id",
        back_populates="inpatient",
    )

    def __repr__(self) -> str:
        return f"<Inpatient(patient_id='{self.patient_id!s}')>"


class Outpatient(Base):
    __tablename__ = "outpatient"

    outpatient_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    patient_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("patient.patient_id"))

    patient: Mapped[Patient | None] = relationship(
        "Patient",
        primaryjoin="Outpatient.patient_id == Patient.patient_id",
        back_populates="outpatient",
    )

    def __repr__(self) -> str:
        return f"<Outpatient(patient_id='{self.patient_id!s}')>"


class Adjuster(Base):
    __tablename__ = "adjuster"

    adjuster_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="Adjuster.party_role_code == PartyRole.party_role_code",
        back_populates="adjuster",
    )

    inhouse_adjuster: Mapped[list[InhouseAdjuster]] = relationship(
        "InhouseAdjuster",
        primaryjoin="Adjuster.adjuster_id == InhouseAdjuster.adjuster_id",
        back_populates="adjuster",
    )

    public_adjuster: Mapped[list[PublicAdjuster]] = relationship(
        "PublicAdjuster",
        primaryjoin="Adjuster.adjuster_id == PublicAdjuster.adjuster_id",
        back_populates="adjuster",
    )

    independent_adjuster: Mapped[list[IndependentAdjuster]] = relationship(
        "IndependentAdjuster",
        primaryjoin="Adjuster.adjuster_id == IndependentAdjuster.adjuster_id",
        back_populates="adjuster",
    )

    def __repr__(self) -> str:
        return f"<Adjuster(party_role_code='{self.party_role_code!s}')>"


class InhouseAdjuster(Base):
    __tablename__ = "inhouse_adjuster"

    inhouse_adjuster_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    adjuster_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("adjuster.adjuster_id"))

    adjuster: Mapped[Adjuster | None] = relationship(
        "Adjuster",
        primaryjoin="InhouseAdjuster.adjuster_id == Adjuster.adjuster_id",
        back_populates="inhouse_adjuster",
    )

    def __repr__(self) -> str:
        return f"<InhouseAdjuster(adjuster_id='{self.adjuster_id!s}')>"


class PublicAdjuster(Base):
    __tablename__ = "public_adjuster"

    public_adjuster_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    adjuster_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("adjuster.adjuster_id"))

    adjuster: Mapped[Adjuster | None] = relationship(
        "Adjuster",
        primaryjoin="PublicAdjuster.adjuster_id == Adjuster.adjuster_id",
        back_populates="public_adjuster",
    )

    def __repr__(self) -> str:
        return f"<PublicAdjuster(adjuster_id='{self.adjuster_id!s}')>"


class IndependentAdjuster(Base):
    __tablename__ = "independent_adjuster"

    independent_adjuster_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    adjuster_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("adjuster.adjuster_id"))

    adjuster: Mapped[Adjuster | None] = relationship(
        "Adjuster",
        primaryjoin="IndependentAdjuster.adjuster_id == Adjuster.adjuster_id",
        back_populates="independent_adjuster",
    )

    def __repr__(self) -> str:
        return f"<IndependentAdjuster(adjuster_id='{self.adjuster_id!s}')>"

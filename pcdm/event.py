from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pcdm.base import Base

if TYPE_CHECKING:
    from pcdm.policy import Event, PolicyEvent


class BusinessEvent(Base):
    __tablename__ = "business_event"

    business_event_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    event_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("event.event_id"))

    event: Mapped[Event | None] = relationship(
        "Event",
        primaryjoin="BusinessEvent.event_id == Event.event_id",
        back_populates="business_event",
    )

    def __repr__(self) -> str:
        return f"<BusinessEvent(event_id='{self.event_id!s}')>"


class LifeEvent(Base):
    __tablename__ = "life_event"

    life_event_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    event_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("event.event_id"))

    event: Mapped[Event | None] = relationship(
        "Event", primaryjoin="LifeEvent.event_id == Event.event_id", back_populates="life_event"
    )

    def __repr__(self) -> str:
        return f"<LifeEvent(event_id='{self.event_id!s}')>"


class ClaimEvent(Base):
    __tablename__ = "claim_event"

    claim_event_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    event_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("event.event_id"))

    event: Mapped[Event | None] = relationship(
        "Event", primaryjoin="ClaimEvent.event_id == Event.event_id", back_populates="claim_event"
    )

    def __repr__(self) -> str:
        return f"<ClaimEvent(event_id='{self.event_id!s}')>"


class PreQualification(Base):
    __tablename__ = "pre_qualification"

    pre_qualification_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_event_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_event.policy_event_id")
    )

    policy_event: Mapped[PolicyEvent | None] = relationship(
        "PolicyEvent",
        primaryjoin="PreQualification.policy_event_id == PolicyEvent.policy_event_id",
        back_populates="pre_qualification",
    )

    def __repr__(self) -> str:
        return f"<PreQualification(policy_event_id='{self.policy_event_id!s}')>"


class Quote(Base):
    __tablename__ = "quote"

    quote_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_event_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_event.policy_event_id")
    )

    policy_event: Mapped[PolicyEvent | None] = relationship(
        "PolicyEvent",
        primaryjoin="Quote.policy_event_id == PolicyEvent.policy_event_id",
        back_populates="quote_id",
    )

    def __repr__(self) -> str:
        return f"<Quote(policy_event_id='{self.policy_event_id!s}')>"


class Binding(Base):
    __tablename__ = "binding"

    binding_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_event_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_event.policy_event_id")
    )

    policy_event: Mapped[PolicyEvent | None] = relationship(
        "PolicyEvent",
        primaryjoin="Binding.policy_event_id == PolicyEvent.policy_event_id",
        back_populates="binding",
    )

    def __repr__(self) -> str:
        return f"<Binding(policy_event_id='{self.policy_event_id!s}')>"


class NewBusiness(Base):
    __tablename__ = "new_business"

    new_business_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_event_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_event.policy_event_id")
    )

    policy_event: Mapped[PolicyEvent | None] = relationship(
        "PolicyEvent",
        primaryjoin="NewBusiness.policy_event_id == PolicyEvent.policy_event_id",
        back_populates="new_business",
    )

    def __repr__(self) -> str:
        return f"<NewBusiness(policy_event_id='{self.policy_event_id!s}')>"


class Endorsement(Base):
    __tablename__ = "endorsement"

    endorsement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_event_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_event.policy_event_id")
    )

    policy_event: Mapped[PolicyEvent | None] = relationship(
        "PolicyEvent",
        primaryjoin="Endorsement.policy_event_id == PolicyEvent.policy_event_id",
        back_populates="endorsement",
    )

    full_term: Mapped[list[FullTerm]] = relationship(
        "FullTerm",
        primaryjoin="Endorsement.endorsement_id == FullTerm.endorsement_id",
        back_populates="endorsement",
    )

    mid_term: Mapped[list[MidTerm]] = relationship(
        "MidTerm",
        primaryjoin="Endorsement.endorsement_id == MidTerm.endorsement_id",
        back_populates="endorsement",
    )

    audit: Mapped[list[Audit]] = relationship(
        "Audit",
        primaryjoin="Endorsement.endorsement_id == Audit.endorsement_id",
        back_populates="endorsement",
    )

    def __repr__(self) -> str:
        return f"<Endorsement(policy_event_id='{self.policy_event_id!s}')>"


class FullTerm(Base):
    __tablename__ = "full_term"

    full_term_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    endorsement_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("endorsement.endorsement_id")
    )

    endorsement: Mapped[Endorsement | None] = relationship(
        "Endorsement",
        primaryjoin="FullTerm.endorsement_id == Endorsement.endorsement_id",
        back_populates="full_term",
    )

    def __repr__(self) -> str:
        return f"<FullTerm(endorsement_id='{self.endorsement_id!s}')>"


class MidTerm(Base):
    __tablename__ = "mid_term"

    mid_term_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    endorsement_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("endorsement.endorsement_id")
    )

    endorsement: Mapped[Endorsement | None] = relationship(
        "Endorsement",
        primaryjoin="MidTerm.endorsement_id == Endorsement.endorsement_id",
        back_populates="mid_term",
    )

    def __repr__(self) -> str:
        return f"<MidTerm(endorsement_id='{self.endorsement_id!s}')>"


class Audit(Base):
    __tablename__ = "audit"

    audit_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    endorsement_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("endorsement.endorsement_id")
    )

    endorsement: Mapped[Endorsement | None] = relationship(
        "Endorsement",
        primaryjoin="Audit.endorsement_id == Endorsement.endorsement_id",
        back_populates="audit",
    )

    def __repr__(self) -> str:
        return f"<Audit(endorsement_id='{self.endorsement_id!s}')>"


class Cancel(Base):
    __tablename__ = "cancel"

    cancel_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_event_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_event.policy_event_id")
    )

    policy_event: Mapped[PolicyEvent | None] = relationship(
        "PolicyEvent",
        primaryjoin="Cancel.policy_event_id == PolicyEvent.policy_event_id",
        back_populates="cancel",
    )

    pro_rata: Mapped[list[ProRata]] = relationship(
        "ProRata", primaryjoin="Cancel.cancel_id == ProRata.cancel_id", back_populates="cancel"
    )

    short_rate: Mapped[list[ShortRate]] = relationship(
        "ShortRate", primaryjoin="Cancel.cancel_id == ShortRate.cancel_id", back_populates="cancel"
    )

    flat: Mapped[list[Flat]] = relationship(
        "Flat", primaryjoin="Cancel.cancel_id == Flat.cancel_id", back_populates="cancel"
    )

    def __repr__(self) -> str:
        return f"<Cancel(policy_event_id='{self.policy_event_id!s}')>"


class ProRata(Base):
    __tablename__ = "pro_rata"

    pro_rata_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    cancel_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("cancel.cancel_id"))

    cancel: Mapped[Cancel | None] = relationship(
        "Cancel", primaryjoin="ProRata.cancel_id == Cancel.cancel_id", back_populates="pro_rata"
    )

    def __repr__(self) -> str:
        return f"<ProRata(cancel_id='{self.cancel_id!s}')>"


class ShortRate(Base):
    __tablename__ = "short_rate"

    short_rate_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    cancel_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("cancel.cancel_id"))

    cancel: Mapped[Cancel | None] = relationship(
        "Cancel", primaryjoin="ShortRate.cancel_id == Cancel.cancel_id", back_populates="short_rate"
    )

    def __repr__(self) -> str:
        return f"<ShortRate(cancel_id='{self.cancel_id!s}')>"


class Flat(Base):
    __tablename__ = "flat"

    flat_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    cancel_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("cancel.cancel_id"))

    cancel: Mapped[Cancel | None] = relationship(
        "Cancel", primaryjoin="Flat.cancel_id == Cancel.cancel_id", back_populates="flat"
    )

    def __repr__(self) -> str:
        return f"<Flat(cancel_id='{self.cancel_id!s}')>"


class Reinstatement(Base):
    __tablename__ = "reinstatement"

    reinstatement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_event_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_event.policy_event_id")
    )

    policy_event: Mapped[PolicyEvent | None] = relationship(
        "PolicyEvent",
        primaryjoin="Reinstatement.policy_event_id == PolicyEvent.policy_event_id",
        back_populates="reinstatement",
    )

    def __repr__(self) -> str:
        return f"<Reinstatement(policy_event_id='{self.policy_event_id!s}')>"


class Renewal(Base):
    __tablename__ = "renewal"

    renewal_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_event_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_event.policy_event_id")
    )

    policy_event: Mapped[PolicyEvent | None] = relationship(
        "PolicyEvent",
        primaryjoin="Renewal.policy_event_id == PolicyEvent.policy_event_id",
        back_populates="renewal",
    )

    def __repr__(self) -> str:
        return f"<Renewal(policy_event_id='{self.policy_event_id!s}')>"

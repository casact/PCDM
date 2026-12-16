from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pcdm.base import Base

if TYPE_CHECKING:
    from pcdm.claim import ClaimAmount
    from pcdm.policy import PolicyAmount


class Premium(Base):
    __tablename__ = "premium"

    premium_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_amount.policy_amount_id")
    )

    policy_amount: Mapped[PolicyAmount | None] = relationship(
        "PolicyAmount",
        primaryjoin="Premium.policy_amount_id == PolicyAmount.policy_amount_id",
        back_populates="premium",
    )

    def __repr__(self) -> str:
        return f"<Premium(policy_amount_id='{self.policy_amount_id!s}')>"


class Tax(Base):
    __tablename__ = "tax"

    tax_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_amount.policy_amount_id")
    )

    policy_amount: Mapped[PolicyAmount | None] = relationship(
        "PolicyAmount",
        primaryjoin="Tax.policy_amount_id == PolicyAmount.policy_amount_id",
        back_populates="tax",
    )

    def __repr__(self) -> str:
        return f"<Tax(policy_amount_id='{self.policy_amount_id!s}')>"


class Surcharge(Base):
    __tablename__ = "surcharge"

    surcharge_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_amount.policy_amount_id")
    )

    policy_amount: Mapped[PolicyAmount | None] = relationship(
        "PolicyAmount",
        primaryjoin="Surcharge.policy_amount_id == PolicyAmount.policy_amount_id",
        back_populates="surcharge",
    )

    def __repr__(self) -> str:
        return f"<Surcharge(policy_amount_id='{self.policy_amount_id!s}')>"


class Fee(Base):
    __tablename__ = "fee"

    fee_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_amount.policy_amount_id")
    )

    policy_amount: Mapped[PolicyAmount | None] = relationship(
        "PolicyAmount",
        primaryjoin="Fee.policy_amount_id == PolicyAmount.policy_amount_id",
        back_populates="fee",
    )

    def __repr__(self) -> str:
        return f"<Fee(policy_amount_id='{self.policy_amount_id!s}')>"


class DirectPolicyAmount(Base):
    __tablename__ = "direct_policy_amount"

    direct_policy_amount_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_amount.policy_amount_id")
    )

    policy_amount: Mapped[PolicyAmount | None] = relationship(
        "PolicyAmount",
        primaryjoin="DirectPolicyAmount.policy_amount_id == PolicyAmount.policy_amount_id",
        back_populates="direct_policy_amount",
    )

    def __repr__(self) -> str:
        return f"<DirectPolicyAmount(policy_amount_id='{self.policy_amount_id!s}')>"


class AssumedPolicyAmount(Base):
    __tablename__ = "assumed_policy_amount"

    assumed_policy_amount_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_amount.policy_amount_id")
    )

    policy_amount: Mapped[PolicyAmount | None] = relationship(
        "PolicyAmount",
        primaryjoin="AssumedPolicyAmount.policy_amount_id == PolicyAmount.policy_amount_id",
        back_populates="assumed_policy_amount",
    )

    def __repr__(self) -> str:
        return f"<AssumedPolicyAmount(policy_amount_id='{self.policy_amount_id!s}')>"


class CededPolicyAmount(Base):
    __tablename__ = "ceded_policy_amount"

    ceded_policy_amount_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_amount.policy_amount_id")
    )

    policy_amount: Mapped[PolicyAmount | None] = relationship(
        "PolicyAmount",
        primaryjoin="CededPolicyAmount.policy_amount_id == PolicyAmount.policy_amount_id",
        back_populates="ceded_policy_amount",
    )

    def __repr__(self) -> str:
        return f"<CededPolicyAmount(policy_amount_id='{self.policy_amount_id!s}')>"


class CreditPolicyAmount(Base):
    __tablename__ = "credit_policy_amount"

    credit_policy_amount_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_amount.policy_amount_id")
    )

    policy_amount: Mapped[PolicyAmount | None] = relationship(
        "PolicyAmount",
        primaryjoin="CreditPolicyAmount.policy_amount_id == PolicyAmount.policy_amount_id",
        back_populates="credit_policy_amount",
    )

    def __repr__(self) -> str:
        return f"<CreditPolicyAmount(policy_amount_id='{self.policy_amount_id!s}')>"


class DebitPolicyAmount(Base):
    __tablename__ = "debit_policy_amount"

    debit_policy_amount_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    policy_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy_amount.policy_amount_id")
    )

    policy_amount: Mapped[PolicyAmount | None] = relationship(
        "PolicyAmount",
        primaryjoin="DebitPolicyAmount.policy_amount_id == PolicyAmount.policy_amount_id",
        back_populates="debit_policy_amount",
    )

    def __repr__(self) -> str:
        return f"<DebitPolicyAmount(policy_amount_id='{self.policy_amount_id!s}')>"


class CreditClaimAmount(Base):
    __tablename__ = "credit_claim_amount"

    credit_claim_amount_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_amount.claim_amount_id")
    )

    claim_amount: Mapped[ClaimAmount | None] = relationship(
        "ClaimAmount",
        primaryjoin="CreditClaimAmount.claim_amount_id == ClaimAmount.claim_amount_id",
        back_populates="credit_claim_amount",
    )

    def __repr__(self) -> str:
        return f"<CreditClaimAmount(claim_amount_id='{self.claim_amount_id!s}')>"


class DebitClaimAmount(Base):
    __tablename__ = "debit_claim_amount"

    debit_claim_amount_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_amount.claim_amount_id")
    )

    claim_amount: Mapped[ClaimAmount | None] = relationship(
        "ClaimAmount",
        primaryjoin="DebitClaimAmount.claim_amount_id == ClaimAmount.claim_amount_id",
        back_populates="debit_claim_amount",
    )

    def __repr__(self) -> str:
        return f"<DebitClaimAmount(claim_amount_id='{self.claim_amount_id!s}')>"


class DirectClaimAmount(Base):
    __tablename__ = "direct_claim_amount"

    direct_claim_amount_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_amount.claim_amount_id")
    )

    claim_amount: Mapped[ClaimAmount | None] = relationship(
        "ClaimAmount",
        primaryjoin="DirectClaimAmount.claim_amount_id == ClaimAmount.claim_amount_id",
        back_populates="direct_claim_amount",
    )

    def __repr__(self) -> str:
        return f"<DirectClaimAmount(claim_amount_id='{self.claim_amount_id!s}')>"


class AssumedClaimAmount(Base):
    __tablename__ = "assumed_claim_amount"

    assumed_claim_amount_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_amount.claim_amount_id")
    )

    claim_amount: Mapped[ClaimAmount | None] = relationship(
        "ClaimAmount",
        primaryjoin="AssumedClaimAmount.claim_amount_id == ClaimAmount.claim_amount_id",
        back_populates="assumed_claim_amount",
    )

    def __repr__(self) -> str:
        return f"<AssumedClaimAmount(claim_amount_id='{self.claim_amount_id!s}')>"


class CededClaimAmount(Base):
    __tablename__ = "ceded_claim_amount"

    ceded_claim_amount_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_amount.claim_amount_id")
    )

    claim_amount: Mapped[ClaimAmount | None] = relationship(
        "ClaimAmount",
        primaryjoin="CededClaimAmount.claim_amount_id == ClaimAmount.claim_amount_id",
        back_populates="ceded_claim_amount",
    )

    def __repr__(self) -> str:
        return f"<CededClaimAmount(claim_amount_id='{self.claim_amount_id!s}')>"


class ClaimReserve(Base):
    __tablename__ = "claim_reserve"

    claim_reserve_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_amount.claim_amount_id")
    )

    claim_amount: Mapped[ClaimAmount | None] = relationship(
        "ClaimAmount",
        primaryjoin="ClaimReserve.claim_amount_id == ClaimAmount.claim_amount_id",
        back_populates="claim_reserve",
    )

    loss_reserve: Mapped[list[LossReserve]] = relationship(
        "LossReserve",
        primaryjoin="ClaimReserve.claim_reserve_id == LossReserve.claim_reserve_id",
        back_populates="claim_reserve",
    )

    expense_reserve: Mapped[list[ExpenseReserve]] = relationship(
        "ExpenseReserve",
        primaryjoin="ClaimReserve.claim_reserve_id == ExpenseReserve.claim_reserve_id",
        back_populates="claim_reserve",
    )

    def __repr__(self) -> str:
        return f"<ClaimReserve(claim_amount_id='{self.claim_amount_id!s}')>"


class LossReserve(Base):
    __tablename__ = "loss_reserve"

    loss_reserve_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_reserve_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_reserve.claim_reserve_id")
    )

    claim_reserve: Mapped[ClaimReserve | None] = relationship(
        "ClaimReserve",
        primaryjoin="LossReserve.claim_reserve_id == ClaimReserve.claim_reserve_id",
        back_populates="loss_reserve",
    )

    def __repr__(self) -> str:
        return f"<LossReserve(claim_reserve_id='{self.claim_reserve_id!s}')>"


class ExpenseReserve(Base):
    __tablename__ = "expense_reserve"

    expense_reserve_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_reserve_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_reserve.claim_reserve_id")
    )

    claim_reserve: Mapped[ClaimReserve | None] = relationship(
        "ClaimReserve",
        primaryjoin="ExpenseReserve.claim_reserve_id == ClaimReserve.claim_reserve_id",
        back_populates="expense_reserve",
    )

    def __repr__(self) -> str:
        return f"<ExpenseReserve(claim_reserve_id='{self.claim_reserve_id!s}')>"


class ClaimPayment(Base):
    __tablename__ = "claim_payment"

    claim_payment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_amount.claim_amount_id")
    )

    claim_amount: Mapped[ClaimAmount | None] = relationship(
        "ClaimAmount",
        primaryjoin="ClaimPayment.claim_amount_id == ClaimAmount.claim_amount_id",
        back_populates="claim_payment",
    )

    loss_payment: Mapped[list[LossPayment]] = relationship(
        "LossPayment",
        primaryjoin="ClaimPayment.claim_payment_id == LossPayment.claim_payment_id",
        back_populates="claim_payment",
    )

    expense_payment: Mapped[list[ExpensePayment]] = relationship(
        "ExpensePayment",
        primaryjoin="ClaimPayment.claim_payment_id == ExpensePayment.claim_payment_id",
        back_populates="claim_payment",
    )

    def __repr__(self) -> str:
        return f"<ClaimPayment(claim_amount_id='{self.claim_amount_id!s}')>"


class LossPayment(Base):
    __tablename__ = "loss_payment"

    loss_payment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_payment_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_payment.claim_payment_id")
    )

    claim_payment: Mapped[ClaimPayment | None] = relationship(
        "ClaimPayment",
        primaryjoin="LossPayment.claim_payment_id == ClaimPayment.claim_payment_id",
        back_populates="loss_payment",
    )

    def __repr__(self) -> str:
        return f"<LossPayment(claim_payment_id='{self.claim_payment_id!s}')>"


class ExpensePayment(Base):
    __tablename__ = "expense_payment"

    expense_payment_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_payment_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_payment.claim_payment_id")
    )

    claim_payment: Mapped[ClaimPayment | None] = relationship(
        "ClaimPayment",
        primaryjoin="ExpensePayment.claim_payment_id == ClaimPayment.claim_payment_id",
        back_populates="expense_payment",
    )

    def __repr__(self) -> str:
        return f"<ExpensePayment(claim_payment_id='{self.claim_payment_id!s}')>"


class Recovery(Base):
    __tablename__ = "recovery"

    recovery_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    claim_amount_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("claim_amount.claim_amount_id")
    )

    claim_amount: Mapped[ClaimAmount | None] = relationship(
        "ClaimAmount",
        primaryjoin="Recovery.claim_amount_id == ClaimAmount.claim_amount_id",
        back_populates="recovery",
    )

    loss_recovery: Mapped[list[LossRecovery]] = relationship(
        "LossRecovery",
        primaryjoin="Recovery.recovery_id == LossRecovery.recovery_id",
        back_populates="recovery",
    )

    salvage: Mapped[list[Salvage]] = relationship(
        "Salvage",
        primaryjoin="Recovery.recovery_id == Salvage.recovery_id",
        back_populates="recovery",
    )

    reinsurance_recovery: Mapped[list[ResinsuranceRecovery]] = relationship(
        "ResinsuranceRecovery",
        primaryjoin="Recovery.recovery_id == ResinsuranceRecovery.recovery_id",
        back_populates="recovery",
    )

    expense_recovery: Mapped[list[ExpenseRecovery]] = relationship(
        "ExpenseRecovery",
        primaryjoin="Recovery.recovery_id == ExpenseRecovery.recovery_id",
        back_populates="recovery",
    )

    deductible_recovery: Mapped[list[DeductibleRecovery]] = relationship(
        "DeductibleRecovery",
        primaryjoin="Recovery.recovery_id == DeductibleRecovery.recovery_id",
        back_populates="recovery",
    )

    subrogation: Mapped[list[Subrogation]] = relationship(
        "Subrogation",
        primaryjoin="Recovery.recovery_id == Subrogation.recovery_id",
        back_populates="recovery",
    )

    def __repr__(self) -> str:
        return f"<Recovery(claim_amount_id='{self.claim_amount_id!s}')>"


class LossRecovery(Base):
    __tablename__ = "loss_recovery"

    loss_recovery_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    recovery_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("recovery.recovery_id"))

    recovery: Mapped[Recovery | None] = relationship(
        "Recovery",
        primaryjoin="LossRecovery.recovery_id == Recovery.recovery_id",
        back_populates="loss_recovery",
    )

    def __repr__(self) -> str:
        return f"<LossRecovery(recovery_id='{self.recovery_id!s}')>"


class Salvage(Base):
    __tablename__ = "salvage"

    salvage_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    recovery_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("recovery.recovery_id"))

    recovery: Mapped[Recovery | None] = relationship(
        "Recovery",
        primaryjoin="Salvage.recovery_id == Recovery.recovery_id",
        back_populates="salvage",
    )

    def __repr__(self) -> str:
        return f"<Salvage(recovery_id='{self.recovery_id!s}')>"


class ResinsuranceRecovery(Base):
    __tablename__ = "reinsurance_recovery"

    reinsurance_recovery_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    recovery_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("recovery.recovery_id"))

    recovery: Mapped[Recovery | None] = relationship(
        "Recovery",
        primaryjoin="ResinsuranceRecovery.recovery_id == Recovery.recovery_id",
        back_populates="reinsurance_recovery",
    )

    def __repr__(self) -> str:
        return f"<ResinsuranceRecovery(recovery_id='{self.recovery_id!s}')>"


class ExpenseRecovery(Base):
    __tablename__ = "expense_recovery"

    expense_recovery_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    recovery_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("recovery.recovery_id"))

    recovery: Mapped[Recovery | None] = relationship(
        "Recovery",
        primaryjoin="ExpenseRecovery.recovery_id == Recovery.recovery_id",
        back_populates="expense_recovery",
    )

    def __repr__(self) -> str:
        return f"<ExpenseRecovery(recovery_id='{self.recovery_id!s}')>"


class DeductibleRecovery(Base):
    __tablename__ = "deductible_recovery"

    deductible_recovery_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    recovery_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("recovery.recovery_id"))

    recovery: Mapped[Recovery | None] = relationship(
        "Recovery",
        primaryjoin="DeductibleRecovery.recovery_id == Recovery.recovery_id",
        back_populates="deductible_recovery",
    )

    def __repr__(self) -> str:
        return f"<DeductibleRecovery(recovery_id='{self.recovery_id!s}')>"


class Subrogation(Base):
    __tablename__ = "subrogation"

    subrogation_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    recovery_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("recovery.recovery_id"))

    recovery: Mapped[Recovery | None] = relationship(
        "Recovery",
        primaryjoin="Subrogation.recovery_id == Recovery.recovery_id",
        back_populates="subrogation",
    )

    def __repr__(self) -> str:
        return f"<Subrogation(recovery_id='{self.recovery_id!s}')>"

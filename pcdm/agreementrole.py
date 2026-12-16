from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pcdm.base import Base

if TYPE_CHECKING:
    from pcdm.account import AgreementRole, Provider
    from pcdm.party import PartyRole


class Buyer(Base):
    __tablename__ = "buyer"

    buyer_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    provider_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("provider.provider_id"))

    provider: Mapped[Provider | None] = relationship(
        "Provider", primaryjoin="Buyer.provider_id == Provider.provider_id", back_populates="buyer"
    )

    def __repr__(self) -> str:
        return f"<Buyer(provider_id='{self.provider_id!s}')>"


class HealthCareProvider(Base):
    __tablename__ = "health_care_provider"

    health_care_provider_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    provider_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("provider.provider_id"))

    provider: Mapped[Provider | None] = relationship(
        "Provider",
        primaryjoin="HealthCareProvider.provider_id == Provider.provider_id",
        back_populates="health_care_provider",
    )

    def __repr__(self) -> str:
        return f"<HealthCareProvider(provider_id='{self.provider_id!s}', )>"


class ThirdPartyAdministrator(Base):
    __tablename__ = "third_party_administrator"

    third_party_administrator_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    provider_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("provider.provider_id"))

    provider: Mapped[Provider | None] = relationship(
        "Provider",
        primaryjoin="ThirdPartyAdministrator.provider_id == Provider.provider_id",
        back_populates="third_party_administrator",
    )

    def __repr__(self) -> str:
        return f"<ThirdPartyAdministrator(provider_id='{self.provider_id!s}')>"


class MutualFundProvider(Base):
    __tablename__ = "mutual_fund_provider"

    mutual_fund_provider_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    provider_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("provider.provider_id"))

    provider: Mapped[Provider | None] = relationship(
        "Provider",
        primaryjoin="MutualFundProvider.provider_id == Provider.provider_id",
        back_populates="mutual_fund_provider",
    )

    def __repr__(self) -> str:
        return f"<MutualFundProvider(provider_id='{self.provider_id!s}')>"


class LegalAdviser(Base):
    __tablename__ = "legal_adviser"

    legal_adviser_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    provider_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("provider.provider_id"))

    provider: Mapped[Provider | None] = relationship(
        "Provider",
        primaryjoin="LegalAdviser.provider_id == Provider.provider_id",
        back_populates="legal_adviser",
    )

    def __repr__(self) -> str:
        return f"<LegalAdviser(provider_id='{self.provider_id!s}')>"


class Contractor(Base):
    __tablename__ = "contractor"

    contractor_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    provider_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("provider.provider_id"))

    provider: Mapped[Provider | None] = relationship(
        "Provider",
        primaryjoin="Contractor.provider_id == Provider.provider_id",
        back_populates="contractor",
    )

    subcontractor: Mapped[list[Subcontractor]] = relationship(
        "Subcontractor",
        primaryjoin="Contractor.contractor_id == Subcontractor.contractor_id",
        back_populates="contractor",
    )

    def __repr__(self) -> str:
        return f"<Contractor(provider_id='{self.provider_id!s}')>"


class Subcontractor(Base):
    __tablename__ = "subcontractor"

    subcontractor_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    contractor_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("contractor.contractor_id")
    )

    contractor: Mapped[Contractor | None] = relationship(
        "Contractor",
        primaryjoin="Subcontractor.contractor_id == Contractor.contractor_id",
        back_populates="subcontractor",
    )

    def __repr__(self) -> str:
        return f"<Subcontractor(contractor_id='{self.contractor_id!s}')>"


class Auditor(Base):
    __tablename__ = "auditor"

    auditor_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    provider_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("provider.provider_id"))

    provider: Mapped[Provider | None] = relationship(
        "Provider",
        primaryjoin="Auditor.provider_id == Provider.provider_id",
        back_populates="auditor",
    )

    premium_auditor: Mapped[list[PremiumAuditor]] = relationship(
        "PremiumAuditor",
        primaryjoin="Auditor.auditor_id == PremiumAuditor.auditor_id",
        back_populates="auditor",
    )

    def __repr__(self) -> str:
        return f"<Auditor(provider_id='{self.provider_id!s}')>"


class PremiumAuditor(Base):
    __tablename__ = "premium_auditor"

    premium_auditor_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    auditor_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("auditor.auditor_id"))

    auditor: Mapped[Auditor | None] = relationship(
        "Auditor",
        primaryjoin="PremiumAuditor.auditor_id == Auditor.auditor_id",
        back_populates="premium_auditor",
    )

    def __repr__(self) -> str:
        return f"<PremiumAuditor(auditor_id='{self.auditor_id!s}')>"


class StaffRole(Base):
    __tablename__ = "staff_role"

    staff_role_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="StaffRole.party_role_code == PartyRole.party_role_code",
        back_populates="staff_role",
    )

    accountability: Mapped[list[Accountability]] = relationship(
        "Accountability",
        primaryjoin="StaffRole.staff_role_id == Accountability.staff_role_id",
        back_populates="staff_role",
    )

    manager: Mapped[list[Manager]] = relationship(
        "Manager",
        primaryjoin="StaffRole.staff_role_id == Manager.staff_role_id",
        back_populates="staff_role",
    )

    team_leader: Mapped[list[TeamLeader]] = relationship(
        "TeamLeader",
        primaryjoin="StaffRole.staff_role_id == TeamLeader.staff_role_id",
        back_populates="staff_role",
    )

    team_member: Mapped[list[TeamMember]] = relationship(
        "TeamMember",
        primaryjoin="StaffRole.staff_role_id == TeamMember.staff_role_id",
        back_populates="staff_role",
    )

    def __repr__(self) -> str:
        return f"<StaffRole(party_role_code='{self.party_role_code!s}')>"


class Accountability(Base):
    __tablename__ = "accountability"

    accountability_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    staff_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("staff_role.staff_role_id")
    )

    staff_role: Mapped[StaffRole | None] = relationship(
        "StaffRole",
        primaryjoin="Accountability.staff_role_id == StaffRole.staff_role_id",
        back_populates="accountability",
    )

    def __repr__(self) -> str:
        return f"<Accountability(staff_role_id='{self.staff_role_id!s}')>"


class Manager(Base):
    __tablename__ = "manager"

    manager_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    staff_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("staff_role.staff_role_id")
    )

    staff_role: Mapped[StaffRole | None] = relationship(
        "StaffRole",
        primaryjoin="Manager.staff_role_id == StaffRole.staff_role_id",
        back_populates="manager",
    )

    def __repr__(self) -> str:
        return f"<Manager(staff_role_id='{self.staff_role_id!s}')>"


class TeamLeader(Base):
    __tablename__ = "team_leader"

    team_leader_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    staff_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("staff_role.staff_role_id")
    )

    staff_role: Mapped[StaffRole | None] = relationship(
        "StaffRole",
        primaryjoin="TeamLeader.staff_role_id == StaffRole.staff_role_id",
        back_populates="team_leader",
    )

    def __repr__(self) -> str:
        return f"<TeamLeader(staff_role_id='{self.staff_role_id!s}')>"


class TeamMember(Base):
    __tablename__ = "team_member"

    team_member_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    staff_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("staff_role.staff_role_id")
    )

    staff_role: Mapped[StaffRole | None] = relationship(
        "StaffRole",
        primaryjoin="TeamMember.staff_role_id == StaffRole.staff_role_id",
        back_populates="team_member",
    )

    def __repr__(self) -> str:
        return f"<TeamMember(staff_role_id='{self.staff_role_id!s}')>"


class Producer(Base):
    __tablename__ = "producer"

    producer_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("agreement_role.agreement_role_id")
    )

    agreement_role: Mapped[AgreementRole | None] = relationship(
        "AgreementRole",
        primaryjoin="Producer.agreement_role_id == AgreementRole.agreement_role_id",
        back_populates="producer",
    )

    agent: Mapped[list[Agent]] = relationship(
        "Agent", primaryjoin="Producer.producer_id == Agent.producer_id", back_populates="producer"
    )

    broker: Mapped[list[Broker]] = relationship(
        "Broker",
        primaryjoin="Producer.producer_id == Broker.producer_id",
        back_populates="producer",
    )

    managing_general_agent: Mapped[list[ManagingGeneralAgent]] = relationship(
        "ManagingGeneralAgent",
        primaryjoin="Producer.producer_id == ManagingGeneralAgent.producer_id",
        back_populates="producer",
    )

    def __repr__(self) -> str:
        return f"<Producer(agreement_role_id='{self.agreement_role_id!s}')>"


class Agent(Base):
    __tablename__ = "agent"

    agent_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    producer_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("producer.producer_id"))

    producer: Mapped[Producer | None] = relationship(
        "Producer", primaryjoin="Agent.producer_id == Producer.producer_id", back_populates="agent"
    )

    def __repr__(self) -> str:
        return f"<Agent(producer_id='{self.producer_id!s}')>"


class Broker(Base):
    __tablename__ = "broker"

    broker_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    producer_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("producer.producer_id"))

    producer: Mapped[Producer | None] = relationship(
        "Producer",
        primaryjoin="Broker.producer_id == Producer.producer_id",
        back_populates="broker",
    )

    def __repr__(self) -> str:
        return f"<Broker(producer_id='{self.producer_id!s}')>"


class ManagingGeneralAgent(Base):
    __tablename__ = "managing_general_agent"

    managing_general_agent_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    producer_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("producer.producer_id"))

    producer: Mapped[Producer | None] = relationship(
        "Producer",
        primaryjoin="ManagingGeneralAgent.producer_id == Producer.producer_id",
        back_populates="managing_general_agent",
    )

    def __repr__(self) -> str:
        return f"<ManagingGeneralAgent(producer_id='{self.producer_id!s}')>"


class Supplier(Base):
    __tablename__ = "supplier"

    supplier_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("agreement_role.agreement_role_id")
    )

    agreement_role: Mapped[AgreementRole | None] = relationship(
        "AgreementRole",
        primaryjoin="Supplier.agreement_role_id == AgreementRole.agreement_role_id",
        back_populates="supplier",
    )

    def __repr__(self) -> str:
        return f"<Supplier(agreement_role_id='{self.agreement_role_id!s}')>"


class ChannelRole(Base):
    __tablename__ = "channel_role"

    channel_role_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("agreement_role.agreement_role_id")
    )

    agreement_role: Mapped[AgreementRole | None] = relationship(
        "AgreementRole",
        primaryjoin="ChannelRole.agreement_role_id == AgreementRole.agreement_role_id",
        back_populates="channel_role",
    )

    def __repr__(self) -> str:
        return f"<ChannelRole(agreement_role_id='{self.agreement_role_id!s}')>"


class ServiceProvider(Base):
    __tablename__ = "service_provider"

    service_provider_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("agreement_role.agreement_role_id")
    )

    agreement_role: Mapped[AgreementRole | None] = relationship(
        "AgreementRole",
        primaryjoin="ServiceProvider.agreement_role_id == AgreementRole.agreement_role_id",
        back_populates="service_provider",
    )

    def __repr__(self) -> str:
        return f"<ServiceProvider(agreement_role_id='{self.agreement_role_id!s}')>"


class FinancialInterestRole(Base):
    __tablename__ = "financial_interest_role"

    financial_interest_role_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("agreement_role.agreement_role_id")
    )

    agreement_role: Mapped[AgreementRole | None] = relationship(
        "AgreementRole",
        primaryjoin="FinancialInterestRole.agreement_role_id == AgreementRole.agreement_role_id",
        back_populates="financial_interest_role",
    )

    insured: Mapped[list[Insured]] = relationship(
        "Insured",
        primaryjoin="FinancialInterestRole.financial_interest_role_id == Insured.financial_interest_role_id",
        back_populates="financial_interest_role",
    )

    insurer: Mapped[list[Insurer]] = relationship(
        "Insurer",
        primaryjoin="FinancialInterestRole.financial_interest_role_id == Insurer.financial_interest_role_id",
        back_populates="financial_interest_role",
    )

    additional_interest: Mapped[list[AdditionalInterest]] = relationship(
        "AdditionalInterest",
        primaryjoin="FinancialInterestRole.financial_interest_role_id == AdditionalInterest.financial_interest_role_id",
        back_populates="financial_interest_role",
    )

    def __repr__(self) -> str:
        return f"<FinancialInterestRole(agreement_role_id='{self.agreement_role_id!s}')>"


class Insured(Base):
    __tablename__ = "insured"

    insured_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    financial_interest_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("financial_interest_role.financial_interest_role_id")
    )

    financial_interest_role: Mapped[FinancialInterestRole | None] = relationship(
        "FinancialInterestRole",
        primaryjoin="Insured.financial_interest_role_id == FinancialInterestRole.financial_interest_role_id",
        back_populates="insured",
    )

    def __repr__(self) -> str:
        return f"<Insured(financial_interest_role_id='{self.financial_interest_role_id!s}')>"


class Insurer(Base):
    __tablename__ = "insurer"

    insurer_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    financial_interest_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("financial_interest_role.financial_interest_role_id")
    )

    financial_interest_role: Mapped[FinancialInterestRole | None] = relationship(
        "FinancialInterestRole",
        primaryjoin="Insurer.financial_interest_role_id == FinancialInterestRole.financial_interest_role_id",
        back_populates="insurer",
    )

    def __repr__(self) -> str:
        return f"<Insurer(financial_interest_role_id='{self.financial_interest_role_id!s}')>"


class AdditionalInterest(Base):
    __tablename__ = "additional_interest"

    additional_interest_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    financial_interest_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("financial_interest_role.financial_interest_role_id")
    )

    financial_interest_role: Mapped[FinancialInterestRole | None] = relationship(
        "FinancialInterestRole",
        primaryjoin="AdditionalInterest.financial_interest_role_id == FinancialInterestRole.financial_interest_role_id",
        back_populates="additional_interest",
    )

    def __repr__(self) -> str:
        return (
            "<AdditionalInterest("
            f"financial_interest_role_id='{self.financial_interest_role_id!s}')>"
        )

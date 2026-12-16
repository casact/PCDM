from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pcdm.base import Base

if TYPE_CHECKING:
    from pcdm.agreementrole import (
        Auditor,
        Buyer,
        ChannelRole,
        Contractor,
        FinancialInterestRole,
        HealthCareProvider,
        LegalAdviser,
        MutualFundProvider,
        Producer,
        ServiceProvider,
        Supplier,
        ThirdPartyAdministrator,
    )
    from pcdm.claimrole import Attorney
    from pcdm.party import Agreement, GeographicLocation, Party, PartyRole
    from pcdm.policy import (
        PolicyAmount,
        PolicyCoverageDetail,
        PolicyCoveragePart,
        PolicyEvent,
        PolicyForm,
        PolicyRelationship,
    )
    from pcdm.staffing import ConsultantContract, EmploymentAgreement, ThirdPartyStaffingAgreement


class AccountPartyRole(Base):
    __tablename__ = "account_party_role"

    account_party_role_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    account_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("account.account_id"))

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    party_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("party.party_id"))

    account: Mapped[Account | None] = relationship(
        "Account",
        primaryjoin="AccountPartyRole.account_id == Account.account_id",
        back_populates="account_party_role",
    )

    party: Mapped[Party | None] = relationship(
        "Party",
        primaryjoin="AccountPartyRole.party_id == Party.party_id",
        back_populates="account_party_role",
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="AccountPartyRole.party_role_code == PartyRole.party_role_code",
        back_populates="account_party_role",
    )

    def __repr__(self) -> str:
        return (
            f"<AccountPartyRole(account_id='{self.account_id!s}', "
            f"party_id='{self.party_id!s}', "
            f"party_role_code='{self.party_role_code!s}')>"
        )


class Account(Base):
    __tablename__ = "account"

    account_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    account_type_code: Mapped[int | None] = mapped_column(Integer)

    account_name: Mapped[str | None] = mapped_column(String)

    account_party_role: Mapped[list[AccountPartyRole]] = relationship(
        "AccountPartyRole",
        primaryjoin="Account.account_id == AccountPartyRole.account_id",
        back_populates="account",
    )

    account_agreement: Mapped[list[AccountAgreement]] = relationship(
        "AccountAgreement",
        primaryjoin="Account.account_id == AccountAgreement.account_id",
        back_populates="account",
    )

    insured_account: Mapped[list[InsuredAccount]] = relationship(
        "InsuredAccount",
        primaryjoin="Account.account_id == InsuredAccount.account_id",
        back_populates="account",
    )

    def __repr__(self) -> str:
        return (
            f"<Account(account_type_code='{self.account_type_code!s}', "
            f"account_name='{self.account_name!s}')>"
        )


class AccountAgreement(Base):
    __tablename__ = "account_agreement"

    account_agreement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    account_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("account.account_id"))

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    account: Mapped[Account | None] = relationship(
        "Account",
        primaryjoin="AccountAgreement.account_id == Account.account_id",
        back_populates="account_agreement",
    )

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="AccountAgreement.agreement_id == Agreement.agreement_id",
        back_populates="account_agreement",
    )

    def __repr__(self) -> str:
        return (
            f"<AccountAgreement(account_id='{self.account_id!s}', "
            f"agreement_id='{self.agreement_id!s}' )>"
        )


class InsuredAccount(Base):
    __tablename__ = "insured_account"

    insured_account_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    account_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("account.account_id"))

    account: Mapped[Account | None] = relationship(
        "Account",
        primaryjoin="InsuredAccount.account_id == Account.account_id",
        back_populates="insured_account",
    )

    def __repr__(self) -> str:
        return f"<InsuredAccount(account_id='{self.account_id!s}')>"


class Provider(Base):
    __tablename__ = "provider"

    provider_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    party_role_code: Mapped[str | None] = mapped_column(
        String, ForeignKey("party_role.party_role_code")
    )

    party_role: Mapped[PartyRole | None] = relationship(
        "PartyRole",
        primaryjoin="Provider.party_role_code == PartyRole.party_role_code",
        back_populates="provider",
    )

    financial_service: Mapped[list[FinancialService]] = relationship(
        "FinancialService",
        primaryjoin="Provider.provider_id == FinancialService.provider_id",
        back_populates="provider",
    )

    agreement_role: Mapped[list[AgreementRole]] = relationship(
        "AgreementRole",
        primaryjoin="Provider.provider_id == AgreementRole.provider_id",
        back_populates="provider",
    )

    account_role: Mapped[list[AccountRole]] = relationship(
        "AccountRole",
        primaryjoin="Provider.provider_id == AccountRole.provider_id",
        back_populates="provider",
    )

    buyer: Mapped[list[Buyer]] = relationship(
        "Buyer", primaryjoin="Provider.provider_id == Buyer.provider_id", back_populates="provider"
    )

    health_care_provider: Mapped[list[HealthCareProvider]] = relationship(
        "HealthCareProvider",
        primaryjoin="Provider.provider_id == HealthCareProvider.provider_id",
        back_populates="provider",
    )

    third_party_administrator: Mapped[list[ThirdPartyAdministrator]] = relationship(
        "ThirdPartyAdministrator",
        primaryjoin="Provider.provider_id == ThirdPartyAdministrator.provider_id",
        back_populates="provider",
    )

    mutual_fund_provider: Mapped[list[MutualFundProvider]] = relationship(
        "MutualFundProvider",
        primaryjoin="Provider.provider_id == MutualFundProvider.provider_id",
        back_populates="provider",
    )

    legal_adviser: Mapped[list[LegalAdviser]] = relationship(
        "LegalAdviser",
        primaryjoin="Provider.provider_id == LegalAdviser.provider_id",
        back_populates="provider",
    )

    contractor: Mapped[list[Contractor]] = relationship(
        "Contractor",
        primaryjoin="Provider.provider_id == Contractor.provider_id",
        back_populates="provider",
    )

    auditor: Mapped[list[Auditor]] = relationship(
        "Auditor",
        primaryjoin="Provider.provider_id == Auditor.provider_id",
        back_populates="provider",
    )

    attorney: Mapped[list[Attorney]] = relationship(
        "Attorney",
        primaryjoin="Provider.provider_id == Attorney.provider_id",
        back_populates="provider",
    )

    def __repr__(self) -> str:
        return f"<Provider(party_role_code='{self.party_role_code!s}')>"


class AccountRole(Base):
    __tablename__ = "account_role"

    account_role_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    provider_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("provider.provider_id"))

    provider: Mapped[Provider | None] = relationship(
        "Provider",
        primaryjoin="AccountRole.provider_id == Provider.provider_id",
        back_populates="account_role",
    )

    prospect: Mapped[list[Prospect]] = relationship(
        "Prospect",
        primaryjoin="AccountRole.account_role_id == Prospect.account_role_id",
        back_populates="account_role",
    )

    customer: Mapped[list[Customer]] = relationship(
        "Customer",
        primaryjoin="AccountRole.account_role_id == Customer.account_role_id",
        back_populates="account_role",
    )

    def __repr__(self) -> str:
        return f"<AccountRole(provider_id='{self.provider_id!s}')>"


class AgreementRole(Base):
    __tablename__ = "agreement_role"

    agreement_role_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    provider_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("provider.provider_id"))

    provider: Mapped[Provider | None] = relationship(
        "Provider",
        primaryjoin="AgreementRole.provider_id == Provider.provider_id",
        back_populates="agreement_role",
    )

    producer: Mapped[list[Producer]] = relationship(
        "Producer",
        primaryjoin="AgreementRole.agreement_role_id == Producer.agreement_role_id",
        back_populates="agreement_role",
    )

    supplier: Mapped[list[Supplier]] = relationship(
        "Supplier",
        primaryjoin="AgreementRole.agreement_role_id == Supplier.agreement_role_id",
        back_populates="agreement_role",
    )

    channel_role: Mapped[list[ChannelRole]] = relationship(
        "ChannelRole",
        primaryjoin="AgreementRole.agreement_role_id == ChannelRole.agreement_role_id",
        back_populates="agreement_role",
    )

    service_provider: Mapped[list[ServiceProvider]] = relationship(
        "ServiceProvider",
        primaryjoin="AgreementRole.agreement_role_id == ServiceProvider.agreement_role_id",
        back_populates="agreement_role",
    )

    financial_interest_role: Mapped[list[FinancialInterestRole]] = relationship(
        "FinancialInterestRole",
        primaryjoin="AgreementRole.agreement_role_id == FinancialInterestRole.agreement_role_id",
        back_populates="agreement_role",
    )

    def __repr__(self) -> str:
        return f"<AgreementRole(provider_id='{self.provider_id!s}')>"


class FinancialService(Base):
    __tablename__ = "financial_service"

    financial_service_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    provider_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("provider.provider_id"))

    provider: Mapped[Provider | None] = relationship(
        "Provider",
        primaryjoin="FinancialService.provider_id == Provider.provider_id",
        back_populates="financial_service",
    )

    financial_adviser: Mapped[list[FinancialAdviser]] = relationship(
        "FinancialAdviser",
        primaryjoin="FinancialService.financial_service_id == FinancialAdviser.financial_service_id",
        back_populates="financial_service",
    )

    financial_analyst: Mapped[list[FinancialAnalyst]] = relationship(
        "FinancialAnalyst",
        primaryjoin="FinancialService.financial_service_id == FinancialAnalyst.financial_service_id",
        back_populates="financial_service",
    )

    account_provider: Mapped[list[AccountProvider]] = relationship(
        "AccountProvider",
        primaryjoin="FinancialService.financial_service_id == AccountProvider.financial_service_id",
        back_populates="financial_service",
    )

    def __repr__(self) -> str:
        return f"<FinancialService(provider_id='{self.provider_id!s}')>"


class FinancialAdviser(Base):
    __tablename__ = "financial_adviser"

    financial_adviser_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    financial_service_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("financial_service.financial_service_id")
    )

    financial_service: Mapped[FinancialService | None] = relationship(
        "FinancialService",
        primaryjoin="FinancialAdviser.financial_service_id == FinancialService.financial_service_id",
        back_populates="financial_adviser",
    )

    def __repr__(self) -> str:
        return f"<FinancialAdviser(financial_service_id='{self.financial_service_id!s}')>"


class FinancialAnalyst(Base):
    __tablename__ = "financial_analyst"

    financial_analyst_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    financial_service_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("financial_service.financial_service_id")
    )

    financial_service: Mapped[FinancialService | None] = relationship(
        "FinancialService",
        primaryjoin="FinancialAnalyst.financial_service_id == FinancialService.financial_service_id",
        back_populates="financial_analyst",
    )

    def __repr__(self) -> str:
        return f"<FinancialAnalyst(financial_service_id='{self.financial_service_id!s}')>"


class AccountProvider(Base):
    __tablename__ = "account_provider"

    account_provider_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    financial_service_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("financial_service.financial_service_id")
    )

    financial_service: Mapped[FinancialService | None] = relationship(
        "FinancialService",
        primaryjoin="AccountProvider.financial_service_id == FinancialService.financial_service_id",
        back_populates="account_provider",
    )

    def __repr__(self) -> str:
        return f"<AccountProvider(financial_service_id='{self.financial_service_id!s}')>"


class Prospect(Base):
    __tablename__ = "prospect"

    prospect_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    account_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("account_role.account_role_id")
    )

    account_role: Mapped[AccountRole | None] = relationship(
        "AccountRole",
        primaryjoin="Prospect.account_role_id == AccountRole.account_role_id",
        back_populates="prospect",
    )

    def __repr__(self) -> str:
        return f"<Prospect(account_role_id='{self.account_role_id!s}')>"


class Customer(Base):
    __tablename__ = "customer"

    prospect_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    account_role_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("account_role.account_role_id")
    )

    account_role: Mapped[AccountRole | None] = relationship(
        "AccountRole",
        primaryjoin="Customer.account_role_id == AccountRole.account_role_id",
        back_populates="customer",
    )

    def __repr__(self) -> str:
        return f"<Customer(account_role_id='{self.account_role_id!s}')>"


class Policy(Base):
    __tablename__ = "policy"

    policy_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("agreement.agreement_id"),
        ForeignKey("reinsurance_agreement.agreement_id"),
    )

    policy_number: Mapped[int | None] = mapped_column(Integer)

    effective_date: Mapped[date | None] = mapped_column(Date)

    expiration_date: Mapped[date | None] = mapped_column(Date)

    status_code: Mapped[str | None] = mapped_column(String)

    geographic_location_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("geographic_location.geographic_location_id")
    )

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="Policy.agreement_id == Agreement.agreement_id",
        back_populates="policy",
    )

    geographic_location: Mapped[GeographicLocation | None] = relationship(
        "GeographicLocation",
        primaryjoin="Policy.geographic_location_id == GeographicLocation.geographic_location_id",
        back_populates="policy",
    )

    reinsurance_agreement: Mapped[list[ReinsuranceAgreement]] = relationship(
        "ReinsuranceAgreement",
        primaryjoin="Policy.agreement_id == ReinsuranceAgreement.agreement_id",
        back_populates="policy",
        viewonly=True,
        uselist=True,
    )

    policy_relationship: Mapped[list[PolicyRelationship]] = relationship(
        "PolicyRelationship",
        primaryjoin="Policy.policy_id == PolicyRelationship.policy_id",
        back_populates="policy",
    )

    related_policy_relationship: Mapped[list[PolicyRelationship]] = relationship(
        "PolicyRelationship",
        primaryjoin="Policy.policy_id == PolicyRelationship.related_policy_id",
        back_populates="related_policy",
    )

    policy_event: Mapped[list[PolicyEvent]] = relationship(
        "PolicyEvent",
        primaryjoin="Policy.policy_id == PolicyEvent.policy_id",
        back_populates="policy",
    )

    policy_coverage_part: Mapped[list[PolicyCoveragePart]] = relationship(
        "PolicyCoveragePart",
        primaryjoin="Policy.policy_id == PolicyCoveragePart.policy_id",
        back_populates="policy",
    )

    policy_coverage_detail: Mapped[list[PolicyCoverageDetail]] = relationship(
        "PolicyCoverageDetail",
        primaryjoin="Policy.policy_id == PolicyCoverageDetail.policy_id",
        back_populates="policy",
    )

    policy_form: Mapped[list[PolicyForm]] = relationship(
        "PolicyForm",
        primaryjoin="Policy.policy_id == PolicyForm.policy_id",
        back_populates="policy",
    )

    policy_amount: Mapped[list[PolicyAmount]] = relationship(
        "PolicyAmount",
        primaryjoin="Policy.policy_id == PolicyAmount.policy_id",
        back_populates="policy",
    )

    def __repr__(self) -> str:
        return (
            f"<Policy(agreement_id='{self.agreement_id!s}', "
            f"policy_number='{self.policy_number!s}', "
            f"effective_date='{self.effective_date!s}', "
            f"expiration_date='{self.expiration_date!s}', "
            f"status_code='{self.status_code!s}', "
            f"geographic_location_id='{self.geographic_location_id!s}')>"
        )


class ReinsuranceAgreement(Base):
    __tablename__ = "reinsurance_agreement"

    reinsurance_agreement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("policy.policy_id"), ForeignKey("agreement.agreement_id")
    )

    policy: Mapped[list[Policy]] = relationship(
        "Policy",
        primaryjoin="ReinsuranceAgreement.agreement_id == Policy.agreement_id",
        back_populates="reinsurance_agreement",
        viewonly=True,
    )

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="ReinsuranceAgreement.agreement_id == Agreement.agreement_id",
        back_populates="reinsurance_agreement",
    )

    def __repr__(self) -> str:
        return f"<ReinsuranceAgreement(agreement_id='{self.agreement_id!s}', )>"


class AgencyContract(Base):
    __tablename__ = "agency_contract"

    agency_contract_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="AgencyContract.agreement_id == Agreement.agreement_id",
        back_populates="agency_contract",
    )

    def __repr__(self) -> str:
        return f"<AgencyContact(agreement_id='{self.agreement_id!s}', )>"


class CommercialAgreement(Base):
    __tablename__ = "commercial_agreement"

    commercial_agreement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="CommercialAgreement.agreement_id == Agreement.agreement_id",
        back_populates="commercial_agreement",
    )

    def __repr__(self) -> str:
        return f"<CommercialAgreement(agreement_id='{self.agreement_id!s}', )>"


class BrokerageContract(Base):
    __tablename__ = "brokerage_contract"

    brokerage_contract_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="BrokerageContract.agreement_id == Agreement.agreement_id",
        back_populates="brokerage_contract",
    )

    def __repr__(self) -> str:
        return f"<BrokerageContract(agreement_id='{self.agreement_id!s}', )>"


class FinancialAccountAgreement(Base):
    __tablename__ = "financial_account_agreement"

    financial_account_agreement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="FinancialAccountAgreement.agreement_id == Agreement.agreement_id",
        back_populates="financial_account_agreement",
    )

    def __repr__(self) -> str:
        return f"<FinancialAccountAgreement(agreement_id='{self.agreement_id!s}', )>"


class DerivativeContract(Base):
    __tablename__ = "derivative_contract"

    derivative_contract_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="DerivativeContract.agreement_id == Agreement.agreement_id",
        back_populates="derivative_contract",
    )

    def __repr__(self) -> str:
        return f"<DerivativeContract(agreement_id='{self.agreement_id!s}', )>"


class IntermediaryAgreement(Base):
    __tablename__ = "intermediary_agreement"

    intermediary_agreement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="IntermediaryAgreement.agreement_id == Agreement.agreement_id",
        back_populates="intermediary_agreement",
    )

    def __repr__(self) -> str:
        return f"<IntermediaryAgreement(agreement_id='{self.agreement_id!s}', )>"


class GroupAgreement(Base):
    __tablename__ = "group_agreement"

    group_agreement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="GroupAgreement.agreement_id == Agreement.agreement_id",
        back_populates="group_agreement",
    )

    def __repr__(self) -> str:
        return f"<GroupAgreement(agreement_id='{self.agreement_id!s}', )>"


class CommutationAgreement(Base):
    __tablename__ = "commutation_agreement"

    commutation_agreement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="CommutationAgreement.agreement_id == Agreement.agreement_id",
        back_populates="commutation_agreement",
    )

    def __repr__(self) -> str:
        return f"<CommutationAgreement(agreement_id='{self.agreement_id!s}', )>"


class ProviderAgreement(Base):
    __tablename__ = "provider_agreement"

    provider_agreement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="ProviderAgreement.agreement_id == Agreement.agreement_id",
        back_populates="provider_agreement",
    )

    def __repr__(self) -> str:
        return f"<ProviderAgreement(agreement_id='{self.agreement_id!s}', )>"


class IndividualAgreement(Base):
    __tablename__ = "individual_agreement"

    individual_agreement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="IndividualAgreement.agreement_id == Agreement.agreement_id",
        back_populates="individual_agreement",
    )

    def __repr__(self) -> str:
        return f"<IndividualAgreement(agreement_id='{self.agreement_id!s}', )>"


class AutoRepairShopContract(Base):
    __tablename__ = "auto_repair_shop_contract"

    auto_repair_shop_contract_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="AutoRepairShopContract.agreement_id == Agreement.agreement_id",
        back_populates="auto_repair_shop_contract",
    )

    def __repr__(self) -> str:
        return f"<AutoRepairShopContract(agreement_id='{self.agreement_id!s}', )>"


class StaffingAgreement(Base):
    __tablename__ = "staffing_agreement"

    staffing_agreement_id: Mapped[int] = mapped_column(Integer, primary_key=True)

    agreement_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("agreement.agreement_id"))

    agreement: Mapped[Agreement | None] = relationship(
        "Agreement",
        primaryjoin="StaffingAgreement.agreement_id == Agreement.agreement_id",
        back_populates="staffing_agreement",
    )

    employment_agreement: Mapped[list[EmploymentAgreement]] = relationship(
        "EmploymentAgreement",
        primaryjoin="StaffingAgreement.staffing_agreement_id == EmploymentAgreement.staffing_agreement_id",
        back_populates="staffing_agreement",
    )

    consultant_contract: Mapped[list[ConsultantContract]] = relationship(
        "ConsultantContract",
        primaryjoin="StaffingAgreement.staffing_agreement_id == ConsultantContract.staffing_agreement_id",
        back_populates="staffing_agreement",
    )

    third_party_staffing_agreement: Mapped[list[ThirdPartyStaffingAgreement]] = relationship(
        "ThirdPartyStaffingAgreement",
        primaryjoin="StaffingAgreement.staffing_agreement_id == ThirdPartyStaffingAgreement.staffing_agreement_id",
        back_populates="staffing_agreement",
    )

    def __repr__(self) -> str:
        return f"<StaffingAgreement(agreement_id='{self.agreement_id!s}', )>"

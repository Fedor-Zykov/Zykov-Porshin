from abc import ABC, abstractmethod
from app.domain.limits import LimitCheckContext
from app.support.errors import DomainError
from app.support.types import Money, CheckResult


class LimitRule(ABC):
    def __init__(self, maximum: Money):
        if not isinstance(maximum, Money):
            raise DomainError("INVALID_CONFIG")
        self._maximum = maximum

    @property
    def maximum(self) -> Money:
        return self._maximum

    @abstractmethod
    def check(self, context: LimitCheckContext) -> CheckResult:
        raise NotImplementedError


class TransactionLimit(LimitRule):
    def check(self, context: LimitCheckContext) -> CheckResult:
        context.amount.same_currency(self.maximum)
        if context.amount.amount > self.maximum.amount:
            return CheckResult(False, "TRANSACTION_LIMIT_EXCEEDED")
        return CheckResult(True)


class DailyLimit(LimitRule):
    def check(self, context: LimitCheckContext) -> CheckResult:
        context.amount.same_currency(self.maximum)
        if context.projected_today().amount > self.maximum.amount:
            return CheckResult(False, "DAILY_LIMIT_EXCEEDED")
        return CheckResult(True)


class ContactlessLimit(LimitRule):
    def check(self, context: LimitCheckContext) -> CheckResult:
        context.amount.same_currency(self.maximum)  # Сначала проверяем валюту
        if not context.contactless:  # Для обычной покупки лимит суммы не применяется
            return CheckResult(True)
        if context.amount.amount > self.maximum.amount:
            return CheckResult(False, "CONTACTLESS_LIMIT_EXCEEDED")
        return CheckResult(True)  # Сумма не превышает лимит


class MonthlyLimit(LimitRule):
    def check(self, context):
        context.amount.same_currency(self.maximum)
        if context.projected_month().amount > self.maximum.amount:
            return CheckResult(False, "MONTHLY_LIMIT_EXCEEDED")
        return CheckResult(True)


class AmountRangeLimit(LimitRule):
    def __init__(self, minimum, maximum):
        super().__init__(maximum)
        if not isinstance(minimum, Money):
            raise DomainError("INVALID_CONFIG")
        minimum.same_currency(self.maximum)
        if minimum.amount > self.maximum.amount:
            raise DomainError("INVALID_CONFIG")
        self._minimum = minimum

    def check(self, context):
        context.amount.same_currency(self.maximum)
        if not self._minimum.amount <= context.amount.amount <= self.maximum.amount:
            return CheckResult(False, "AMOUNT_OUTSIDE_RANGE")
        return CheckResult(True)

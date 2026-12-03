from app.domain.rules import TransactionLimit, DailyLimit
from app.services.limits_service import LimitsService
from app.support.types import money
from app.domain.rules import ContactlessLimit, MonthlyLimit # Подключаем правило для бесконтактных покупок

def build_service():
    return LimitsService([
        TransactionLimit(money("500")),  # Лимит одной покупки
        DailyLimit(money("1000")),  # Дневной лимит
        ContactlessLimit(money("50")),  # Лимит бесконтактной покупки
    ])


def build_monthly_service(maximum, *, monthly_first=False):
    contactless = ContactlessLimit(money("50"))  # Бесконтактный лимит — 50 EUR
    monthly = MonthlyLimit(maximum)  # Месячный лимит передаём при сборке
    rules = [monthly, contactless] if monthly_first else [contactless, monthly]
    return LimitsService([
        TransactionLimit(money("500")),
        DailyLimit(money("1000")),
        *rules,  # Добавляем оба правила в выбранном порядке
    ])

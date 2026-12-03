from app.domain.rules import TransactionLimit, DailyLimit
from app.services.limits_service import LimitsService
from app.support.types import money
from app.domain.rules import ContactlessLimit  # Подключаем правило для бесконтактных покупок

def build_service():
    return LimitsService([
        TransactionLimit(money("500")),  # Лимит одной покупки
        DailyLimit(money("1000")),  # Дневной лимит
        ContactlessLimit(money("50")),  # Лимит бесконтактной покупки
    ])

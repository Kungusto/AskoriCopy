from src.repositories.users import UsersRepository
from src.repositories.events import EventsRepository
from src.repositories.tariffs import TariffsRepository
from src.repositories.texts import TextsRepository
from src.repositories.payments import PaymentsRepository
from src.repositories.recognitions import RecognitionsRepository
from src.repositories.referrals import ReferralsRepository
from src.repositories.user_subs import UserSubsRepository

__all__ = [
    "UsersRepository",
    "EventsRepository",
    "TariffsRepository",
    "TextsRepository",
    "PaymentsRepository",
    "RecognitionsRepository",
    "ReferralsRepository",
    "UserSubsRepository",
]

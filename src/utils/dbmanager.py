from src.repositories import (
    UsersRepository,
    EventsRepository,
    TextsRepository,
    TariffsRepository,
    PaymentsRepository,
    ReferralsRepository,
    RecognitionsRepository,
    UserSubsRepository,
)


class DBManager:
    def __init__(self, session_factory):
        self.session_factory = session_factory

    async def __aenter__(self):
        self.session = self.session_factory()
        # алиасы для более простого обращения
        self.users = UsersRepository(self.session)
        self.tariffs = TariffsRepository(self.session)
        self.events = EventsRepository(self.session)
        self.texts = TextsRepository(self.session)
        self.payments = PaymentsRepository(self.session)
        self.referrals = ReferralsRepository(self.session)
        self.recognitions = RecognitionsRepository(self.session)
        self.user_subs = UserSubsRepository(self.session)

        return self

    async def __aexit__(self, *args):
        await self.session.rollback()
        await self.session.close()

    async def commit(self):
        await self.session.commit()

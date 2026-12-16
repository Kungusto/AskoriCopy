from src.schemas.tariffs import TariffAddDTO

TOKENS_START_BONUS = 8
MINUTES_START_BONUS = 40
MINUTES_IN_TOKEN = 15
BASE_TOKEN_PRICE = 50

TARIFFS = [
    TariffAddDTO(
        title="Micro",
        price=260,
        type="one_time",
        duration=30,
        tokens=8,
        resource_type="tokens",
    ),
    TariffAddDTO(
        title="Standard",
        price=590,
        type="one_time",
        duration=30,
        tokens=20,
        resource_type="tokens",
    ),
    TariffAddDTO(
        title="Power",
        price=945,
        type="one_time",
        duration=30,
        tokens=40,
        resource_type="tokens",
    ),
    TariffAddDTO(
        title="Basic",
        type="sub",
        price=480,
        duration=30,
        price_per_minute=1.5,
        minutes=480,
        resource_type="minutes",
    ),
    TariffAddDTO(
        title="Pro",
        type="sub",
        price=960,
        duration=30,
        price_per_minute=1.1,
        minutes=1200,
        resource_type="minutes",
        brackets_text="Рекомендуется",
        emoji="🔸",
    ),
    TariffAddDTO(
        title="Ultra",
        type="sub",
        price=1440,
        duration=30,
        price_per_minute=0.9,
        minutes=1920,
        resource_type="minutes",
    ),
]

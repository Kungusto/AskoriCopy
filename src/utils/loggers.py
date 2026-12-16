from pathlib import Path
import logging


BASE_DIR = Path(__file__).parent


def setup_logging(LOG_FILE: str, level=logging.INFO):
    logging.basicConfig(
        level=level,
        datefmt="%Y-%m-%d %H:%M:%S",
        format=(
            "[%(asctime)s.%(msecs)03d] "
            "%(module)20s:%(lineno)-4d "  # модуль — ширина 15, номер строки — 4
            "%(levelname)-8s - "  # уровень — ширина 8, выравнивание влево
            "%(message)s"
        ),
        handlers=[
            logging.FileHandler(
                filename=LOG_FILE,
                mode="a",
                encoding="utf-8",
            ),
            logging.StreamHandler(),
        ],
    )
    log = logging.getLogger(__name__)
    log.info("Включено логирование в файл и в консоль")


def setup_only_console(level=logging.INFO):
    logging.basicConfig(
        level=level,
        datefmt="%Y-%m-%d %H:%M:%S",
        format=(
            "[%(asctime)s.%(msecs)03d] "
            "%(module)20s:%(lineno)-4d "  # модуль — ширина 15, номер строки — 4
            "%(levelname)-8s - "  # уровень — ширина 8, выравнивание влево
            "%(message)s"
        ),
    )
    log = logging.getLogger(__name__)
    log.info("Включено логирование в консоль")

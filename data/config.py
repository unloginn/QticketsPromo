"""Конфигурация бота.

Все секреты берутся из переменных окружения (на Bothost — из .env,
который указывается при создании бота). В репозитории секретов быть не должно.
"""

import os


def _env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)
    if value is None or not str(value).strip():
        raise RuntimeError(
            f"Не задана переменная окружения {name}. "
            f"Добавьте её в .env (Bothost: настройки бота -> Переменные окружения)."
        )
    return str(value).strip()


def _admins(raw: str) -> set[int]:
    items = raw.replace(";", ",").replace(" ", ",").split(",")
    result = {int(item) for item in items if item.strip()}
    if not result:
        raise RuntimeError("ADMINS пуст: укажите Telegram ID администраторов через запятую")
    return result


# Токен бота от @BotFather (Bothost подставляет BOT_TOKEN автоматически)
BOT_TOKEN = _env("BOT_TOKEN")

# Токен API qtickets.ru (личный кабинет -> Настройки -> Основное)
TICKETS_TOKEN = _env("TICKETS_TOKEN")

# Telegram ID администраторов, которым бот отвечает
ADMINS = _admins(_env("ADMINS"))
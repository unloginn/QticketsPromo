# QticketsPromo — Telegram-бот для промокодов qtickets.ru

Бот на aiogram 3 (long polling). Умеет:
- создавать промокод на скидку в qtickets.ru;
- показывать список скидок;
- отвечать только администраторам из `ADMINS`.

## Переменные окружения

| Переменная | Что это |
|---|---|
| `BOT_TOKEN` | токен бота от @BotFather (Bothost подставляет автоматически) |
| `TICKETS_TOKEN` | токен API qtickets.ru: ЛК -> Настройки -> Основное |
| `ADMINS` | Telegram ID администраторов через запятую |

Секретов в репозитории нет: всё читается из окружения (`data/config.py`).
Файл `.env` в `.gitignore`.

## Локальный запуск

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate | Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # и заполнить значения
python main.py
```

## Деплой на Bothost

1. Запушить репозиторий на GitHub.
2. Bothost -> «Добавить бота»: платформа Telegram, библиотека aiogram,
   Git URL репозитория, ветка `main`.
3. Главный файл: `main.py` (подхватывается автоматически).
4. В блоке «Переменные окружения» (или загрузкой `.env`) добавить
   `BOT_TOKEN`, `TICKETS_TOKEN`, `ADMINS`.
5. Задеплоить и смотреть логи: должно быть `Run polling for bot @QticketsPromo_bot`.

## Что уже исправлено

- Запросы к qtickets.ru выполняются в отдельном потоке (`asyncio.to_thread`)
  с `timeout=15` — бот больше не зависает, если API недоступен.
- При недоступности API / ошибке HTTP в чат приходит понятное сообщение.
- «Список скидок» отвечает пользователю, а не только пишет в лог.
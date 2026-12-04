import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import asyncio
import logging
import datetime
import random
from aiogram import F, types, Router, Bot, Dispatcher
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from aiogram.utils.chat_action import ChatActionMiddleware
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from random import randint
from aiogram.client.bot import DefaultBotProperties
from aiogram.enums import ParseMode
import requests
import pprint
from aiogram.types import URLInputFile


# ====== КОНФИГУРАЦИЯ (переменные окружения) ======
"""Конфигурация бота.

Все секреты берутся из переменных окружения (на Bothost — из .env,
который указывается при создании бота). В репозитории секретов быть не должно.
"""

import os


def _env(name, default=None):
    value = os.getenv(name, default)
    if value is None or not str(value).strip():
        raise RuntimeError(
            f"Не задана переменная окружения {name}. "
            f"Добавьте её в .env (Bothost: настройки бота -> Переменные окружения)."
        )
    return str(value).strip()


def _admins(raw):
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
# ====== ТЕКСТЫ ======
greet = "Привет! \nЯ создан для того, чтобы сгенерировать промокод на тусу.👯\nЧерез меня.🤖\nКруто?😎"


# ====== КЛАВИАТУРЫ ======

menu = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Создать промокод"), KeyboardButton(text="Список скидок")]]
                           , resize_keyboard=True)

exit_kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="◀️ Выйти в меню")]], resize_keyboard=True)

get_contact = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=("📱 Отправить"), request_contact=True)]],
                                  resize_keyboard=True)

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher(storage=MemoryStorage())
#otDB = BotDB("trendsetters.db") #r'/usr/rentServer/rentServer/rentServer.db'
router = Router()
router.my_chat_member.filter(F.chat.type == "private")


async def main() -> None:
    dp.include_router(router)
    dp.message.middleware(ChatActionMiddleware())
    await bot.delete_webhook(drop_pending_updates=True)



    @router.message(Command("start"))
    async def start(message: Message):
        if message.from_user.id in data.config.ADMINS:
            await message.answer(greet.format(name=message.from_user.full_name), reply_markup=menu)

    @router.message(F.text == "Создать промокод")
    async def create_promo(message: Message):
        if message.from_user.id in data.config.ADMINS:
            url_event_name = 'https://qtickets.ru/api/rest/v1/discounts'
            url = 'https://qtickets.ru/api/rest/v1/promo-codes'
            # Заголовки запроса
            headers = {
                'Authorization': f'Bearer {data.config.TICKETS_TOKEN}',
                'Content-Type': 'application/json',
                'User-Agent': 'MyApp/1.0',
                'Accept': 'application / json',
                'Cache-Control': 'no-cache'
                }
            genpromo = [random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890') for i in range(7)]
            textpromo = ''.join(genpromo)
            params = {
                    "data": {
                        "is_active": 1,  # Промокод активен
                        "discount_id": 43247,  # ID скидки
                        "code": f"{textpromo}",  # Код промокода
                        "max_uses_count": 1,  # Максимальное количество использований
                        "active_from": None,  # Дата начала действия (None — без ограничения)
                        "active_to": None  # Дата окончания действия (None — без ограничения)
                    }
            }
            try:
                response = await asyncio.to_thread(
                    requests.post, url, headers=headers, json=params, timeout=15
                )
            except Exception as e:
                logging.exception("qtickets.ru promo-codes request failed: %s", e)
                await message.answer(
                    "⚠️ Не удалось связаться с API qtickets.ru с этого сервера "
                    "(соединение блокируется на стороне сервиса). "
                    "Промокод не создан — попробуйте позже.",
                    reply_markup=menu,
                )
                return

            if response.status_code != 200:
                logging.error(
                    "qtickets.ru promo-codes: HTTP %s %s",
                    response.status_code,
                    response.text[:300],
                )
                await message.answer(
                    f"⚠️ qtickets.ru вернул ошибку {response.status_code}. Промокод не создан.",
                    reply_markup=menu,
                )
                return

            event_name2 = "мероприятие"
            try:
                response_event_name = await asyncio.to_thread(
                    requests.get, url_event_name, headers=headers, timeout=15
                )
                formatdata = response_event_name.json()
                event_name2 = formatdata['data'][0]['events'][0]['name']
            except Exception as e:
                logging.warning("qtickets.ru discounts request failed: %s", e)

            await message.answer("Промокод успешно создан", reply_markup=menu)
            await message.answer(f'Промокод на скидку по репосту на мероприятие "{event_name2}": <code>{textpromo}</code> (промокод кликабельный)', reply_markup=menu)



    @router.message(F.text == "Список скидок")
    async def list_promo(message: Message):
        url = 'https://qtickets.ru/api/rest/v1/discounts'
        # Заголовки запроса
        headers = {
            'Authorization': f'Bearer {data.config.TICKETS_TOKEN}',
            'Content-Type': 'application/json',
            'User-Agent': 'MyApp/1.0'
        }

        # Отправка GET-запроса
        try:
            response = await asyncio.to_thread(
                requests.get, url, headers=headers, timeout=15
            )
        except Exception as e:
            logging.exception("qtickets.ru discounts request failed: %s", e)
            await message.answer(
                "⚠️ Не удалось связаться с API qtickets.ru с этого сервера "
                "(соединение блокируется на стороне сервиса). Попробуйте позже.",
                reply_markup=menu,
            )
            return

        # Проверка статуса ответа
        if response.status_code == 200:
            # Вывод содержимого ответа
            pprint.pprint(response.json())

            formatdata = response.json()

            try:
                discounts = formatdata.get('data', [])
                lines = []
                for item in discounts[:10]:
                    name = item.get('name') or ', '.join(
                        ev.get('name', '') for ev in item.get('events', [])
                    )
                    lines.append(f"• {name or ('id ' + str(item.get('id')))}")
                answer_text = (
                    "Скидки qtickets.ru:\n" + "\n".join(lines)
                    if lines
                    else "Список скидок пуст."
                )
            except Exception as e:
                logging.warning("discounts parse failed: %s", e)
                answer_text = "✅ Ответ qtickets.ru получен (разбор структуры не удался, подробности в логе)."
            await message.answer(answer_text, reply_markup=menu)
            #
            # # Основная информация о событии
            # event_name = event['name']
            # event_description = event['description']
            # event_city = event['city']['name']
            # event_address = event['place_address']
            # event_place_name = event['place_name']
            # event_url = event['url']
            #
            # # Информация о датах и времени
            # start_date = event['shows'][0]['start_date']
            # finish_date = event['shows'][0]['finish_date']
            #
            # # Постер события
            # poster_url = event['poster']['url']
            # event_info = f"Название события: {event_name}\nГород: {event_city}\nАдрес: {event_address}, {event_place_name}\nДата начала: {start_date}\nДата окончания: {finish_date}\nСсылка на событие: {event_url}\n\nОписание:\n{event_description}"
            # await message.answer_photo(photo=URLInputFile(poster_url, filename="poster.jpg"), disable_notification=True)
            # await message.answer(str(event_info), reply_markup=menu)
        else:
            await message.answer(f'Ошибка: {response.text}',
                                 reply_markup=menu)

    # @router.message(F.text == "Список мероприятий")
    # async def list_events(message: Message):
    #     url = 'https://qtickets.ru/api/rest/v1/events'
    #     # Заголовки запроса
    #     headers = {
    #         'Authorization': f'Bearer {data.config.TICKETS_TOKEN}',
    #         'Content-Type': 'application/json',
    #         'User-Agent': 'MyApp/1.0'
    #     }
    #
    #     # Отправка GET-запроса
    #     response = requests.get(url, headers=headers)
    #
    #     # Проверка статуса ответа
    #     if response.status_code == 200:
    #         # Вывод содержимого ответа
    #         pprint.pprint(response.json())
    #         formatdata = response.json()
    #
    #         # Извлечение данных
    #         event = formatdata['data'][0]  # Получаем первый элемент из списка событий
    #
    #         # Основная информация о событии
    #         event_name = event['name']
    #         event_description = event['description']
    #         event_city = event['city']['name']
    #         event_address = event['place_address']
    #         event_place_name = event['place_name']
    #         event_url = event['url']
    #
    #         # Информация о датах и времени
    #         start_date = event['shows'][0]['start_date']
    #         finish_date = event['shows'][0]['finish_date']
    #
    #         # Постер события
    #         poster_url = event['poster']['url']
    #         event_info = f"Название события: {event_name}\nГород: {event_city}\nАдрес: {event_address}, {event_place_name}\nДата начала: {start_date}\nДата окончания: {finish_date}\nСсылка на событие: {event_url}\n\nОписание:\n{event_description}"
    #         await message.answer_photo(photo=URLInputFile(poster_url, filename="poster.jpg"), disable_notification=True)
    #         await message.answer(str(event_info), reply_markup=menu)
    #     else:
    #         await message.answer(f'Ошибка: {response.text}',
    #                              reply_markup=menu)



    # @router.message(Command("help"))
    # async def help_commands(message: Message):
    #     if BotDB.is_admin(message.from_user.id):
    #         commands = '/start\nНажмите для запуска бота\n\n/sendall [текст]\nОтправить всем уведомление с [текст сообщения]\n# /sendall Проводится тех. обслуживание бота'
    #         await message.answer(text=commands)

    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print("https://t.me/QticketsPromo_bot")
    asyncio.run(main())

from aiogram import types
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove

menu = [
    [InlineKeyboardButton(text="Арендовать доступ", callback_data="get_access"),  # generate_text
     InlineKeyboardButton(text="Мои заказы", callback_data="my_orders")],  # generate_image
    [InlineKeyboardButton(text="Напоминание о продлении", callback_data="remind_pay"),  # balance
     InlineKeyboardButton(text="Связь с тех.поддержкой", callback_data="help")]
    # [InlineKeyboardButton(text="Авто-продление", callback_data="autopay_server")]#buy_tokens
]

proof = [
    [InlineKeyboardButton(text="Оплатил✅", callback_data="send_accept_to_Admin")],
    [InlineKeyboardButton(text="Тех.Поддержка🤖", callback_data="support_request")]
]
adminProof = [
    [InlineKeyboardButton(text="Оплата есть✅", callback_data="accept_admin_{order_id}")],
    [InlineKeyboardButton(text="Оплаты нет❌", callback_data="decline_admin")]
]

repay_request = InlineKeyboardMarkup(inline_keyboard=
                               [
                                   [InlineKeyboardButton(text="Оплатил✅",
                                                         callback_data="user_repay_{order_id}")],
                                   [InlineKeyboardButton(text="Это последний месяц, когда я пользуюсь услугой❌",
                                                         callback_data="decline_repay_{order_id}")
                                    ]
                               ])

adminProof = InlineKeyboardMarkup(inline_keyboard=adminProof)
proof = InlineKeyboardMarkup(inline_keyboard=proof)
menu = InlineKeyboardMarkup(inline_keyboard=menu)
iexit = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="◀️ Выйти в меню", callback_data="menu")]])


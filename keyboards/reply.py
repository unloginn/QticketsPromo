from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

menu = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Создать промокод"), KeyboardButton(text="Список скидок")]]
                           , resize_keyboard=True)

exit_kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="◀️ Выйти в меню")]], resize_keyboard=True)

get_contact = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=("📱 Отправить"), request_contact=True)]],
                                  resize_keyboard=True)

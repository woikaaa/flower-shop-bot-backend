from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from database import products, categories, get_product

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🌹 Каталог", callback_data='catalog')],
        [InlineKeyboardButton("🛒 Кошик", callback_data='cart')],
        [InlineKeyboardButton("📊 Аналіз даних", callback_data='analyze_data')],
        [InlineKeyboardButton("📞 Контакти", callback_data='contacts')]
    ])

def catalog_menu():
    buttons = []
    for cat_id, cat_name in categories.items():
        buttons.append([InlineKeyboardButton(cat_name, callback_data=f'cat_{cat_id}')])
    buttons.append([InlineKeyboardButton("🔙 На головну", callback_data='main_menu')])
    return InlineKeyboardMarkup(buttons)

def product_menu(product_id: int):
    product = get_product(product_id)
    if product["category"] == "троянди":
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("🛍 Обрати кількість", callback_data=f'product_{product_id}')],
            [InlineKeyboardButton("🔙 Назад", callback_data='cat_троянди')]
        ])
    else:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("➕ Додати до кошика", callback_data=f'add_{product_id}')],
            [InlineKeyboardButton("🔙 Назад", callback_data=f'cat_{product["category"]}')]
        ])

def cart_menu(cart):
    buttons = []
    for pid, qty in cart.items():
        product = products[pid]
        buttons.append([
            InlineKeyboardButton(f"❌ {product['name']} x{qty}", callback_data=f'remove_{pid}')
        ])
    buttons.extend([
        [InlineKeyboardButton("💳 Оформити замовлення", callback_data='checkout')],
        [InlineKeyboardButton("🗑 Очистити кошик", callback_data='clear_cart')],
        [InlineKeyboardButton("🔙 На головну", callback_data='main_menu')]
    ])
    return InlineKeyboardMarkup(buttons)

def payment_methods():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💳 Картою онлайн", callback_data='pay_online')],
        [InlineKeyboardButton("💵 Готівкою при отриманні", callback_data='pay_cash')],
        [InlineKeyboardButton("🔙 Назад", callback_data='cart')]
    ])
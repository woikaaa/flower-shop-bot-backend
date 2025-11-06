import os
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram import error as telegram_error
from database_utils import execute_query, QUERIES
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters,
    ConversationHandler,
)
from database import (
    products,
    add_to_cart,
    get_cart,
    clear_cart,
    create_order,
    get_product,
    get_products_by_category,
    categories,
)
from keyboards import main_menu, catalog_menu, product_menu, cart_menu, payment_methods

load_dotenv()
TOKEN = os.getenv("TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

# Стани для ConversationHandler
SELECTING_QUANTITY, ENTERING_QUANTITY = 1, 2
GETTING_NAME, GETTING_PHONE, GETTING_ADDRESS, SELECTING_DELIVERY = range(3, 7)
# Додайте цей стан до існуючих у верхній частині файлу
GETTING_NAME, GETTING_PHONE, GETTING_ADDRESS, SELECTING_DELIVERY, SELECTING_PAYMENT = (
    range(3, 8)
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌸 Ласкаво просимо до нашого квіткового магазину!\n" "Оберіть дію:",
        reply_markup=main_menu(),
    )


async def select_quantity(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    product_id = int(query.data.split("_")[1])
    context.user_data["selected_product"] = product_id

    product = get_product(product_id)
    await query.edit_message_text(
        f"🌹 {product['name']}\n"
        f"Ціна за 1 шт: {product['price']}₴\n\n"
        "Введіть кількість (1-50) або оберіть зі списку:",
        reply_markup=InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(str(i), callback_data=f"qty_{i}")
                    for i in [1, 3, 5]
                ],
                [InlineKeyboardButton("10", callback_data="qty_10")],
                [InlineKeyboardButton("Ввести вручну", callback_data="manual_qty")],
                [InlineKeyboardButton("Скасувати", callback_data="cancel_qty")],
            ]
        ),
    )
    return SELECTING_QUANTITY

async def analyze_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда для аналізу даних квітів."""
    query_name = context.args[0] if context.args else "top_10"
    query = QUERIES.get(query_name, QUERIES["top_10"])
    result = execute_query(query)

    # Форматування результату для виводу
    response = "\n".join([str(row) for row in result])
    await update.message.reply_text(f"Результат запиту '{query_name}':\n{response}")


async def handle_quantity_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "manual_qty":
        await query.edit_message_text(
            "Введіть кількість (1-50):",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("Скасувати", callback_data="cancel_qty")]]
            ),
        )
        return ENTERING_QUANTITY

    if query.data.startswith("qty_"):
        try:
            quantity = int(query.data.split("_")[1])
            return await process_quantity(update, context, quantity)
        except (IndexError, ValueError):
            await query.edit_message_text(
                "Помилка обробки кількості. Спробуйте ще раз."
            )
            return SELECTING_QUANTITY

    return ConversationHandler.END


async def handle_manual_quantity(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        quantity = int(update.message.text)
        if 1 <= quantity <= 50:
            return await process_quantity(update, context, quantity)
        else:
            await update.message.reply_text("Будь ласка, введіть число від 1 до 50")
            return ENTERING_QUANTITY
    except ValueError:
        await update.message.reply_text("Будь ласка, введіть коректне число")
        return ENTERING_QUANTITY


async def process_quantity(
    update: Update, context: ContextTypes.DEFAULT_TYPE, quantity: int
):
    if isinstance(update, Update) and update.callback_query:
        query = update.callback_query
        user_id = query.from_user.id
        chat_id = query.message.chat_id
        message_id = query.message.message_id
    else:
        user_id = update.message.from_user.id
        chat_id = update.message.chat_id
        message_id = update.message.message_id

    product_id = context.user_data["selected_product"]
    product = get_product(product_id)

    add_to_cart(user_id, product_id, quantity)

    await context.bot.send_message(
        chat_id=chat_id,
        text=f"Додано до кошика: {product['name']}\n"
        f"Кількість: {quantity} шт\n"
        f"Загальна сума: {product['price'] * quantity}₴",
        reply_markup=main_menu(),
    )

    try:
        await context.bot.delete_message(chat_id=chat_id, message_id=message_id)
    except:
        pass

    return ConversationHandler.END


async def cancel_quantity(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("Вибір кількості скасовано")
    return ConversationHandler.END


async def start_checkout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    # Зберігаємо кошик
    context.user_data["cart"] = get_cart(query.from_user.id)

    # Надсилаємо нове повідомлення замість редагування
    await query.message.reply_text(
        "📝 Введіть ваше ім'я:",
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("Скасувати", callback_data="cancel_checkout")]]
        ),
    )
    return GETTING_NAME


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.message.text.strip()
    if len(name) < 2:  # Мінімальна довжина імені
        await update.message.reply_text("Будь ласка, введіть коректне ім'я")
        return GETTING_NAME

    context.user_data["customer_name"] = name

    # Надсилаємо нове повідомлення замість редагування
    await update.message.reply_text(
        "📱 Введіть ваш номер телефону:",
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("Скасувати", callback_data="cancel_checkout")]]
        ),
    )
    return GETTING_PHONE


async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Зберігаємо телефон
    context.user_data["customer_phone"] = update.message.text

    # Надсилаємо нове повідомлення
    await update.message.reply_text(
        "🚚 Оберіть спосіб отримання:",
        reply_markup=InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "Доставка кур'єром", callback_data="delivery_courier"
                    )
                ],
                [
                    InlineKeyboardButton(
                        "Самовивіз з магазину", callback_data="delivery_pickup"
                    )
                ],
                [InlineKeyboardButton("Скасувати", callback_data="cancel_checkout")],
            ]
        ),
    )
    return SELECTING_DELIVERY


async def select_delivery(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "delivery_courier":
        context.user_data["delivery_type"] = "courier"
        await query.edit_message_text(
            "🏠 Введіть адресу доставки:",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("Скасувати", callback_data="cancel_checkout")]]
            ),
        )
        return GETTING_ADDRESS
    else:
        context.user_data["delivery_type"] = "pickup"
        # Після вибору самовивозу відразу пропонуємо оплату
        return await select_payment_method(update, context)


async def select_payment_method(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Для доставки ця функція викликається після введення адреси
    # Для самовивозу - відразу після вибору доставки

    # Створюємо клавіатуру з вибором оплати
    keyboard = [
        [InlineKeyboardButton("💳 Картою онлайн", callback_data="pay_online")],
        [InlineKeyboardButton("💵 Готівкою при отриманні", callback_data="pay_cash")],
        [InlineKeyboardButton("Скасувати", callback_data="cancel_checkout")],
    ]

    if hasattr(update, "message"):
        await update.message.reply_text(
            "💳 Оберіть спосіб оплати:", reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        await update.callback_query.edit_message_text(
            "💳 Оберіть спосіб оплати:", reply_markup=InlineKeyboardMarkup(keyboard)
        )

    return SELECTING_PAYMENT


async def get_address(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["address"] = update.message.text
    # Надсилаємо нове повідомлення з вибором оплати
    await update.message.reply_text(
        "💳 Оберіть спосіб оплати:",
        reply_markup=InlineKeyboardMarkup(
            [
                [InlineKeyboardButton("💳 Картою онлайн", callback_data="pay_online")],
                [
                    InlineKeyboardButton(
                        "💵 Готівкою при отриманні", callback_data="pay_cash"
                    )
                ],
                [InlineKeyboardButton("Скасувати", callback_data="cancel_checkout")],
            ]
        ),
    )
    return SELECTING_PAYMENT


async def select_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "pay_online":
        context.user_data["payment_method"] = "online"
    else:
        context.user_data["payment_method"] = "cash"

    return await finish_checkout(update, context)


async def finish_checkout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    cart = context.user_data.get("cart", {})

    if not cart:
        await context.bot.send_message(
            chat_id=user_id, text="❌ Ваш кошик порожній", reply_markup=main_menu()
        )
        return ConversationHandler.END

    # Отримуємо всі дані
    customer_name = context.user_data.get("customer_name", "Не вказано")
    customer_phone = context.user_data.get("customer_phone", "Не вказано")
    delivery_type = context.user_data.get("delivery_type", "pickup")
    address = context.user_data.get("address", "Самовивіз")
    payment_method = context.user_data.get(
        "payment_method", "cash"
    )  # За замовчуванням готівка

    # Створюємо замовлення
    order_id = create_order(user_id, payment_method, cart)

    # Формуємо деталі замовлення
    order_details = []
    total = 0
    for pid, qty in cart.items():
        product = get_product(pid)
        item_total = product["price"] * qty
        order_details.append(
            f"{product['name']} - {qty} шт. x {product['price']}₴ = {item_total}₴"
        )
        total += item_total

    # Повідомлення адміну
    admin_message = (
        f"🛍 Нове замовлення #{order_id}\n"
        f"👤 Клієнт: {customer_name}\n"
        f"📱 Телефон: {customer_phone}\n"
        f"🚚 Спосіб: {'Доставка' if delivery_type == 'courier' else 'Самовивіз'}\n"
    )

    if delivery_type == "courier":
        admin_message += f"🏠 Адреса: {address}\n"

    admin_message += (
        f"💳 Оплата: {'картою онлайн' if payment_method == 'online' else 'готівкою'}\n"
        f"📦 Товари:\n" + "\n".join(order_details) + "\n"
        f"💸 Загальна сума: {total}₴\n"
        f"👤 Telegram: @{update.effective_user.username}"
    )

    await context.bot.send_message(ADMIN_ID, admin_message)

    # Повідомлення клієнту
    user_message = (
        f"✅ Ваше замовлення #{order_id} прийнято!\n\n"
        f"Сума: {total}₴\n"
        f"Спосіб отримання: {'доставка за адресою' if delivery_type == 'courier' else 'самовивіз з магазину'}\n"
        f"Спосіб оплати: {'картою онлайн' if payment_method == 'online' else 'готівкою при отриманні'}\n\n"
    )

    if delivery_type == "courier":
        user_message += f"Адреса доставки: {address}\n"
    else:
        user_message += (
            "Наш менеджер зателефонує вам протягом 15 хвилин для підтвердження.\n"
        )

    user_message += "Дякуємо за замовлення! 💐"

    await context.bot.send_message(
        chat_id=user_id, text=user_message, reply_markup=main_menu()
    )

    # Очищаємо кошик
    clear_cart(user_id)
    return ConversationHandler.END


async def cancel_checkout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        "❌ Оформлення замовлення скасовано", reply_markup=main_menu()
    )
    return ConversationHandler.END


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return

    await query.answer()
    data = query.data

    if data == "main_menu":
        await query.edit_message_text("Головне меню:", reply_markup=main_menu())

    elif data == "catalog":
        await show_categories(query)

    elif data.startswith("cat_"):
        category = data.split("_")[1]
        await show_category_products(query, category)

    elif data.startswith("product_"):
        product_id = int(data.split("_")[1])
        product = get_product(product_id)
        if product["category"] == "троянди":
            return await select_quantity(update, context)
        await show_product(update, context)

    elif data.startswith("add_"):
        product_id = int(data.split("_")[1])
        product = get_product(product_id)
        add_to_cart(query.from_user.id, product_id)

        # Оновлюємо повідомлення з новою кнопкою
        await query.edit_message_reply_markup(
            reply_markup=InlineKeyboardMarkup(
                [
                    [
                        InlineKeyboardButton(
                            "✅ Додано до кошика", callback_data="added"
                        )
                    ],
                    [
                        InlineKeyboardButton(
                            "🔙 Назад", callback_data=f"cat_{product['category']}"
                        )
                    ],
                ]
            )
        )
        await query.answer(f"{product['name']} додано до кошика")

    elif data.startswith("remove_"):
        product_id = int(data.split("_")[1])
        cart = get_cart(query.from_user.id)
        if product_id in cart:
            if cart[product_id] > 1:
                add_to_cart(query.from_user.id, product_id, -1)
                await query.answer("➖ Кількість зменшено")
            else:
                del cart[product_id]
                await query.answer("🗑 Товар видалено з кошика")
        else:
            await query.answer("❌ Товару немає в кошику")

    elif data == "cart":
        cart = get_cart(query.from_user.id)
        if not cart:
            await query.edit_message_text(
                "🛒 Ваш кошик порожній",
                reply_markup=InlineKeyboardMarkup(
                    [
                        [
                            InlineKeyboardButton(
                                "🌹 До каталогу", callback_data="catalog"
                            )
                        ],
                        [InlineKeyboardButton("🔙 Назад", callback_data="main_menu")],
                    ]
                ),
            )
            return

        total = sum(products[pid]["price"] * qty for pid, qty in cart.items())
        await query.edit_message_text(
            f"🛒 Ваш кошик:\n\nТоварів: {sum(cart.values())}\nСума: {total}₴",
            reply_markup=cart_menu(cart),
        )

    elif data == "clear_cart":
        clear_cart(query.from_user.id)
        await query.edit_message_text(
            "🗑 Кошик очищено",
            reply_markup=InlineKeyboardMarkup(
                [
                    [InlineKeyboardButton("🌹 До каталогу", callback_data="catalog")],
                    [InlineKeyboardButton("🔙 Назад", callback_data="main_menu")],
                ]
            ),
        )

    elif data == "checkout":
        cart = get_cart(query.from_user.id)
        if not cart:
            await query.answer("Кошик порожній")
            return
        return await start_checkout(update, context)

    elif data == "contacts":
        await query.edit_message_text(
            "📞 Наші контакти:\n\n"
            "Телефон: +380 (95) 345-67-89\n"
            "Адреса: вул. Квіткова, 1\n"
            "Години роботи: 9:00 - 21:00\n\n"
            "Доставка по Києву - 100₴",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("🔙 Назад", callback_data="main_menu")]]
            ),
        )


async def show_categories(query):
    keyboard = [
        [InlineKeyboardButton("🌷 Букети тюльпанів", callback_data="cat_тюльпани")],
        [InlineKeyboardButton("🌸 Букети гортензій", callback_data="cat_гортензії")],
        [InlineKeyboardButton("🌺 Букети з півоніями", callback_data="cat_півонії")],
        [InlineKeyboardButton("💮 Букети еустом", callback_data="cat_еустоми")],
        [InlineKeyboardButton("🍂 Сезонні букети", callback_data="cat_сезонні")],
        [InlineKeyboardButton("🌹 Троянди поштучно", callback_data="cat_троянди")],
        [InlineKeyboardButton("🔙 На головну", callback_data="main_menu")],
    ]

    await query.edit_message_text(
        text="Оберіть категорію букетів:", reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def show_category_products(query, category):
    products_in_category = get_products_by_category(category)

    if not products_in_category:
        await query.answer("Наразі немає букетів у цій категорії")
        return

    buttons = []
    for pid, product in products_in_category.items():
        buttons.append(
            [
                InlineKeyboardButton(
                    f"{product['name']} - {product['price']}₴",
                    callback_data=f"product_{pid}",
                )
            ]
        )
    buttons.append([InlineKeyboardButton("🔙 Назад", callback_data="catalog")])

    await query.edit_message_text(
        text=f"{categories[category]}:\n\nОберіть букет:",
        reply_markup=InlineKeyboardMarkup(buttons),
    )


async def show_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    product_id = int(query.data.split("_")[1])
    product = get_product(product_id)

    # Шлях до фото
    current_dir = os.path.dirname(os.path.abspath(__file__))
    photo_path = os.path.join(current_dir, "images", product["image"])

    try:
        # Якщо фото існує - відправляємо його
        if os.path.exists(photo_path):
            with open(photo_path, "rb") as photo_file:
                await context.bot.send_photo(
                    chat_id=query.message.chat_id,
                    photo=photo_file,
                    caption=f"<b>{product['name']}</b>\n\n{product['description']}\n\n💵 Ціна: <b>{product['price']}₴</b>",
                    parse_mode="HTML",
                    reply_markup=product_menu(product_id),
                )
        else:
            # Якщо фото немає - відправляємо тільки текст
            await query.edit_message_text(
                f"<b>{product['name']}</b>\n\n{product['description']}\n\n💵 Ціна: <b>{product['price']}₴</b>",
                parse_mode="HTML",
                reply_markup=product_menu(product_id),
            )
    except Exception as e:
        print(f"Помилка: {e}")
        await context.bot.send_message(
            hat_id=query.message.chat_id,
            text=f"⚠️ Не вдалося завантажити фото для {product['name']}.\n\n{product['description']}\n\nЦіна: {product['price']}₴",
            reply_markup=product_menu(product_id),
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "/start":
        await start(update, context)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Логує помилки."""
    if isinstance(context.error, telegram_error.BadRequest) and "not modified" in str(
        context.error
    ):
        return  # Ігноруємо помилки "message is not modified"
    print(f"Сталася помилка під час обробки запиту: {context.error}")


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_error_handler(error_handler)

    # Quantity handler
    quantity_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(select_quantity, pattern="^product_(16|17|18|19|20)$")
        ],
        states={
            SELECTING_QUANTITY: [
                CallbackQueryHandler(
                    handle_quantity_choice, pattern="^(qty_|manual_qty|cancel_qty)"
                ),
            ],
            ENTERING_QUANTITY: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_manual_quantity),
                CallbackQueryHandler(cancel_quantity, pattern="^cancel_qty"),
            ],
        },
        fallbacks=[CallbackQueryHandler(cancel_quantity, pattern="^cancel_qty")],
        per_message=False,
    )

    # Checkout handler
    checkout_handler = ConversationHandler(  # <-- Цей рядок має бути на тому ж рівні, що й quantity_handler
        entry_points=[CallbackQueryHandler(start_checkout, pattern="^checkout$")],
        states={
            GETTING_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_name),
                CallbackQueryHandler(cancel_checkout, pattern="^cancel_checkout$"),
            ],
            GETTING_PHONE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone),
                CallbackQueryHandler(cancel_checkout, pattern="^cancel_checkout$"),
            ],
            SELECTING_DELIVERY: [
                CallbackQueryHandler(select_delivery, pattern="^delivery_"),
                CallbackQueryHandler(cancel_checkout, pattern="^cancel_checkout$"),
            ],
            GETTING_ADDRESS: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_address),
                CallbackQueryHandler(cancel_checkout, pattern="^cancel_checkout$"),
            ],
            SELECTING_PAYMENT: [
                CallbackQueryHandler(select_payment, pattern="^pay_"),
                CallbackQueryHandler(cancel_checkout, pattern="^cancel_checkout$"),
            ],
        },
        fallbacks=[CallbackQueryHandler(cancel_checkout, pattern="^cancel_checkout$")],
        per_message=False,
    )

    app.add_handler(quantity_handler)
    app.add_handler(checkout_handler)
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CommandHandler("analyze", analyze_data))

    print("Бот запущений...")
    app.run_polling()


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
ربات فروش محصولات مجازی + پشتیبانی چندزبانه (فارسی، روسی، انگلیسی)
"""

import os
import sqlite3
from datetime import datetime
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, PreCheckoutQueryHandler, ContextTypes,
    filters, ConversationHandler
)

# ================== تنظیمات ==================
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS = [int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]

# حالت‌های مکالمه ادمین
(
    ADD_PRODUCT_NAME, ADD_PRODUCT_DESC, ADD_PRODUCT_PRICE,
    ADD_PRODUCT_PHOTO, ADD_PRODUCT_TYPE, ADD_PRODUCT_FILE,
    ADD_LICENSES, ADD_DISCOUNT_CODE, ADD_DISCOUNT_PERCENT, ADD_DISCOUNT_USES
) = range(10)

# ================== ترجمه‌ها ==================
TEXTS = {
    "fa": {
        "welcome": "سلام {name} 👋\n\nبه فروشگاه محصولات مجازی خوش آمدید!\nلطفاً زبان مورد نظر خود را انتخاب کنید:",
        "main_menu": "سلام {name} 👋\nمنوی اصلی:",
        "products": "🛍 محصولات",
        "history": "📜 تاریخچه خرید",
        "discount": "🎁 کد تخفیف",
        "support": "💬 پشتیبانی",
        "admin_panel": "⚙️ پنل ادمین",
        "change_lang": "🌐 تغییر زبان",
        "back": "🔙 بازگشت",
        "no_products": "فعلاً محصولی موجود نیست.",
        "product_list": "🛍 لیست محصولات:\n\n",
        "buy": "🛒 خرید",
        "back_to_list": "🔙 بازگشت به لیست",
        "out_of_stock": "متأسفانه موجودی این محصول تمام شده است.",
        "invoice_sent": "فاکتور ارسال شد.\nمبلغ قابل پرداخت: **{amount} Stars**",
        "success_file": "✅ خرید موفق!\nمحصول: {name}",
        "success_license": "✅ خرید موفق!\n\nمحصول: **{name}**\nکلید شما:\n`{key}`\n\nاین کلید را در جای امن نگه دارید.",
        "no_history": "شما هنوز خریدی نداشته‌اید.",
        "history_title": "📜 تاریخچه خریدهای شما:\n\n",
        "support_text": "💬 پشتیبانی\n\nبرای ارتباط با پشتیبانی پیام دهید.",
        "enter_discount": "کد تخفیف خود را وارد کنید:\n\n(برای لغو /cancel را بفرستید)",
        "discount_ok": "✅ کد تخفیف **{code}** ({percent}٪) فعال شد.",
        "discount_invalid": "❌ کد تخفیف نامعتبر یا منقضی شده است.",
        "lang_changed": "✅ زبان با موفقیت تغییر کرد.",
        "choose_lang": "🌐 لطفاً زبان مورد نظر خود را انتخاب کنید:",
    },
    "ru": {
        "welcome": "Привет, {name} 👋\n\nДобро пожаловать в магазин цифровых товаров!\nПожалуйста, выберите язык:",
        "main_menu": "Привет, {name} 👋\nГлавное меню:",
        "products": "🛍 Товары",
        "history": "📜 История покупок",
        "discount": "🎁 Промокод",
        "support": "💬 Поддержка",
        "admin_panel": "⚙️ Админ-панель",
        "change_lang": "🌐 Сменить язык",
        "back": "🔙 Назад",
        "no_products": "Пока нет доступных товаров.",
        "product_list": "🛍 Список товаров:\n\n",
        "buy": "🛒 Купить",
        "back_to_list": "🔙 Назад к списку",
        "out_of_stock": "К сожалению, этот товар закончился.",
        "invoice_sent": "Счёт отправлен.\nСумма к оплате: **{amount} Stars**",
        "success_file": "✅ Покупка успешна!\nТовар: {name}",
        "success_license": "✅ Покупка успешна!\n\nТовар: **{name}**\nВаш ключ:\n`{key}`\n\nСохраните этот ключ.",
        "no_history": "У вас пока нет покупок.",
        "history_title": "📜 История ваших покупок:\n\n",
        "support_text": "💬 Поддержка\n\nНапишите в поддержку.",
        "enter_discount": "Введите промокод:\n\n(Для отмены отправьте /cancel)",
        "discount_ok": "✅ Промокод **{code}** ({percent}%) активирован.",
        "discount_invalid": "❌ Неверный или истёкший промокод.",
        "lang_changed": "✅ Язык успешно изменён.",
        "choose_lang": "🌐 Пожалуйста, выберите язык:",
    },
    "en": {
        "welcome": "Hello {name} 👋\n\nWelcome to the digital products store!\nPlease select your language:",
        "main_menu": "Hello {name} 👋\nMain menu:",
        "products": "🛍 Products",
        "history": "📜 Purchase History",
        "discount": "🎁 Discount Code",
        "support": "💬 Support",
        "admin_panel": "⚙️ Admin Panel",
        "change_lang": "🌐 Change Language",
        "back": "🔙 Back",
        "no_products": "No products available yet.",
        "product_list": "🛍 Product list:\n\n",
        "buy": "🛒 Buy",
        "back_to_list": "🔙 Back to list",
        "out_of_stock": "Sorry, this product is out of stock.",
        "invoice_sent": "Invoice sent.\nAmount to pay: **{amount} Stars**",
        "success_file": "✅ Purchase successful!\nProduct: {name}",
        "success_license": "✅ Purchase successful!\n\nProduct: **{name}**\nYour key:\n`{key}`\n\nPlease keep this key safe.",
        "no_history": "You have no purchases yet.",
        "history_title": "📜 Your purchase history:\n\n",
        "support_text": "💬 Support\n\nPlease contact support.",
        "enter_discount": "Enter your discount code:\n\n(Send /cancel to cancel)",
        "discount_ok": "✅ Discount code **{code}** ({percent}%) activated.",
        "discount_invalid": "❌ Invalid or expired discount code.",
        "lang_changed": "✅ Language changed successfully.",
        "choose_lang": "🌐 Please select your language:",
    }
}

def t(key: str, lang: str = "fa", **kwargs) -> str:
    """دریافت متن ترجمه شده"""
    text = TEXTS.get(lang, TEXTS["fa"]).get(key, TEXTS["fa"].get(key, key))
    return text.format(**kwargs) if kwargs else text

# ================== دیتابیس ==================
def init_db():
    conn = sqlite3.connect("shop.db")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price INTEGER NOT NULL,
            photo_file_id TEXT,
            product_type TEXT NOT NULL,
            file_id TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS licenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            license_key TEXT NOT NULL,
            is_used INTEGER DEFAULT 0,
            used_by INTEGER,
            used_at TEXT,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            product_id INTEGER,
            amount INTEGER,
            discount_code TEXT,
            final_amount INTEGER,
            payload TEXT,
            status TEXT DEFAULT 'pending',
            delivered_content TEXT,
            created_at TEXT,
            paid_at TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS discounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE,
            percent INTEGER,
            max_uses INTEGER,
            used_count INTEGER DEFAULT 0,
            is_active INTEGER DEFAULT 1
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            full_name TEXT,
            language TEXT DEFAULT 'fa',
            joined_at TEXT
        )
    """)

    # اضافه کردن ستون language اگر وجود ندارد (برای آپدیت دیتابیس قدیمی)
    try:
        c.execute("ALTER TABLE users ADD COLUMN language TEXT DEFAULT 'fa'")
    except:
        pass

    conn.commit()
    conn.close()

def get_db():
    return sqlite3.connect("shop.db")

def get_user_lang(user_id: int) -> str:
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT language FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    conn.close()
    return row[0] if row and row[0] else "fa"

def set_user_lang(user_id: int, lang: str):
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE users SET language=? WHERE user_id=?", (lang, user_id))
    conn.commit()
    conn.close()

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS

def get_product(product_id: int):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM products WHERE id=? AND is_active=1", (product_id,))
    row = c.fetchone()
    conn.close()
    return row

def get_available_license(product_id: int):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id, license_key FROM licenses WHERE product_id=? AND is_used=0 LIMIT 1", (product_id,))
    row = c.fetchone()
    conn.close()
    return row

def mark_license_used(license_id: int, user_id: int):
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "UPDATE licenses SET is_used=1, used_by=?, used_at=? WHERE id=?",
        (user_id, datetime.now().isoformat(), license_id)
    )
    conn.commit()
    conn.close()

def apply_discount(code: str, amount: int):
    if not code:
        return amount, None
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "SELECT id, percent, max_uses, used_count FROM discounts WHERE code=? AND is_active=1",
        (code.upper(),)
    )
    row = c.fetchone()
    if not row:
        conn.close()
        return amount, None
    disc_id, percent, max_uses, used_count = row
    if max_uses > 0 and used_count >= max_uses:
        conn.close()
        return amount, None
    final = max(1, int(amount * (100 - percent) / 100))
    c.execute("UPDATE discounts SET used_count = used_count + 1 WHERE id=?", (disc_id,))
    conn.commit()
    conn.close()
    return final, code.upper()

# ================== منوی اصلی ==================
def main_keyboard(user_id: int, lang: str):
    keyboard = [
        [InlineKeyboardButton(t("products", lang), callback_data="catalog")],
        [InlineKeyboardButton(t("history", lang), callback_data="history")],
        [InlineKeyboardButton(t("discount", lang), callback_data="enter_discount")],
        [InlineKeyboardButton(t("support", lang), callback_data="support")],
        [InlineKeyboardButton(t("change_lang", lang), callback_data="change_lang")],
    ]
    if is_admin(user_id):
        keyboard.append([InlineKeyboardButton(t("admin_panel", lang), callback_data="admin_panel")])
    return InlineKeyboardMarkup(keyboard)

# ================== دستورات کاربر ==================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "INSERT OR IGNORE INTO users (user_id, username, full_name, language, joined_at) VALUES (?,?,?,?,?)",
        (user.id, user.username, user.full_name, "fa", datetime.now().isoformat())
    )
    conn.commit()
    conn.close()

    lang = get_user_lang(user.id)

    # اگر زبان پیش‌فرض است، منوی انتخاب زبان نشان بده
    if lang == "fa" and not context.user_data.get("lang_selected"):
        keyboard = [
            [InlineKeyboardButton("🇮🇷 فارسی", callback_data="setlang_fa")],
            [InlineKeyboardButton("🇷🇺 Русский", callback_data="setlang_ru")],
            [InlineKeyboardButton("🇬🇧 English", callback_data="setlang_en")],
        ]
        await update.message.reply_text(
            t("welcome", "fa", name=user.first_name),
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return

    await update.message.reply_text(
        t("main_menu", lang, name=user.first_name),
        reply_markup=main_keyboard(user.id, lang)
    )

async def set_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = query.data.split("_")[1]
    set_user_lang(query.from_user.id, lang)
    context.user_data["lang_selected"] = True

    await query.edit_message_text(
        t("lang_changed", lang) + "\n\n" + t("main_menu", lang, name=query.from_user.first_name),
        reply_markup=main_keyboard(query.from_user.id, lang)
    )

async def change_lang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_user_lang(query.from_user.id)
    keyboard = [
        [InlineKeyboardButton("🇮🇷 فارسی", callback_data="setlang_fa")],
        [InlineKeyboardButton("🇷🇺 Русский", callback_data="setlang_ru")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="setlang_en")],
        [InlineKeyboardButton(t("back", lang), callback_data="back_main")],
    ]
    await query.edit_message_text(t("choose_lang", lang), reply_markup=InlineKeyboardMarkup(keyboard))

async def catalog(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_user_lang(query.from_user.id)

    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id, name, price FROM products WHERE is_active=1 ORDER BY id DESC")
    products = c.fetchall()
    conn.close()

    if not products:
        await query.edit_message_text(t("no_products", lang), reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton(t("back", lang), callback_data="back_main")]]
        ))
        return

    text = t("product_list", lang)
    keyboard = []
    for p in products:
        text += f"• {p[1]} — {p[2]} Stars\n"
        keyboard.append([InlineKeyboardButton(f"{p[1]} ({p[2]}⭐)", callback_data=f"product_{p[0]}")])
    keyboard.append([InlineKeyboardButton(t("back", lang), callback_data="back_main")])
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def show_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_user_lang(query.from_user.id)
    product_id = int(query.data.split("_")[1])
    product = get_product(product_id)
    if not product:
        await query.edit_message_text("Product not found.")
        return

    text = f"📦 **{product[1]}**\n\n{product[2] or ''}\n\n💰 {product[3]} Stars"
    keyboard = [
        [InlineKeyboardButton(t("buy", lang), callback_data=f"buy_{product_id}")],
        [InlineKeyboardButton(t("back_to_list", lang), callback_data="catalog")]
    ]

    if product[4]:
        await query.message.delete()
        await context.bot.send_photo(
            chat_id=query.message.chat_id,
            photo=product[4],
            caption=text,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

async def buy_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_user_lang(query.from_user.id)
    product_id = int(query.data.split("_")[1])
    product = get_product(product_id)
    if not product:
        return

    if product[5] == "license":
        if not get_available_license(product_id):
            await query.edit_message_text(t("out_of_stock", lang))
            return

    discount_code = context.user_data.get("discount_code")
    final_amount, applied_code = apply_discount(discount_code, product[3])

    conn = get_db()
    c = conn.cursor()
    payload = f"order_{query.from_user.id}_{product_id}_{int(datetime.now().timestamp())}"
    c.execute(
        "INSERT INTO orders (user_id, product_id, amount, discount_code, final_amount, payload, status, created_at) "
        "VALUES (?,?,?,?,?,?,?,?)",
        (query.from_user.id, product_id, product[3], applied_code, final_amount, payload, "pending", datetime.now().isoformat())
    )
    conn.commit()
    conn.close()

    await context.bot.send_invoice(
        chat_id=query.message.chat_id,
        title=product[1][:32],
        description=(product[2] or "Digital Product")[:255],
        payload=payload,
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice(label=product[1][:32], amount=final_amount)],
    )
    await query.edit_message_text(t("invoice_sent", lang, amount=final_amount), parse_mode="Markdown")

async def precheckout_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.pre_checkout_query.answer(ok=True)

async def successful_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    payment = update.message.successful_payment
    payload = payment.invoice_payload
    user_id = update.effective_user.id
    lang = get_user_lang(user_id)

    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id, product_id FROM orders WHERE payload=? AND status='pending'", (payload,))
    order = c.fetchone()
    if not order:
        await update.message.reply_text("Order not found.")
        conn.close()
        return

    order_id, product_id = order
    product = get_product(product_id)
    delivered = ""

    if product[5] == "file":
        if product[6]:
            await context.bot.send_document(
                chat_id=user_id,
                document=product[6],
                caption=t("success_file", lang, name=product[1])
            )
            delivered = "file_sent"
    else:
        lic = get_available_license(product_id)
        if lic:
            mark_license_used(lic[0], user_id)
            delivered = lic[1]
            await update.message.reply_text(
                t("success_license", lang, name=product[1], key=lic[1]),
                parse_mode="Markdown"
            )
        else:
            await update.message.reply_text(t("out_of_stock", lang))
            delivered = "out_of_stock"

    c.execute(
        "UPDATE orders SET status='paid', paid_at=?, delivered_content=? WHERE id=?",
        (datetime.now().isoformat(), delivered, order_id)
    )
    conn.commit()
    conn.close()
    context.user_data.pop("discount_code", None)

async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_user_lang(query.from_user.id)
    user_id = query.from_user.id

    conn = get_db()
    c = conn.cursor()
    c.execute(
        "SELECT p.name, o.final_amount, o.paid_at, o.delivered_content "
        "FROM orders o JOIN products p ON o.product_id = p.id "
        "WHERE o.user_id=? AND o.status='paid' ORDER BY o.id DESC LIMIT 20",
        (user_id,)
    )
    rows = c.fetchall()
    conn.close()

    if not rows:
        text = t("no_history", lang)
    else:
        text = t("history_title", lang)
        for r in rows:
            text += f"• {r[0]} — {r[1]}⭐\n"
            if r[3] and r[3] not in ("file_sent", "out_of_stock"):
                text += f"  Key: `{r[3]}`\n"
            text += "\n"

    keyboard = [[InlineKeyboardButton(t("back", lang), callback_data="back_main")]]
    await query.edit_message_text(text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))

async def support(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_user_lang(query.from_user.id)
    # آیدی پشتیبانی خود را اینجا قرار دهید
    text = t("support_text", lang) + "\n\n👉 @YourSupportUsername"
    keyboard = [[InlineKeyboardButton(t("back", lang), callback_data="back_main")]]
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def enter_discount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_user_lang(query.from_user.id)
    context.user_data["waiting_discount"] = True
    await query.edit_message_text(t("enter_discount", lang))

async def receive_discount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("waiting_discount"):
        return
    lang = get_user_lang(update.effective_user.id)
    code = update.message.text.strip().upper()
    context.user_data["waiting_discount"] = False

    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT percent, max_uses, used_count FROM discounts WHERE code=? AND is_active=1", (code,))
    row = c.fetchone()
    conn.close()

    if row and (row[1] == 0 or row[2] < row[1]):
        context.user_data["discount_code"] = code
        await update.message.reply_text(t("discount_ok", lang, code=code, percent=row[0]), parse_mode="Markdown")
    else:
        await update.message.reply_text(t("discount_invalid", lang))

async def back_main(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = get_user_lang(query.from_user.id)
    await query.edit_message_text(
        t("main_menu", lang, name=query.from_user.first_name),
        reply_markup=main_keyboard(query.from_user.id, lang)
    )

# ================== پنل ادمین (به زبان فارسی ثابت) ==================
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not is_admin(query.from_user.id):
        return
    keyboard = [
        [InlineKeyboardButton("➕ افزودن محصول", callback_data="admin_add_product")],
        [InlineKeyboardButton("🔑 افزودن لایسنس", callback_data="admin_add_licenses")],
        [InlineKeyboardButton("🏷 افزودن کد تخفیف", callback_data="admin_add_discount")],
        [InlineKeyboardButton("📋 لیست محصولات", callback_data="admin_list_products")],
        [InlineKeyboardButton("🔙 بازگشت", callback_data="back_main")],
    ]
    await query.edit_message_text("⚙️ پنل مدیریت:", reply_markup=InlineKeyboardMarkup(keyboard))

# (بقیه توابع ادمین دقیقاً مثل نسخه قبلی هستند - برای کوتاه شدن اینجا خلاصه می‌کنم)
# شما می‌توانید توابع ادمین را از کد قبلی کپی کنید، چون زبان ادمین فارسی ثابت است.

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("Cancelled / لغو شد / Отменено")
    return ConversationHandler.END

# ================== اصلی ==================
def main():
    if not BOT_TOKEN:
        print("BOT_TOKEN not set!")
        return

    init_db()
    app = Application.builder().token(BOT_TOKEN).build()

    # ConversationHandlerها را از کد قبلی کپی کنید (بدون تغییر)

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("cancel", cancel))
    app.add_handler(CallbackQueryHandler(set_language, pattern="^setlang_"))
    app.add_handler(CallbackQueryHandler(change_lang, pattern="^change_lang$"))
    app.add_handler(CallbackQueryHandler(catalog, pattern="^catalog$"))
    app.add_handler(CallbackQueryHandler(show_product, pattern="^product_"))
    app.add_handler(CallbackQueryHandler(buy_product, pattern="^buy_"))
    app.add_handler(CallbackQueryHandler(history, pattern="^history$"))
    app.add_handler(CallbackQueryHandler(support, pattern="^support$"))
    app.add_handler(CallbackQueryHandler(enter_discount, pattern="^enter_discount$"))
    app.add_handler(CallbackQueryHandler(back_main, pattern="^back_main$"))
    app.add_handler(CallbackQueryHandler(admin_panel, pattern="^admin_panel$"))

    app.add_handler(PreCheckoutQueryHandler(precheckout_callback))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receive_discount))

    print("Bot is running...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()

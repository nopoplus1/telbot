from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, CallbackQueryHandler,
    MessageHandler, ContextTypes, filters
)

TOKEN = "8853561330:AAEf7Q6mmvC2vI_dCPZ5EisWbTHoERaCWtg"
ADMIN_ID =7518937467 # آیدی عددی ادمین
CARD_NUMBER = "62198619"  # شماره کارت
CARD_NAME = "بغدادی"
PRICE = "300تومان"

# وضعیت‌ها
AWAITING_RECEIPT = set()   # کاربرانی که باید فیش بفرستن
PENDING_CONFIG = {}        # admin_id -> user_id (ادمین در حال ارسال کانفیگ)

###
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "🛒 ربات خرید و فروش اکانت گیم\n\n"
        
        f"💰 مبلغ: {PRICE}\n\n"
        "برای ثبت سفارش دکمه زیر رو بزن."
    )
    keyboard = [[InlineKeyboardButton("✅ خرید", callback_data="buy")]]
    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "buy":
        AWAITING_RECEIPT.add(query.from_user.id)
        await query.edit_message_text(
            "💳 لطفاً مبلغ زیر رو به این کارت واریز کن:\n\n"
            f"شماره کارت:\n`{CARD_NUMBER}`\n"
            f"{CARD_NAME}\n"
            f"💰 مبلغ: {PRICE}\n\n"
            "📸 بعد از واریز، عکس فیش پرداخت رو همینجا بفرست.",
            parse_mode="Markdown"
        )

    elif data.startswith("approve_"):
        user_id = int(data.split("_")[1])
        PENDING_CONFIG[query.from_user.id] = user_id
        await query.edit_message_caption(
            caption=query.message.caption + "\n\n✅ تایید شد"
        )
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"✍️ حالاجیمیل و رمز جیمیل  رو تایپ کن تا برای کاربر {user_id} ارسال بشه."
        )

    elif data.startswith("reject_"):
        user_id = int(data.split("_")[1])
        await query.edit_message_caption(
            caption=query.message.caption + "\n\n❌ رد شد"
        )
        await context.bot.send_message(
            chat_id=user_id,
            text="❌ فیش پرداخت شما تایید نشد. لطفاً با پشتیبانی تماس بگیر."
        )


async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id not in AWAITING_RECEIPT:
        return

    AWAITING_RECEIPT.discard(user.id)

    keyboard = [[
        InlineKeyboardButton("✅ تایید", callback_data=f"approve_{user.id}"),
        InlineKeyboardButton("❌ رد", callback_data=f"reject_{user.id}"),
    ]]
    caption = (
        "🔔 فیش جدید\n\n"
        f"نام: {user.full_name}\n"
        f"یوزرنیم: @{user.username}\n"
        f"آیدی: {user.id}"
    )
    # ارسال عکس فیش به ادمین
    await context.bot.send_photo(
        chat_id=ADMIN_ID,
        photo=update.message.photo[-1].file_id,
        caption=caption,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    await update.message.reply_text(
        "✅ فیش شما دریافت شد و در حال بررسیه. لطفاً منتظر بمون."
    )


async def admin_config_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_id = update.effective_user.id
    if admin_id not in PENDING_CONFIG:
        return

    user_id = PENDING_CONFIG.pop(admin_id)
    config_text = update.message.text

    await context.bot.send_message(
        chat_id=user_id,
        text=f"✅ پرداخت تایید شد. جیمیل و رمز جیمیل  شما:\n\n`{config_text}`",
        parse_mode="Markdown"
    )
    await update.message.reply_text("✅ جیمیل و رمز جیمیل برای کاربر ارسال شد.")


def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.PHOTO, photo_handler))
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND & filters.User(ADMIN_ID),
        admin_config_handler
    ))
  

    print("ربات در حال اجراست...")
    app.run_polling()


if __name__ == "__main__":
    main()

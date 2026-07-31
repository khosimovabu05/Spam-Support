from aiogram import Bot, Dispatcher, F
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import asyncio

from config import BOT_TOKEN, ADMIN_ID

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)

dp = Dispatcher()


class Form(StatesGroup):
    username = State()


# Foydalanuvchi ID larini vaqtincha saqlash
users = {}


@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()

    await message.answer(
        "👋 <b>Assalomu alaykum!</b>\n\n"
        "⚠️ Telegram akkauntingiz spam chekloviga tushganidan afsusdamiz.\n\n"
        "Biz sizni spamdan chiqarishga yordam beramiz.\n\n"
        "📩 Iltimos, Telegram username'ingizni yuboring.\n"
        "Masalan: <code>@username</code>"
    )

    await state.set_state(Form.username)


@dp.message(Form.username)
async def get_username(message: Message, state: FSMContext):
    await state.update_data(username=message.text)

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Ha", callback_data="yes")],
            [InlineKeyboardButton(text="❌ Yo'q", callback_data="no")]
        ]
    )

    await message.answer(
        "📨 Murojaatingizni adminga yuborishni tasdiqlaysizmi?",
        reply_markup=keyboard
    )


@dp.callback_query(F.data == "yes")
async def yes(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()

    username_text = data["username"]

    full_name = callback.from_user.full_name
    tg_username = (
        f"@{callback.from_user.username}"
        if callback.from_user.username
        else "Mavjud emas"
    )

    user_id = callback.from_user.id

    users[user_id] = True

    await bot.send_message(
        ADMIN_ID,
        f"""📩 <b>Yangi murojaat!</b>

👤 Ism: {full_name}
🔗 Username: {tg_username}
🆔 ID: <code>{user_id}</code>

📨 Foydalanuvchi yuborgan:

{username_text}
"""
    )

    await callback.message.edit_text(
        "✅ Murojaatingiz yuborildi.\n\n"
        "⏳ Admin tez orada siz bilan bog'lanadi."
    )

    await state.clear()
    await callback.answer()


@dp.callback_query(F.data == "no")
async def no(callback: CallbackQuery, state: FSMContext):
    await state.clear()

    await callback.message.edit_text(
        "❌ Murojaat bekor qilindi.\n\n"
        "Qayta yuborish uchun /start ni bosing."
    )

    await callback.answer()
    
@dp.message(F.reply_to_message, F.from_user.id == ADMIN_ID)
async def admin_reply(message: Message):
    try:
        reply_text = message.reply_to_message.text

        if "🆔 ID:" not in reply_text:
            return

        user_id = int( reply_text.split("🆔 ID: <code>")[1].split("</code>")[0] )

        await bot.send_message(
            user_id,
            f"💬 <b>Admin javobi:</b>

{message.text}"
        )

        await message.reply("✅ Javob foydalanuvchiga yuborildi.")

    except Exception as e:
        await message.reply(f"❌ Xatolik: {e}")


async def main():
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
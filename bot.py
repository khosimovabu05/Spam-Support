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


@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "👋 <b>Assalomu alaykum!</b>\n\n"
        "⚠️ Telegram akkauntingiz spam chekloviga tushganidan afsusdamiz, "
        "Sizni akkauntingizni spamdan chiqarishga yordam beramiz.\n\n"
        "📩 Iltimos, Adminga username'ingizni yuboring.\n"
        "Shundagina Admin aiz bilan bog'lana oladi"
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
        "📨 Murojaat Habaringizni adminga yubormoqchimisiz?",
        reply_markup=keyboard
    )


@dp.callback_query(F.data == "yes")
async def yes(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    username = data["username"]

    await bot.send_message(
        ADMIN_ID,
        f"📩 <b>Yangi murojaat!</b>\n\n"
        f"👤 Username: {username}"
    )

    await callback.message.edit_text(
        "✅ Murojaatingiz muvaffaqiyatli yuborildi!\n\n"
        "⏳ Tez orada adminlarimiz siz bilan bog'lanishadi."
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


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
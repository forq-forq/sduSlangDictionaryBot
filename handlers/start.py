from aiogram import Router
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandStart

router = Router()

def get_main_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Словарь"), KeyboardButton(text="🎲 Случайное слово")],
            [KeyboardButton(text="🔍 Поиск"), KeyboardButton(text="✍️ Предложить слово")]
        ],
        resize_keyboard=True
    )
    return keyboard

@router.message(CommandStart())
async def cmd_start(message: Message):
    text = (
        "Привет! Я словарь сленга SDU (SDU Slang Dictionary) 🎓\n\n"
        "Здесь ты найдешь значения академических терминов, локаций и сленговых выражений нашего университета.\n\n"
        "Используй меню ниже для навигации, или просто отправь мне слово для поиска!"
    )
    await message.answer(text, reply_markup=get_main_keyboard())

@router.message(lambda msg: msg.text == "🔍 Поиск")
async def cmd_search_prompt(message: Message):
    await message.answer("Просто отправьте мне любое слово или фразу, и я постараюсь найти его в словаре!")

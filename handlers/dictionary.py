from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from database.db_manager import DatabaseManager
from keyboards.inline_markup import get_pagination_keyboard, get_random_word_keyboard

router = Router()

def format_word(word):
    return (
        f"📖 <b>Термин:</b> {word.term}\n\n"
        f"🏷 <b>Категория:</b> {word.category}\n"
        f"💡 <b>Значение:</b> {word.definition}\n"
        f"🌍 <b>Происхождение:</b> {word.origin}"
    )

@router.message(F.text == "📚 Словарь")
async def show_dictionary(message: Message):
    word, total = await DatabaseManager.get_word_paginated(0)
    if not word:
        await message.answer("Словарь пока пуст.")
        return

    text = format_word(word)
    text += f"\n\n<i>Слово 1 из {total}</i>"
    await message.answer(text, reply_markup=get_pagination_keyboard(0, total), parse_mode="HTML")

@router.message(F.text == "🎲 Случайное слово")
async def show_random_word(message: Message):
    word = await DatabaseManager.get_random_word()
    if not word:
        await message.answer("Словарь пока пуст.")
        return

    text = format_word(word)
    await message.answer(text, reply_markup=get_random_word_keyboard(), parse_mode="HTML")

@router.callback_query(F.data.startswith("dict_page_"))
async def process_pagination(callback: CallbackQuery):
    action = callback.data.split("_")[2]
    if action == "none":
        await callback.answer()
        return

    offset = int(action)
    word, total = await DatabaseManager.get_word_paginated(offset)
    if not word:
        await callback.answer("Ошибка: слово не найдено.")
        return

    text = format_word(word)
    text += f"\n\n<i>Слово {offset + 1} из {total}</i>"
    
    # Check if text is same to avoid MessageNotModified error
    if callback.message.text and callback.message.html_text != text:
        await callback.message.edit_text(
            text, 
            reply_markup=get_pagination_keyboard(offset, total), 
            parse_mode="HTML"
        )
    await callback.answer()

@router.callback_query(F.data == "dict_random")
async def process_random(callback: CallbackQuery):
    word = await DatabaseManager.get_random_word()
    if not word:
        await callback.answer("Словарь пока пуст.")
        return

    text = format_word(word)
    await callback.message.edit_text(text, reply_markup=get_random_word_keyboard(), parse_mode="HTML")
    await callback.answer()

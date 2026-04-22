from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_pagination_keyboard(current_offset: int, total_count: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    
    # Back button
    if current_offset > 0:
        builder.button(text="⬅️ Назад", callback_data=f"dict_page_{current_offset - 1}")
    else:
        builder.button(text="⬅️ Назад", callback_data="dict_page_none") # Inactive or looping can be handled

    # Random button
    builder.button(text="🎲 Случайное слово", callback_data="dict_random")

    # Forward button
    if current_offset < total_count - 1:
        builder.button(text="Вперед ➡️", callback_data=f"dict_page_{current_offset + 1}")
    else:
        builder.button(text="Вперед ➡️", callback_data="dict_page_none")

    builder.adjust(3)
    return builder.as_markup()

def get_random_word_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🎲 Случайное слово", callback_data="dict_random")
    return builder.as_markup()

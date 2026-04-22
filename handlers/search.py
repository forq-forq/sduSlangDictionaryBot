from aiogram import Router, F
from aiogram.types import Message
from thefuzz import process, fuzz
from database.db_manager import DatabaseManager
from handlers.dictionary import format_word
import logging

router = Router()

# Simple in-memory cache for search
_words_cache = []

async def load_cache():
    global _words_cache
    _words_cache = await DatabaseManager.get_all_words()
    logging.info(f"Loaded {len(_words_cache)} words into search cache.")

@router.message(F.text & ~F.text.startswith('/'))
async def process_search(message: Message):
    # Ignore specific buttons handled elsewhere
    if message.text in ["📚 Словарь", "🎲 Случайное слово", "🔍 Поиск", "✍️ Предложить слово"]:
        return

    query = message.text.lower()
    
    # Reload cache if empty (e.g. first run)
    global _words_cache
    if not _words_cache:
        _words_cache = await DatabaseManager.get_all_words()

    if not _words_cache:
        await message.answer("Словарь пока пуст.")
        return

    # 1. Direct substring match in term (highest priority)
    for word in _words_cache:
        if query in word.term.lower():
            text = f"🔍 <b>Найдено точное совпадение:</b>\n\n" + format_word(word)
            await message.answer(text, parse_mode="HTML")
            return

    # 2. Fuzzy match on terms only (using partial_ratio for prefix/suffix matches)
    terms = [w.term.lower() for w in _words_cache]
    best_term_match = process.extractOne(query, terms, scorer=fuzz.partial_ratio)

    if best_term_match and best_term_match[1] >= 85:
        match_term, score = best_term_match
        word = next(w for w in _words_cache if w.term.lower() == match_term)
        text = f"🔍 <b>Найдено совпадение ({score}%):</b>\n\n" + format_word(word)
        await message.answer(text, parse_mode="HTML")
        return

    # 3. Global fuzzy match (term + definition) as fallback
    search_mapping = {f"{w.term.lower()} {w.definition.lower()}": w for w in _words_cache}
    best_global_match = process.extractOne(
        query, 
        list(search_mapping.keys()), 
        scorer=fuzz.token_set_ratio
    )

    if best_global_match and best_global_match[1] >= 70:
        match_str, score = best_global_match
        word = search_mapping[match_str]
        text = f"🔍 <b>Найдено по описанию ({score}%):</b>\n\n" + format_word(word)
        await message.answer(text, parse_mode="HTML")
        return

    await message.answer("К сожалению, я не нашел подходящего слова в словаре 😔. Вы можете предложить его через кнопку «✍️ Предложить слово».")

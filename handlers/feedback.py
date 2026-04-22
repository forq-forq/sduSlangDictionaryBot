import time
from aiogram import Router, F, Bot
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import ADMIN_ID

router = Router()

class FeedbackState(StatesGroup):
    waiting_for_word = State()

# Anti-spam dict: {user_id: last_timestamp}
COOLDOWN_SECONDS = 300  # 5 minutes
user_cooldowns = {}

@router.message(F.text == "✍️ Предложить слово")
async def cmd_feedback(message: Message, state: FSMContext):
    user_id = message.from_user.id
    current_time = time.time()
    
    if user_id in user_cooldowns:
        time_passed = current_time - user_cooldowns[user_id]
        if time_passed < COOLDOWN_SECONDS:
            remaining = int(COOLDOWN_SECONDS - time_passed)
            minutes = remaining // 60
            seconds = remaining % 60
            await message.answer(f"⏳ Пожалуйста, подождите. Вы сможете предложить новое слово через {minutes} мин {seconds} сек.")
            return

    await message.answer(
        "Напишите слово или выражение, которое вы хотите добавить в словарь, а также его значение.\n\n"
        "Если передумали, просто нажмите любую другую кнопку меню."
    )
    await state.set_state(FeedbackState.waiting_for_word)

@router.message(FeedbackState.waiting_for_word, F.text)
async def process_feedback_word(message: Message, state: FSMContext, bot: Bot):
    # If user pressed a menu button instead of typing feedback
    if message.text in ["📚 Словарь", "🎲 Случайное слово", "🔍 Поиск", "✍️ Предложить слово"]:
        await state.clear()
        return

    user_id = message.from_user.id
    username = f"@{message.from_user.username}" if message.from_user.username else "No username"
    
    feedback_text = message.text
    admin_msg = f"📩 <b>Новая заявка на добавление слова:</b>\n\nUser ID: <code>{user_id}</code> ({username})\nТекст заявки:\n{feedback_text}"
    
    if ADMIN_ID:
        try:
            await bot.send_message(chat_id=ADMIN_ID, text=admin_msg, parse_mode="HTML")
            # Set cooldown only if successfully sent to admin
            user_cooldowns[user_id] = time.time()
            await message.answer("✅ Ваша заявка успешно отправлена администратору! Спасибо за вклад в словарь.")
        except Exception as e:
            await message.answer("❌ Произошла ошибка при отправке заявки администратору.")
    else:
        await message.answer("⚠️ В системе не настроен администратор для приема заявок.")

    await state.clear()

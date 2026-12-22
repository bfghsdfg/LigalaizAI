import asyncio
import logging
import os
from collections import defaultdict

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from openai import AsyncOpenAI

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("LigalaizAI")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

if not TELEGRAM_BOT_TOKEN:
    raise RuntimeError("The TELEGRAM_BOT_TOKEN environment variable is not set.")
if not DEEPSEEK_API_KEY:
    raise RuntimeError("The DEEPSEEK_API_KEY environment variable is not set.")

bot = Bot(token=TELEGRAM_BOT_TOKEN)
dp = Dispatcher()
client = AsyncOpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com",
)

# Short in-memory conversation history for each Telegram user.
history = defaultdict(list)
MAX_HISTORY_MESSAGES = 12
SYSTEM_PROMPT = (
    "Ты LigalaizAI — дружелюбный ИИ-помощник. "
    "Отвечай по-русски, если пользователь не попросил другой язык. "
    "Пиши понятно и по делу."
)


@dp.message(CommandStart())
async def start_handler(message: Message) -> None:
    await message.answer(
        "Привет! Я LigalaizAI, ИИ-бот на базе DeepSeek.\n\n"
        "Просто напиши мне сообщение — отвечу.\n"
        "/clear — очистить историю диалога."
    )


@dp.message(Command("clear"))
async def clear_handler(message: Message) -> None:
    history.pop(message.from_user.id, None)
    await message.answer("История диалога очищена.")


@dp.message(F.text)
async def chat_handler(message: Message) -> None:
    user_id = message.from_user.id
    user_text = message.text.strip()
    if not user_text:
        return

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history[user_id])
    messages.append({"role": "user", "content": user_text})

    try:
        response = await client.chat.completions.create(
            model=DEEPSEEK_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=2000,
        )
        answer = response.choices[0].message.content
        if not answer:
            answer = "Не получилось получить текстовый ответ. Попробуй ещё раз."

        history[user_id].extend(
            [
                {"role": "user", "content": user_text},
                {"role": "assistant", "content": answer},
            ]
        )
        history[user_id] = history[user_id][-MAX_HISTORY_MESSAGES:]
        await message.answer(answer)

    except Exception:
        logger.exception("DeepSeek request failed")
        await message.answer(
            "Не удалось получить ответ от ИИ. Попробуй немного позже."
        )


@dp.message()
async def unsupported_handler(message: Message) -> None:
    await message.answer("Пока я умею отвечать на текстовые сообщения.")


async def main() -> None:
    logger.info("Starting LigalaizAI")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

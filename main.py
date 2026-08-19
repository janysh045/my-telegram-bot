import os
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.storage.memory import MemoryStorage
import yt_dlp

# Жүктөлө турган папканы текшерүү
if not os.path.exists("downloads"):
    os.makedirs("downloads")

# Токениңизди бул жерге жазасыз
TOKEN = "8948619998:AAGgsQYXpWvFmOgS4T5j92KhvSCA68QDmZw"
ADMIN_ID = 6704696780

bot = Bot(token=TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

users_set = set()

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    users_set.add(message.from_user.id)
    await message.answer(
        f"Салам, {message.from_user.first_name}! 👋\n\n"
        "Instagram'дан видео жүктөө үчүн шилтемени жибериңиз! 📥"
    )

@dp.message(Command("stats"))
async def cmd_stats(message: types.Message):
    if message.from_user.id == ADMIN_ID:
        await message.answer(f"📊 Колдонуучулар саны: {len(users_set)} киши.")
    else:
        await message.answer("Бул буйрук админ үчүн гана! ❌")

@dp.message()
async def download_video(message: types.Message):
    url = message.text
    if "instagram.com" in url:
        users_set.add(message.from_user.id)
        
        status_msg = await message.answer("⏳ Видео жүккө алынууда, сураныч күтө туруңуз...")

        filename = None
        try:
            ydl_opts = {
                "format": "best",
                "outtmpl": "downloads/%(id)s.%(ext)s",
                "noplaylist": True,
                "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)

            await message.answer_video(types.FSInputFile(filename))
            await bot.delete_message(chat_id=message.chat.id, message_id=status_msg.message_id)

        except Exception as e:
            await message.answer(f"❌ Ката кетти: {e}")

        finally:
            if filename and os.path.exists(filename):
                try:
                    os.remove(filename)
                except:
                    pass
    else:
        await message.answer("Сураныч, туура Instagram шилтемени жибериңиз.")

async def main():
    print("Бот ишке кирди...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
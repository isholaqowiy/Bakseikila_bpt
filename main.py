import os
import logging
import asyncio
from typing import Optional, Dict, Any, List
from fastapi import FastAPI, Request, Response, status
import httpx
from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import (
    Update, Message, CallbackQuery,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from aiogram.filters import Command
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="SB S24 Match Center Bot")

bot = Bot(
    token=settings.BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()
router = Router()

# In-memory simple storage for basic stats tracking
ACTIVE_USERS: set = set()

# Helper: Khmer Main Menu Keyboard
def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🏠 ទំព័រដើម", callback_data="menu_home"),
            InlineKeyboardButton(text="⚽ កីឡា", callback_data="menu_sports")
        ],
        [
            InlineKeyboardButton(text="📅 ការប្រកួត", callback_data="menu_matches"),
            InlineKeyboardButton(text="🔴 កំពុងប្រកួត", callback_data="menu_live")
        ],
        [
            InlineKeyboardButton(text="✅ លទ្ធផល", callback_data="menu_results"),
            InlineKeyboardButton(text="📊 វិភាគ", callback_data="menu_analysis")
        ],
        [
            InlineKeyboardButton(text="🎯 ការព្យាករណ៍", callback_data="menu_predictions"),
            InlineKeyboardButton(text="ℹ️ អំពី", callback_data="menu_about")
        ]
    ])

def get_sports_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="⚽ Football", callback_data="sport_football"),
            InlineKeyboardButton(text="🏀 Basketball", callback_data="sport_basketball")
        ],
        [
            InlineKeyboardButton(text="🎾 Tennis", callback_data="sport_tennis"),
            InlineKeyboardButton(text="🏐 Volleyball", callback_data="sport_volleyball")
        ],
        [
            InlineKeyboardButton(text="⬅️ ត្រឡប់ក្រោយ", callback_data="menu_home")
        ]
    ])

# API Client fetcher
async def fetch_sports_data(endpoint_path: str = "") -> Optional[Dict[Any, Any]]:
    if not settings.SPORTS_API_URL or not settings.SPORTS_API_KEY:
        return None
    url = f"{settings.SPORTS_API_URL.rstrip('/')}/{endpoint_path.lstrip('/')}"
    headers = {"Authorization": f"Bearer {settings.SPORTS_API_KEY}", "x-apisports-key": settings.SPORTS_API_KEY}
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, headers=headers)
            if response.status_code == 200:
                return response.json()
    except Exception as e:
        logger.error(f"Sports API Error: {e}")
    return None

# Commands & Handlers
@router.message(Command("start"))
async def cmd_start(message: Message):
    ACTIVE_USERS.add(message.from_user.id)
    welcome_text = (
        f"សួស្តី <b>{message.from_user.full_name}</b>! សូមស្វាគមន៍មកកាន់ <b>បក្សីកីឡាភ្នាល់ - SB S24</b>\n\n"
        "ศูนย์กลางព័ត៌មានកីឡា និងការវិភាគការប្រកួតជាភាសាខ្មែរ។\n"
        "សូមជ្រើសរើសមុខងារខាងក្រោម៖"
    )
    await message.answer(welcome_text, reply_markup=get_main_menu_keyboard())

@router.message(Command("help"))
async def cmd_help(message: Message):
    help_text = (
        "<b>ជំនួយការប្រើប្រាស់ (Help Guide)</b>\n\n"
        "បញ្ជាដែលមាន៖\n"
        "/start - เริ่มต้นใช้งาน\n"
        "/help - បង្ហាញជំនួយ\n"
        "/menu - បង្ហាញម៉ឺនុយដើម\n"
        "/matches - មើលការប្រកួត\n"
        "/live - ការប្រកួតផ្ទាល់\n"
        "/results - លទ្ធផលប្រកួត\n"
        "/analysis - ការវិភាគស្ថិតិ\n"
        "/about - អំពីពួកយើង"
    )
    await message.answer(help_text, reply_markup=get_main_menu_keyboard())

@router.message(Command("menu"))
async def cmd_menu(message: Message):
    await message.answer("🏠 <b>ម៉ឺនុយមេ (Main Menu)</b>", reply_markup=get_main_menu_keyboard())

@router.message(Command("matches"))
async def cmd_matches(message: Message):
    data = await fetch_sports_data("fixtures/upcoming")
    if not data:
        await message.answer("📅 <b>ការប្រកួតនាពេលខាងមុខ</b>\n\n⚠️ <i>ទិន្នន័យកីឡាផ្ទាល់មិនទាន់មាន ឬគ្មានការកំណត់ API ទេ។</i>")
    else:
        await message.answer(f"📅 <b>ការប្រកួតនាពេលខាងមុខ:</b>\n<pre>{str(data)[:3500]}</pre>")

@router.message(Command("live"))
async def cmd_live(message: Message):
    data = await fetch_sports_data("fixtures/live")
    if not data:
        await message.answer("🔴 <b>ការប្រកួតកំពុងផ្សាយផ្ទាល់</b>\n\n⚠️ <i>ទិន្នន័យកីឡាផ្ទាល់មិនទាន់មាន ឬគ្មានការកំណត់ API ទេ។</i>")
    else:
        await message.answer(f"🔴 <b>ការប្រកួតផ្ទាល់:</b>\n<pre>{str(data)[:3500]}</pre>")

@router.message(Command("results"))
async def cmd_results(message: Message):
    data = await fetch_sports_data("fixtures/results")
    if not data:
        await message.answer("✅ <b>លទ្ធផលការប្រកួត</b>\n\n⚠️ <i>ទិន្នន័យកីឡាផ្ទាល់មិនទាន់មាន ឬគ្មានការកំណត់ API ទេ។</i>")
    else:
        await message.answer(f"✅ <b>លទ្ធផល:</b>\n<pre>{str(data)[:3500]}</pre>")

@router.message(Command("analysis"))
async def cmd_analysis(message: Message):
    analysis_msg = (
        "📊 <b>ការវិភាគស្ថិតិ និងការព្យាករណ៍</b>\n\n"
        "• <b>ទម្រង់ថ្មីៗ (Recent Form):</b> កំពុងទាញយកទិន្នន័យ...\n"
        "• <b>គ្រាប់បាល់/ពិន្ទຸ:</b> រៀបចំតាមប្រភេទកីឡា\n\n"
        "⚠️ <i>ការព្យាករណ៍ផ្អែកលើស្ថិតិ ហើយមិនអាចធានាលទ្ធផលបានទេ។</i>"
    )
    await message.answer(analysis_msg, reply_markup=get_main_menu_keyboard())

@router.message(Command("about"))
async def cmd_about(message: Message):
    about_text = (
        "ℹ️ <b>អំពី បក្សីកីឡាភ្នាល់ - SB S24</b>\n\n"
        "ប្រព័ន្ធផ្សព្វផ្សាយ និងកណ្តាលព័ត៌មានកីឡា ស្ថិតិ ការវិភាគ និងការព្យាករណ៍កម្រិតខ្ពស់សម្រាប់អ្នកស្នេហាវិស័យកីឡា។\n\n"
        "ចំណាំ៖ ប្រព័ន្ធនេះមិនគាំទ្រការដាក់ប្រាក់ ដកប្រាក់ ឬការភ្នាល់ប្រាក់ពិតប្រាកដទេ។"
    )
    await message.answer(about_text, reply_markup=get_main_menu_keyboard())

# Admin Commands
@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if message.from_user.id != settings.ADMIN_ID:
        await message.answer("⛔ អ្នកគ្មានសិទ្ធិប្រើប្រាស់បញ្ជាទុគ្គលិកនេះទេ។")
        return
    admin_text = (
        "🛠 <b>ផ្ទាំងគ្រប់គ្រងរដ្ឋបាល (Admin Panel)</b>\n\n"
        "/admin_stats - មើលស្ថិតិអ្នកប្រើប្រាស់\n"
        "/admin_broadcast [សារ] - ផ្ញើសារផ្សាយជូនអ្នកប្រើប្រាស់ທັງអស់"
    )
    await message.answer(admin_text)

@router.message(Command("admin_stats"))
async def cmd_admin_stats(message: Message):
    if message.from_user.id != settings.ADMIN_ID:
        return
    await message.answer(f"📊 <b>ស្ថិតិប្រព័ន្ធ:</b>\n- អ្នកប្រើប្រាស់សរុបក្នុងអង្គចងចាំ: {len(ACTIVE_USERS)}")

@router.message(Command("admin_broadcast"))
async def cmd_admin_broadcast(message: Message):
    if message.from_user.id != settings.ADMIN_ID:
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("⚠️ សូមបញ្ចូលសារដែលត្រូវផ្សាយ៖ <code>/admin_broadcast [សាររបស់អ្នក]</code>")
        return
    broadcast_text = parts[1]
    success_count = 0
    for uid in ACTIVE_USERS:
        try:
            await bot.send_message(chat_id=uid, text=f"📢 <b>សេចក្តីប្រកាសពីរដ្ឋបាល៖</b>\n\n{broadcast_text}")
            success_count += 1
        except Exception:
            pass
    await message.answer(f"✅ បានផ្សាយសារជោគជ័យទៅកាន់អ្នកប្រើប្រាស់ចំនួន {success_count} នាក់។")

# Callback Query Routers for Menu Buttons
@router.callback_query(F.data.startswith("menu_"))
async def callback_menu(callback: CallbackQuery):
    action = callback.data.split("_")[1]
    await callback.answer()
    
    if action == "home":
        await callback.message.edit_text(
            f"សួស្តី! សូមស្វាគមន៍មកកាន់ <b>បក្សីកីឡាភ្នាល់ - SB S24</b>\n\nសូមជ្រើសរើសមុខងារខាងក្រោម៖",
            reply_markup=get_main_menu_keyboard()
        )
    elif action == "sports":
        await callback.message.edit_text("⚽ <b>សូមជ្រើសរើសប្រភេទកីឡា៖</b>", reply_markup=get_sports_keyboard())
    elif action == "matches":
        await callback.message.edit_text("📅 <b>ការប្រកួតនាពេលខាងមុខ៖</b>\n\nគ្មានទិន្នន័យ API ពេលនេះទេ។", reply_markup=get_main_menu_keyboard())
    elif action == "live":
        await callback.message.edit_text("🔴 <b>ការប្រកួតផ្ទាល់៖</b>\n\nគ្មានការប្រកួតផ្ទាល់ពេលនេះទេ។", reply_markup=get_main_menu_keyboard())
    elif action == "results":
        await callback.message.edit_text("✅ <b>លទ្ធផលការប្រកួត៖</b>\n\nគ្មានទិន្នន័យពេលនេះទេ។", reply_markup=get_main_menu_keyboard())
    elif action == "analysis":
        await callback.message.edit_text(
            "📊 <b>ការវិភាគស្ថិតិ</b>\n\nការព្យាករណ៍ផ្អែកលើស្ថិតិ ហើយមិនអាចធានាលទ្ធផលបានទេ។",
            reply_markup=get_main_menu_keyboard()
        )
    elif action == "predictions":
        await callback.message.edit_text(
            "🎯 <b>ការព្យាករណ៍ការប្រកួត</b>\n\nការព្យាករណ៍ផ្អែកលើស្ថិតិ ហើយមិនអាចធានាលទ្ធផលបានទេ។",
            reply_markup=get_main_menu_keyboard()
        )
    elif action == "about":
        await callback.message.edit_text(
            "ℹ️ <b>អំពី បក្សីកីឡាភ្នាល់ - SB S24</b>\nប្រព័ន្ធព័ត៌មានកីឡា និងវិភាគស្ថិតិ។",
            reply_markup=get_main_menu_keyboard()
        )

@router.callback_query(F.data.startswith("sport_"))
async def callback_sports(callback: CallbackQuery):
    sport_name = callback.data.split("_")[1].capitalize()
    await callback.answer(f"បានជ្រើសរើសកីឡា: {sport_name}")
    await callback.message.edit_text(
        f"⚽ <b>ប្រភេទកីឡា: {sport_name}</b>\n\nទិន្នន័យសម្រាប់ការប្រកួតកីឡានេះនឹងបង្ហាញនៅទីនេះ។",
        reply_markup=get_main_menu_keyboard()
    )

dp.include_router(router)

# FastAPI Lifespan Webhook Setup
@app.on_event("startup")
async def on_startup():
    webhook_url = f"{settings.RENDER_EXTERNAL_URL.rstrip('/')}/webhook/{settings.WEBHOOK_SECRET}"
    await bot.set_webhook(webhook_url)
    logger.info(f"Webhook set to: {webhook_url}")

@app.on_event("shutdown")
async def on_shutdown():
    await bot.delete_webhook()
    await bot.session.close()
    logger.info("Bot stopped and webhook deleted.")

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post(f"/webhook/{settings.WEBHOOK_SECRET}")
async def telegram_webhook(request: Request) -> Response:
    json_data = await request.json()
    update = Update.model_validate(json_data, context={"bot": bot})
    await dp.feed_update(bot, update)
    return Response(status_code=status.HTTP_200_OK)
Citation: For all generated content, I want you to add citations at the end of each paragraph, like a sentence. [2025-12-28]


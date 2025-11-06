import asyncio
from html.parser import HTMLParser
from itertools import count
from operator import pos
from urllib import response
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import ChatMemberUpdated
from config import BOT_TOKEN, ADMIN_ID, CHANNEL_ID,WEB_APP
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from session import join_channel
import requests
from aiogram.types import ChatJoinRequest
from aiogram.enums import ParseMode
from config import API_URL

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

def post_request(url,params):
    response = requests.post(url, json=params)
    return response

def get_request(url):
    response = requests.get(url)
    return response.json()


@dp.message(CommandStart())
async def start_cmd(message: types.Message):
    payload = message.text.split(maxsplit=1)[1] if len(message.text.split()) > 1 else None
    if payload:
        # you might look up in DB what item "pay_1000" means and its price
        price = requests.get(API_URL+"/api/stars").json()['price']
        price_in_stars = int(payload.split("_")[1])//price
        await bot.send_invoice(
            chat_id=message.chat.id,
            title="Satars Orqali To'lov",
            description=f"Stars Orqali To'lov summa {price_in_stars} stars",
            payload=payload,
            currency="XTR",
            prices=[types.LabeledPrice(label="pay_1000", amount=price_in_stars)],
            start_parameter=payload,
            provider_token="",  # maybe omitted
        )
        return 
    dt = requests.post(f"{API_URL}/check_member", json={"user_id": message.from_user.id})
    data = dt.json()
    cnt = sum(x['is_joined'] for x in data['channels'])
    if not cnt and cnt:
        if data.get("status") == "ok":
            channels = data.get("channels", [])

            # Create empty inline keyboard
            mk = InlineKeyboardMarkup(inline_keyboard=[])

            # Add buttons dynamically
            for channel_dt in channels:
                button = InlineKeyboardButton(
                    text=f"{'✅' if channel_dt['is_joined'] else '❌'} {channel_dt['chat_name']}",
                    url=channel_dt['chat_invite_link']
                )
                # Each button in its own row
                mk.inline_keyboard.append([button])

            # Send message with inline keyboard
            await message.answer(
                "Iltimos, botni ishlatishda quyidagi kanallarga a'zo bo'lishingizni so'raymiz:",
                reply_markup=mk
            )
            return
    url = API_URL + "/user"
    params = {
        "user_id": message.from_user.id,
        "first_name": message.from_user.first_name or "",
        "last_name": message.from_user.last_name or "",
        "user_name": message.from_user.username or "",
        "amount": 0,
        "channels": 0
    }
    markup = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🌐 Open My Web App",
                    web_app=WebAppInfo(url=f"{WEB_APP}?user_id={message.from_user.id}")  # 👈 your web app URL here
                )
            ]
        ]
    )
    user_id = message.from_user.id
    post_request(url, params).status_code
    await message.answer(
        f"🎉 Assalomu alaykum, <a href='tg://user?id={message.from_user.id}'>{message.from_user.first_name}</a>!\n\n😊 Endi @TGzayfkabot botda menyular o‘rniga zamonaviy WebApp joriy qilindi!\n\n🌐 WebApp orqali siz:\n• Kanal va guruhlaringizni boshqarishingiz\n• Zayafkalarni ko‘rish va tasdiqlashingiz\n• Balansni to‘ldirishingiz\n• Ko‘plab boshqa qulay funksiyalardan foydalanishingiz mumkin\n\n🚀 Eng qiziqarli jihati — har bir amal uchun maxsus animatsiyalar mavjud! Harakatlaringiz endi yanada jonli va yoqimli ko‘rinadi.\n\n👨🏻‍💻 Dasturchi: <a href='@ibrohim_pardaboyev2'>Ibrohim</a>", 
        reply_markup=markup, 
        parse_mode="HTML"
    )

from aiogram.types import SuccessfulPayment

    

@dp.pre_checkout_query()
async def pre_checkout_handler(query: types.PreCheckoutQuery):
    await query.answer(ok=True)
    user_id=query.from_user.id
    amt = query.total_amount
    stars_price = requests.get(API_URL+"/api/stars").json()['price']
    uzs=amt*stars_price
    post_request(
        API_URL+f"/user/{user_id}/{uzs}",
        params={}
    )
    markup = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🌐 Open My Web App",
                    web_app=WebAppInfo(url=f"{WEB_APP}?user_id={user_id}")  # 👈 your web app URL here
                )
            ]
        ]
    )
    await bot.send_message(
        user_id,
        f"🎉💰 **To‘lov muvaffaqiyatli amalga oshirildi!** 💰🎉\n\n"
        f"⭐ Stars orqali: **{amt} ⭐**\n"
        f"💵 So‘mda: **{uzs:,}₸**\n\n"
        f"🔔 To‘lovingiz web app’da aks etadi.",
        parse_mode="Markdown",
        reply_markup=markup
    )

    
@dp.my_chat_member()
async def on_admin_added(event: ChatMemberUpdated):
    try:
        if event.chat.type == "channel" or event.chat.type == "group":
            new_status = event.new_chat_member.status
            old_status = event.old_chat_member.status

            if old_status != "administrator" and new_status == "administrator":
                chat_id = event.chat.id
                admin_id = event.from_user.id
                url = API_URL + f"/channel/{chat_id}"
                resp = get_request(url)   
                # await bot.send_message(ADMIN_ID, resp)
                exists = resp['exists']
                if not exists:                             
                    invite_link_obj = await bot.create_chat_invite_link(
                        chat_id=chat_id,
                        name="Auto-generated by bot"
                    )
                    invite_link = invite_link_obj.invite_link
                    params = {
                        "channel_id": chat_id,
                        "user_id": admin_id,
                        "invite_link": invite_link
                    }
                    post_request(API_URL + "/channel",params)
                else:
                    data = resp["data"]
                    invite_link = data['invite_link']
                    
                print(invite_link)
                await bot.send_message(
                    admin_id,
                    f"✅ Bot kanalga admin sifatida qo‘shildim:\n\n"
                    f"📢 Kanal: {event.chat.title}\n"
                    f"🔗 Invite link: {invite_link}"
                )
                await bot.send_message(
                    admin_id,
                    f"Yuklanmoqda Biroz Kuting ..." 
                )

                # User account qo‘shiladi va admin qilinadi
                join_requests = await join_channel(invite_link, bot,admin_id = admin_id)
                post_request(
                    API_URL + "/join_request",
                    params={
                        "channel_id": chat_id,
                        "user_ids": join_requests
                    }
                )

    except Exception as e:
        await bot.send_message(ADMIN_ID, f"⚠️ Xatolik: {e}")


@dp.chat_join_request()
async def on_join_request(update: ChatJoinRequest):
    user = update.from_user
    chat = update.chat
    chat_id = chat.id
    join_requests=[user.id]
    post_request(
        API_URL + "/join_request",
        params={
            "channel_id": chat_id,
            "user_ids": join_requests
        }
    )
    msg = requests.get(API_URL+f"/message/{chat_id}").json()
    if msg:
        try:
            await bot.send_message(
                user.id,
                msg['message'][0]
            )
        except:
            pass

"""ADMIN HANDLER"""

import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext


class AdminStates(StatesGroup):
    waiting_for_price = State()
    waiting_for_broadcast = State()

# ===== GLOBAL =====
stars_price = 1000


# ===== Helper: Show Admin Panel =====
async def show_admin_panel(message_or_callback):
    kb = InlineKeyboardBuilder()
    kb.button(text="⭐ Stars narxini o‘zgartirish", callback_data="change_price_menu")
    kb.button(text="📢 Foydalanuvchilarga xabar yuborish", callback_data="broadcast_menu")
    kb.adjust(1)

    text = "🔧 Admin panel: Quyidagi amallardan birini tanlang."
    if isinstance(message_or_callback, types.Message):
        await message_or_callback.answer(text, reply_markup=kb.as_markup())
    else:
        await message_or_callback.message.edit_text(text, reply_markup=kb.as_markup())


# ===== /admin =====
@dp.message(Command("admin"))
async def admin_panel(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return await message.answer("⛔ Sizda bu bo‘limga kirish huquqi yo‘q.")
    await show_admin_panel(message)


# ===== Stars narxi menyusi =====
@dp.callback_query(F.data == "change_price_menu")
async def change_price_menu(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return

    kb = InlineKeyboardBuilder()
    kb.button(text="💰 Narxni o‘zgartirish", callback_data="change_price")
    kb.button(text="🔙 Orqaga qaytish", callback_data="back_to_admin")
    kb.adjust(1)
    stars_price = requests.get(API_URL+"/api/stars").json()['price']
    await callback.message.edit_text(
        f"⚙️ Hozirgi stars narxi: {stars_price} so‘m\n\nQuyidagi amallardan birini tanlang:",
        reply_markup=kb.as_markup()
    )
    await callback.answer()


# ===== Yangi narxni kiritish =====
@dp.callback_query(F.data == "change_price")
async def change_price_prompt(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return
    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Orqaga qaytish", callback_data="back_to_admin")
    await callback.message.answer("💰 Iltimos, yangi stars narxini kiriting:", reply_markup=kb.as_markup())
    await state.set_state(AdminStates.waiting_for_price)
    await callback.answer()


@dp.message(AdminStates.waiting_for_price)
async def set_new_price(message: types.Message, state: FSMContext):
    global stars_price
    try:
        stars_price = int(message.text)
        post_request(
            API_URL+"/set_stars_price",
            {
                "price": stars_price
            }
        )
        await message.answer(f"✅ Tabriklaymiz! Stars narxi {stars_price} so‘mga o‘zgartirildi.")
    except ValueError:
        await message.answer("❌ Noto‘g‘ri format. Iltimos, faqat raqam kiriting.")
        return
    await state.clear()
    await show_admin_panel(message)


# ===== Xabar yuborish menyusi =====
@dp.callback_query(F.data == "broadcast_menu")
async def broadcast_menu(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return

    kb = InlineKeyboardBuilder()
    kb.button(text="📨 Xabar yuborish", callback_data="send_broadcast")
    kb.button(text="🔙 Orqaga qaytish", callback_data="back_to_admin")
    kb.adjust(1)

    await callback.message.edit_text(
        "📢 Foydalanuvchilarga xabar yuborish bo‘limi.\n\nQuyidagi amallardan birini tanlang:",
        reply_markup=kb.as_markup()
    )
    await callback.answer()


# ===== Xabar yuborish =====
@dp.callback_query(F.data == "send_broadcast")
async def broadcast_prompt(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return

    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Orqaga qaytish", callback_data="back_to_admin")

    await callback.message.answer(
        "📨 Yubormoqchi bo‘lgan xabaringizni kiriting (text, rasm, video, va hokazo):",
        reply_markup=kb.as_markup()
    )
    await state.set_state(AdminStates.waiting_for_broadcast)
    await callback.answer()


@dp.message(AdminStates.waiting_for_broadcast)
async def broadcast_message(message: types.Message, state: FSMContext):
    sent = 0
    failed = 0
    users = requests.get(API_URL+"/users").json()["data"]
    users = [x[1] for x in users]
    for user_id in users:
        try:
            await bot.copy_message(chat_id=user_id, from_chat_id=message.chat.id, message_id=message.message_id)
            sent += 1
            await asyncio.sleep(0.05)
        except Exception:
            failed += 1

    await message.answer(f"✅ Xabar {sent} foydalanuvchiga yuborildi. ❌ {failed} foydalanuvchiga yuborilmadi.")
    await state.clear()
    await show_admin_panel(message)


# ===== Orqaga qaytish =====
@dp.callback_query(F.data == "back_to_admin")
async def back_to_admin(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await show_admin_panel(callback)
    await callback.answer()



async def main():
    print("🚀 Bot ishlamoqda...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

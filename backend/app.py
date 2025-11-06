from ctypes import memset
import datetime
from pydoc import apropos
from shlex import join
from textwrap import indent
from tkinter import NO
from tracemalloc import start
from fastapi import FastAPI, Request, HTTPException
from postgres.postgres_action import execute_query
from postgres.config import DSN
from schemas import (
    CreateUser,
    CreateChannel,
    ChannelUpdate,
    JoinRequest,
    Approve,
    ChannelToJoin
)
from typing import Optional
import os
from aiogram import Bot, Dispatcher, F
from dotenv import load_dotenv
load_dotenv()

bot = Bot(token=os.getenv("BOT_TOKEN"))
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()
origins = [
    "http://localhost:1234",   # your Vue dev server
    "http://127.0.0.1:1234",   # sometimes Vue uses 127.0.0.1
    "http://localhost:5173",   # Vite (if you use it later)
    "http://localhost:3000",   # Vite (if you use it later)
    "https://clergylike-rocky-collegiately.ngrok-free.dev",
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,          # or ["*"] to allow all (not recommended for production)
    allow_credentials=True,
    allow_methods=["*"],            # allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],            # allow all headers
)

"""USERS PART"""

@app.get("/users")
def home():
    """GET ALL USERS"""
    data = execute_query(DSN,"select * from users", (),fetch="all")
    return {"data": data}

@app.post("/user")
def create_user(user: CreateUser):
    """CREATE NEW USER RECORD"""
    # Check if user exists
    user_exists = execute_query(
        DSN, 
        "SELECT * FROM users WHERE user_id = %s", 
        (user.user_id,), 
        fetch="one"
    )

    if user_exists:
        return {"message": "User already exists"}

    # Create new user
    execute_query(
        DSN,
        """
        INSERT INTO users (user_id, first_name, last_name, user_name, amount, channels)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            user.user_id,
            user.first_name,
            user.last_name,
            user.user_name,
            user.amount,
            user.channels
        ),
        commit=True,
        fetch=None
    )

    return {"message": "User created successfully","status": "ok"}


@app.get("/api/stars")
def get_stars_price():
    execute_query(
        DSN,
        "create table if not exists stars (price int)",
        fetch=None,
        commit=True
    )
    price = execute_query(
        DSN,
        "select price from stars",
        fetch="one"
    )
    return {"price": price[0]}

@app.post("/set_stars_price")
async def set_stars_price(req: Request):
    req = await req.json()
    star_price = req['price']
    price = execute_query(
        DSN,
        "select price from stars",
        fetch="one"
    )
    if price:
        execute_query(
            DSN,
            "update stars set price = %s",
            (star_price,),
            fetch=None,
            commit=True
        )
    else:
        execute_query(
            DSN,
            "insert into stars (price) values (%s)",
            (star_price,),
            fetch=None,
            commit=True
        )

@app.get("/user/{user_id}")
def get_user(user_id: int):
    user_details = execute_query(
        DSN,
        "select * from users where user_id=%s",
        (user_id,),
        fetch="one"
    )
    channels = execute_query(
        DSN,
        "select count(*) from channels where user_id = %s",
        (user_id,),
        fetch="one"
    )
    tasdiqlanganlar = execute_query(
        DSN,
        "select count(*) from join_requests jr join channels ch on jr.channel_id = ch.channel_id where ch.user_id = %s and jr.status=%s",
        (user_id,"approved"),
        fetch="one"
    )
    payments = execute_query(
        DSN,
        "select count(*) from payments where user_id = %s and status='approved'",
        (user_id,),
        fetch="one"
    )
    return {
        "user_details": {
            "user_id": user_details[1],
            "first_name": user_details[2],
            "last_name": user_details[3],
            "user_name": user_details[4],
            "amount": user_details[5],
            "channels": channels[0],
            "approved": tasdiqlanganlar[0],
            "payments": payments[0]
        }
    }

"""     CHANNELS UPDATE   """

async def channel_name(channel_id):
    try:
        chat = await bot.get_chat(channel_id)
        return chat.title
    except Exception as e:
        print(f"⚠️ Cannot access channel {channel_id}: {e}")
        return "Bot not in channel"

@app.get("/channels")
async def get_channel_list():
    import asyncio

    try:
        query = """
        SELECT 
            ch.id,
            ch.channel_id,
            ch.user_id,
            ch.auto_approve,
            ch.created_at,
            ch.updated_at,
            ch.invite_link,
            COUNT(jr.id) AS total_requests
        FROM channels AS ch
        LEFT JOIN join_requests AS jr 
            ON ch.channel_id = jr.channel_id
        GROUP BY 
            ch.id, ch.channel_id, ch.user_id, ch.auto_approve,
            ch.created_at, ch.updated_at, ch.invite_link
        ORDER BY total_requests DESC;
        """

        # Fetch all channels with request counts
        channels = execute_query(DSN, query, fetch="all")

        # Prepare async tasks to fetch channel names concurrently
        tasks = [channel_name(data[1]) for data in channels]
        channel_names = await asyncio.gather(*tasks)

        # Combine query result + channel names
        data = [
            {
                "channel_id": row[1],
                "admin_id": row[2],
                "auto_approve": row[3],
                "created_at": row[4],
                "updated_at": row[5],
                "invite_link": row[6],
                "total_requests": row[7],
                "channel_name": name,
            }
            for row, name in zip(channels, channel_names)
        ]

        return {"status": "ok", "result": data}

    except Exception as e:
        print("Error:", e)
        return {"status": "failed", "error": str(e)}

@app.get("/channels/{user_id}")
async def user_channels(user_id: int):
    # PostgreSQL uchun to‘g‘ri SQL so‘rovi
    query = """
        SELECT 
            ch.channel_id, 
            COUNT(DISTINCT jr.user_id) FILTER (WHERE jr.status = 'pending') AS total_requests,
            ANY_VALUE(ch.auto_approve) as auto_approve,
            ANY_VALUE(ch.created_at) as created_at,
            ANY_VALUE(ch.updated_at) as updated_at
        FROM channels ch
        LEFT JOIN join_requests jr ON ch.channel_id = jr.channel_id
        WHERE ch.user_id = %s
        GROUP BY ch.channel_id
        ORDER BY ch.channel_id;
    """

    # Ma'lumotlarni olish
    result = execute_query(
        DSN,
        query,
        (user_id,),
        fetch="all"
    )

    if not result:
        return []

    data_list = []
    for row in result:
        channel_id = row[0]
        total_requests = row[1]

        try:
            chat = await bot.get_chat(int(channel_id))
            channel_name = chat.title
        except Exception as e:
            execute_query(
                DSN,
                "delete from channels where channel_id=%s",
                (channel_id,),
                fetch=None,
                commit=True
            )
            execute_query(
                DSN,
                "delete from join_requests where channel_id=%s",
                (channel_id,),
                fetch=None,
                commit=True
            )

        data_list.append({
            "channel_id": channel_id,
            "channel_name": channel_name,
            "total_requests": total_requests
        })

    return data_list

@app.post("/channel")
def create_channel_record(channel: CreateChannel):
    channel_exists = execute_query(DSN, "select * from channels where channel_id = %s", (channel.channel_id,),fetch="one")
    if channel_exists:
        return {"status": "OK","exsists": True}
    else:
        execute_query(
            DSN, 
            "insert into channels (channel_id,user_id,invite_link) values (%s,%s,%s)",
            (
                channel.channel_id,
                channel.user_id,
                channel.invite_link
            ),
            commit=True,
            fetch=None
        )
        return {"status": "channel created successfully"}
    
@app.get("/channel/{channel_id}")
def create_channel_record(channel_id):
    channel_exists = execute_query(DSN, "select * from channels where channel_id = %s", (channel_id,),fetch="one")
    if channel_exists:
        return {"exists": True,
            "data": {
                "channel_id": channel_exists[1],
                "admin_id": channel_exists[2],
                "auto_approve": channel_exists[3],
                "created_at": channel_exists[4],
                "updated_at": channel_exists[5],
                "invite_link": channel_exists[6]
            }
        }
    else:
        return {"exists": False}
    
@app.post("/channel")
def update_channel(channel_detail: ChannelUpdate):
    channel_id = channel_detail.channel_id
    auto_approve = channel_detail.auto_approve
    try:
        execute_query(DSN, "update channels set auto_approve=%s where channel_id=%s",(auto_approve,channel_id),commit=True,fetch=None)
        return {"status": "ok"}
    except Exception as e:
        return {"status": "failed", "error": e}
    
""" CHAT JOIN REQUESTS """
@app.get("/join_requests")
def join_requests():
    data = execute_query(
        DSN,
        "select * from join_requests",
        fetch="all" 
    )
    try:
        data_json = [
            {
                "id": dt[0],
                "channel_id": dt[1],
                "user_id": dt[2],
                "created_at": dt[3],
                "updated_at": dt[4],
                "status": dt[5]
            } for dt in data
        ]
        return {"status": "ok","total_requests": len(data),"data": data_json}
    except Exception as e:
        return {"status": "failed","error": e}

@app.get("/join_request/{channel_id}")
def channel_join_requests(channel_id):
    data = execute_query(
        DSN,
        "select * from join_requests where channel_id=%s and status='pending'",
        (channel_id,),
        fetch="all" 
    )
    try:
        data_json = [
            {
                "id": dt[0],
                "channel_id": dt[1],
                "user_id": dt[2],
                "created_at": dt[3],
                "updated_at": dt[4]
            } for dt in data
        ]
        return {"status": "ok","total_requests": len(data),"data": data_json}
    except Exception as e:
        return {"status": "failed","error": e}
    
@app.post("/join_request")
def create_join_request(data: JoinRequest):
    try:
        # Prepare bulk records
        records = [(data.channel_id, user_id) for user_id in data.user_ids]

        # Efficient SQL insert (ignores duplicates if constraint exists)
        query = """
            INSERT INTO join_requests (channel_id, user_id)
            VALUES (%s, %s)
            ON CONFLICT DO NOTHING;
        """

        # Use your existing execute_query function
        for record in records:
            execute_query(
                DSN,
                query,
                record,
                fetch=None,
                commit=True
            )

        print(f"✅ {len(records)} join requests added for channel {data.channel_id}")
        return {"status": "ok", "inserted": len(records)}

    except Exception as e:
        print("❌ Join request not added:", e)
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

SET_PER_AMOUNT = 0.1

import time

async def handle_join_requests(
    action: str,
    send_user_id: int,
    channel_id: int,
    approve_type: str,
    amount: int = 0,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
):
    """
    Handles join requests: approve, ban, or decline.
    """

    app_cnt = 0
    can_cnt = 0

    await bot.send_message(chat_id=send_user_id, text=f"🔄 {action.capitalize()} jarayoni boshlandi ...")

    timer_start = time.time()

    # 1️⃣ Foydalanuvchi balansini olish
    balance_row = execute_query(DSN, "SELECT amount FROM users WHERE user_id=%s", (send_user_id,), fetch="one")
    user_balance = balance_row[0] if balance_row else 0

    # 2️⃣ Qaysi foydalanuvchilarni olish
    if approve_type == "all":
        query = "SELECT user_id FROM join_requests WHERE channel_id=%s AND status=%s"
        params = (channel_id, "pending")
    elif approve_type == "amount":
        query = "SELECT user_id FROM join_requests WHERE channel_id=%s AND status=%s LIMIT %s"
        params = (channel_id, "pending", amount)
    elif approve_type == "range" and start_time and end_time:
        query = """SELECT user_id FROM join_requests 
                   WHERE channel_id=%s AND status=%s AND created_at BETWEEN %s AND %s"""
        params = (channel_id, "pending", start_time, end_time)
    else:
        await bot.send_message(chat_id=send_user_id, text="❌ approve_type noto‘g‘ri.")
        return

    users_to_process = [x[0] for x in execute_query(DSN, query, params, fetch="all")]

    if not users_to_process:
        await bot.send_message(chat_id=send_user_id, text="ℹ️ Tasdiqlash uchun so‘rovlar yo‘q.")
        return

    # 3️⃣ Xarajatlarni tekshirish
    total_cost = len(users_to_process) * SET_PER_AMOUNT
    if total_cost > user_balance:
        await bot.send_message(chat_id=send_user_id, text="❌ Hisobingizda mablag‘ yetarli emas.")
        return

    # 4️⃣ Har bir foydalanuvchini qayta ishlash
    for user_id in users_to_process:
        try:
            if action == "approve":
                await bot.approve_chat_join_request(chat_id=channel_id, user_id=user_id)
            elif action == "ban":
                await bot.ban_chat_member(chat_id=channel_id, user_id=user_id)
            elif action == "decline":
                await bot.decline_chat_join_request(chat_id=channel_id, user_id=user_id)
            app_cnt += 1
        except Exception as e:
            can_cnt += 1
            print(f"❌ Error with user {user_id}: {e}")

    # 5️⃣ Statistikani hisoblash
    elapsed = int(time.time() - timer_start)
    h, rem = divmod(elapsed, 3600)
    m, s = divmod(rem, 60)
    formatted_time = f"{h:02}:{m:02}:{s:02}"

    # 6️⃣ Ma’lumotlar bazasini yangilash
    status_map = {"approve": "approved", "ban": "banned", "decline": "declined"}
    update_status = status_map.get(action, "processed")

    # IN so‘rovini xavfsiz qilish uchun dynamic format
    in_clause = ",".join(["%s"] * len(users_to_process))
    update_query = f"UPDATE join_requests SET status=%s WHERE channel_id=%s AND user_id IN ({in_clause})"
    execute_query(DSN, update_query, (update_status, channel_id, *users_to_process), fetch=None, commit=True)

    # Foydalanuvchi balansini yangilash
    execute_query(
        DSN,
        "UPDATE users SET amount = amount - %s WHERE user_id=%s",
        (total_cost, send_user_id),
        fetch=None,
        commit=True
    )

    # 7️⃣ Natijani yuborish
    await bot.send_message(
        chat_id=send_user_id,
        text=(
            f"✅ {action.capitalize()} yakunlandi\n\n"
            f"👥 Jami so‘rovlar: {app_cnt + can_cnt}\n"
            f"✅ Amalga oshdi: {app_cnt}\n"
            f"⚠️ Amalga oshmadi: {can_cnt}\n"
            f"🕒 Vaqt: {formatted_time}\n"
            f"💰 Sarflandi: {total_cost}"
        )
    )


# 8️⃣ FastAPI endpoint
@app.post("/approve-all")
async def approve_all(req: Request):
    """
    Example:
    {'channel_id': -1003200404104, 'user_id': 5320579070}
    """
    data = await req.json()
    await handle_join_requests(
        action="approve",
        send_user_id=int(data["user_id"]),
        channel_id=int(data["channel_id"]),
        approve_type="all"
    )

@app.post("/cancel-all")
async def cancel_all(req: Request):
    """
    {'channel_id': -1003200404104, 'user_id': 5320579070}
    """
    data = await req.json()   # parse JSON body
    await handle_join_requests(
        "ban",
        data['user_id'],
        data['channel_id'],
        "all"
    )

@app.post("/custom-approve")
async def custom_approve(req: Request):
    """
    {'channel_id': -1003200404104, 'user_id': 5320579070, 'start_time': '2025-10-30T23:09', 'end_time': '2025-10-30T23:09'}
    {'channel_id': -1003200404104, 'user_id': 5320579070, 'count': 25}
    """
    data = await req.json()   # parse JSON body
    if data.get("count",""):
        await handle_join_requests(
            "approve",
            data['user_id'],
            data['channel_id'],
            "amount",
            amount = data.get("count")
        )
    else:
        await handle_join_requests(
            "approve",
            data['user_id'],
            data['channel_id'],
            "range",
            start_time=data['start_time'],
            end_time=data['end_time']
        )


@app.post("/custom-cancel")
async def custom_cancel(req: Request):
    """
    {'channel_id': -1003200404104, 'user_id': 5320579070, 'start_time': '2025-10-30T23:09', 'end_time': '2025-10-30T23:09'}
    {'channel_id': -1003200404104, 'user_id': 5320579070, 'count': 25}
    """
    data = await req.json()   # parse JSON body
    if data.get("count",""):
        await handle_join_requests(
            "ban",
            data['user_id'],
            data['channel_id'],
            "amount",
            amount = data.get("count")
        )
    else:
        await handle_join_requests(
            "ban",
            data['user_id'],
            data['channel_id'],
            "range",
            start_time=data['start_time'],
            end_time=data['end_time']
        )

@app.post("/update_message")
async def custom_cancel(req: Request):
    """
    {'channel_id': -1003200404104, 'user_id': 5320579070, 'auto_approve': True, 'message': 'salom'}
    """
    data = await req.json()   # parse JSON body
    msg_ex = execute_query(
        DSN,
        "select * from messages where channel_id=%s",
        (int(data['channel_id']),),
        fetch="one"
    )
    if msg_ex:
        execute_query(
            DSN,
            "update messages set message_text = %s, sending_action=%s where channel_id=%s",
            (data['message'],data['auto_approve'], int(data['channel_id'])),
            fetch=None,
            commit=True
        )
    else:
        execute_query(
            DSN,
            "insert into messages (user_id,channel_id,sending_action,message_text) values (%s,%s,%s,%s)",
            (data['user_id'],int(data['channel_id']),data['auto_approve'],data['message']),
            fetch=None,
            commit=True
        )

@app.get("/message/{channel_id}")
def get_message(channel_id):
    msg = execute_query(
        DSN,
        "select message_text from messages where channel_id = %s",
        (channel_id,),
        fetch="one"
    )
    return {"message": msg}


@app.post("/payment/new")
async def create_new_payment(req: Request):
    data = await req.json()
    user_id = int(data['user_id'])
    amount = int(data['amount'])

    # Ensure payments table exists
    execute_query(
        DSN,
        """
        CREATE TABLE IF NOT EXISTS payments (
            user_id BIGINT,
            amount INT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT NOW()
        )
        """,
        fetch=None,
        commit=True
    )

    # Insert new payment
    execute_query(
        DSN,
        "INSERT INTO payments (user_id, amount, status) VALUES (%s, %s, 'pending')",
        (user_id, amount),
        fetch=None,
        commit=True
    )
    import asyncio

    # Start background task to cancel if pending after 1 minute
    asyncio.create_task(cancel_if_pending(user_id, amount))

    return {"status": "pending", "user_id": user_id, "amount": amount}

# ----------------------------
# Background task
# ----------------------------
async def cancel_if_pending(user_id: int, amount: int):
    import asyncio
    await asyncio.sleep(60)  # wait 1 minute
    # Check if still pending
    pending = execute_query(
        DSN,
        "SELECT * FROM payments WHERE user_id=%s AND amount=%s AND status='pending'",
        (user_id, amount),
        fetch=True
    )
    if pending:
        execute_query(
            DSN,
            "UPDATE payments SET status='canceled' WHERE user_id=%s AND amount=%s AND status='pending'",
            (user_id, amount),
            fetch=None,
            commit=True
        )

# ----------------------------
# Confirm payment endpoint
# ----------------------------
@app.post("/confirm_payment")
async def confirm_payment(req: Request):
    data = await req.json()
    amount = int(data['amount'])
    tm = datetime.datetime.strptime(data['time']," %H:%M %d.%m.%Y")
    print(tm)

    # Check if payment is pending
    payment = execute_query(
        DSN,
        "SELECT * FROM payments WHERE amount=%s and created_at>%s - INTERVAL '2 minute' and created_at<%s + INTERVAL '1 minute'",
        (amount,tm,tm),
        fetch="all"
    )

    if not payment:
        return {"status": "error", "message": "No pending payment found"}

    # Update payment status to confirmed
    execute_query(
        DSN,
        "UPDATE payments SET status='confirmed' WHERE amount=%s AND created_at>%s - INTERVAL '2 minute' and created_at<%s + INTERVAL '1 minute'",
        (amount,tm,tm),
        fetch=None,
        commit=True
    )

    for user in [payment[0]]:
        execute_query(
            DSN,
            "UPDATE users SET amount = amount + %s WHERE user_id=%s",
            (amount, int(user[0])),
            fetch=None,
            commit=True
        )
        await bot.send_message(
            user[0],
            f"🎉💰 **Tabriklaymiz!**\n\n"
            f"✅ To‘lovingiz muvaffaqiyatli amalga oshdi!\n\n"
            f"💵 **To‘lov Summasi:** {amount}₸\n"
            f"💳 **To‘lov Turi:** Krata orqali\n\n"
            f"🔔 O‘tkazilgan summa sizning web app akkauntingizda ko‘rinadi.",
            parse_mode="Markdown"
        )

    return {"status": "confirmed", "user_id": user_id, "amount": amount}

from fastapi import Path

@app.post("/user/{user_id}/{amount}")
def update_user_balance(
    user_id: int = Path(..., description="User ID"),
    amount: float = Path(..., gt=0, description="Amount to add")
):
    try:
        # Make sure amount is numeric
        execute_query(
            DSN,
            "UPDATE users SET amount = amount + %s WHERE user_id = %s",
            (amount, user_id),
            fetch=None,
            commit=True
        )
        # Send Telegram message
        bot.send_message(
            user_id,
            f"Tabriklaymiz! To'lovingiz muvaffaqiyatli amalga oshirildi. "
            "Endi botdan to'liqroq foydalanishingiz mumkin."
        )
        return {"status": "ok", "message": f"{amount} so'm muvaffaqiyatli qo'shildi"}
    except Exception as e:
        return {"status": "error", "error": str(e)}
    

@app.get("/analytics")
def get_analytics():
    totalUsers = execute_query(
        DSN,
        "select * from TotalUsers",
        fetch="all"
    )
    totalChannels = execute_query(
        DSN,
        "select * from TotalChannels",
        fetch="all"
    )
    approvedRequests = execute_query(
        DSN,
        "select * from approvedRequests",
        fetch="all"
    )
    revenue = execute_query(
        DSN,
        "select * from revenue",
        fetch="all"
    )
    channel_rankings = execute_query(
        DSN,
        "select * from channel_rankings",
        fetch="all"
    )
    data = {
        "analytics": {
            "totalUsers": totalUsers,
            "totalChannels": totalChannels,
            "approvedRequests": approvedRequests,
            "revenue": revenue,
            "userGrowth": 12.5,
            "channelGrowth": 8.3,
            "requestGrowth": 25.7,
            "revenueGrowth": 18.2
        },
        "topChannels": [
            {
                "rank": data[0],
                "channel_id": data[1],
                "channel_name": "Not Defined",
                "total_requests": data[3],
                "approval_rate": data[4],
                "score": data[5]
            } for data in channel_rankings
        ]
    }
    return data

""" MAJBURIY OBUNA KANALLAR """

@app.get("/channelsToJoin")
def channel_join():
    def get_channels_list():
        return execute_query(   # ✅ return qo‘shildi
            DSN,
            "select * from channelsToJoin",
            params=None,
            fetch="all"
        )

    try:
        channels_list = get_channels_list()
    except:
        execute_query(
            DSN,
            """
            create table channelsToJoin 
            (
                chat_id BIGINT primary key,
                chat_type text
            )
            """,
            fetch=None,
            commit=True
        )
        channels_list = get_channels_list()
    data = []
    if channels_list:
        data = [
            {
                "chat_id": row[0],
                "chat_type": row[1]
            } for row in channels_list
        ]

    return {"status": "ok", "data": data}


@app.post("/channelToJoin")
def channel_to_join_new_record(channel_dt: ChannelToJoin):
    """create new record"""
    chat_id = channel_dt.chat_id
    chat_type = channel_dt.chat_type
    execute_query(
        DSN,
        "insert into channelsToJoin (chat_id, chat_type) values (%s,%s)",
        (chat_id,chat_type),
        fetch=None,
        commit=True
    )
    return {"status": "ok"}

@app.delete("/channelToJoin")
def channel_to_join_new_record(channel_dt: ChannelToJoin):
    """delete record"""
    chat_id = channel_dt.chat_id
    execute_query(
        DSN,
        "delete from channelsToJoin where chat_id = %s",
        (chat_id,),
        fetch=None,
        commit=True
    )
    return {"status": "ok"}

""" CHECK MEMBERSHIP """

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

@app.post("/check_member")
async def check_membership(req: Request):
    user = await req.json()
    user_id = user["user_id"]

    # Fetch channels from DB
    channels_list = execute_query(
        DSN,
        "SELECT * FROM channelsToJoin",
        fetch="all"
    )

    results = []

    for row in channels_list:
        channel_id, chat_type = row

        # Determine if user is member
        if chat_type == "channel":
            try:
                member = await bot.get_chat_member(chat_id=channel_id, user_id=user_id)
                print(member.status)
                is_joined = member.status in ["member", "administrator", "creator"]
            except:
                is_joined = False
        elif chat_type == "zayafka":
            # Check join request in DB
            join_req = execute_query(
                DSN,
                "SELECT channel_id FROM join_requests WHERE channel_id=%s AND user_id=%s",
                (channel_id, user_id),
                fetch="one"
            )
            is_joined = bool(join_req)
        else:
            is_joined = False

        # Get or create invite link
        if chat_type == "channel":
            link_row = execute_query(
                DSN,
                "SELECT invite_link FROM channels WHERE channel_id=%s",
                (channel_id,),
                fetch="one"
            )
        if chat_type == "zayafka":
            invite_obj = await bot.create_chat_invite_link(chat_id=channel_id,creates_join_request=True)
            link_row = [invite_obj.invite_link]
        if link_row:
            invite_link = link_row[0]
        else:
            invite_obj = await bot.create_chat_invite_link(chat_id=channel_id)
            invite_link = invite_obj.invite_link
            # Save in DB for future use
            execute_query(
                DSN,
                "INSERT INTO channels (channel_id, invite_link) VALUES (%s,%s) ON CONFLICT (channel_id) DO UPDATE SET invite_link=EXCLUDED.invite_link",
                (channel_id, invite_link),
                fetch=None,
                commit=True
            )

        # Get channel title
        chat = await bot.get_chat(chat_id=channel_id)
        chat_name = chat.title

        # Append to results
        results.append({
            "chat_name": chat_name,
            "chat_type": chat_type,
            "chat_invite_link": invite_link,
            "is_joined": is_joined
        })

    return {"status": "ok", "channels": results}
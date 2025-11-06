import asyncio
from shlex import join
from pyrogram import Client
from aiogram import Bot
from config import API_ID, API_HASH, USER_SESSION_STRING, ADMIN_ID, API_URL
import requests


def post_request(url, params):
    """ Send a POST request with JSON body. """
    try:
        response = requests.post(url, json=params)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return {"error": str(e)}


async def join_channel(invite_link: str, bot: Bot, admin_id, max_retries: int = 3):
    """ Join a Telegram channel using an invite link with retry logic.
        Then promote the bot admin and check pending join requests.
    """
    for attempt in range(1, max_retries + 1):
        app = Client(
            "user_client",
            session_string=USER_SESSION_STRING,
            api_id=API_ID,
            api_hash=API_HASH
        )

        try:
            await app.start()

            # --- Try to join the chat ---
            try:
                chat = await app.join_chat(invite_link)
                status_msg = f"✅ Successfully joined: {chat.title}"
            except Exception as join_err:
                if "USER_ALREADY_PARTICIPANT" in str(join_err):
                    chat = await app.get_chat(invite_link)
                    status_msg = f"ℹ️ Already a member of: {chat.title}"
                else:
                    raise join_err

            # --- Promote admin ---
            await promote_admin(bot, chat.id, ADMIN_ID)

            # --- Try fetching join requests ---
            join_requests = []
            try:
                async for req in app.get_chat_join_requests(chat.id):
                    # Safely handle both possible object structures
                    if hasattr(req, "from_user"):
                        join_requests.append(req.from_user.id)
                    elif hasattr(req, "user"):
                        join_requests.append(req.user.id)
                    else:
                        join_requests.append("UnknownUser")

                if join_requests:
                    total_reqs = len(join_requests)
                    await bot.send_message(
                        admin_id,
                        f"Kanalga Jo'natilgan jami So'ro'vlar soni {str(total_reqs)}"
                    )
                else:
                    await bot.send_message(
                        admin_id,
                        f"ℹ️ Hozr cha chatda hech qanday qo'shilish so'ro'vi yo'q {chat.title}."
                    )
            except Exception as e:
                await bot.send_message(
                    ADMIN_ID,
                    f"⚠️ Cannot get join requests for {chat.title}: {e}"
                )

            # --- Optional: leave after operation ---
            await app.leave_chat(chat.id)
            await bot.send_message(ADMIN_ID, f"{status_msg} (ID: {chat.id})")
            await app.stop()
            return join_requests

        except Exception as e:
            await app.stop()
            err_text = str(e)

            if "kicked" in err_text.lower() or "forbidden" in err_text.lower():
                await bot.send_message(ADMIN_ID, f"🚫 Cannot join: {err_text}")
                return None

            if attempt < max_retries:
                print(f"⚠️ Attempt {attempt} failed: {e}. Retrying in 5s...")
                await asyncio.sleep(5)
            else:
                await bot.send_message(
                    ADMIN_ID,
                    f"❌ Failed after {max_retries} attempts: {e}"
                )
                return None


async def promote_admin(bot: Bot, channel_id: int, user_id: int):
    """ Promote a user (the admin) to full permissions in a channel. """
    try:
        await bot.promote_chat_member(
            chat_id=channel_id,
            user_id=user_id,
            can_change_info=True,
            can_post_messages=True,
            can_edit_messages=True,
            can_delete_messages=True,
            can_invite_users=True,
            can_manage_video_chats=True,
            can_restrict_members=True,
            can_pin_messages=True,
            can_promote_members=True
        )
        print(f"✅ User {user_id} promoted to admin in {channel_id}")
    except Exception as e:
        await bot.send_message(
            ADMIN_ID,
            f"⚠️ Failed to promote user {user_id} in {channel_id}: {e}"
        )

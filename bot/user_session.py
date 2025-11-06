from pyrogram import Client

API_ID = 123456     # your real API ID
API_HASH = "abcdef1234567890abcdef1234567890"

with Client("my_account", api_id=API_ID, api_hash=API_HASH) as app:
    print("✅ Your session string:")
    print(app.export_session_string())

from pyrogram import Client
from config import USER_SESSION_STRING,API_ID,API_HASH,API_URL
import requests

app = Client(
    "user_client_session",
    session_string=USER_SESSION_STRING,
    api_id=API_ID,
    api_hash=API_HASH
)

def get_amount(text):
    import re

    # 💰 belgisi bilan boshlanadigan qatorni topish
    match = re.search(r"➕\s([\d\.,]+)\sUZS", text)
    if match:
        amount_str = match.group(1)
        # Thousand separator va comma bilan float qilish
        amount = int(amount_str.replace(".", "").replace(",", ".").split(".")[0])
        return amount

@app.on_message()
async def handle_all_messages(client, message):
    if message.text:
        if "🎉 To'ldirish" in message.text:
            amount = get_amount(message.text)
            msg=message.text
            requests.post(API_URL+"/confirm_payment",json={"amount":amount,"time": msg.split("🕓")[1].split("\n💰")[0]})

if __name__ == "__main__":
    print("🤖 Pyrogram client ishga tushdi...")
    app.run()
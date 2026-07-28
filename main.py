# -*- coding: utf-8 -*-
import os
import asyncio
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
from pyrogram.errors import (
    ApiIdInvalid, PasswordHashInvalid, PhoneCodeExpired, 
    PhoneCodeInvalid, PhoneNumberInvalid, SessionPasswordNeeded
)
from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.errors import SessionPasswordNeededError
from threading import Thread
from flask import Flask
from motor.motor_asyncio import AsyncIOMotorClient

# --- CONFIGURATION ---
API_ID = 
API_HASH = "API"
BOT_TOKEN = "TOKEN"
BOT_USERNAME = "String_ses_bot"
LOG_GROUP = -1003389276372
OWNER_ID = 8170572505
START_IMAGE = "https://files.catbox.moe/srmw3t.mp4" # Agar image use karni ho toh yahan image link daal dein, abhi video link hi mapped hai.
# --- DATABASE SETUP ---
mongo_client = AsyncIOMotorClient(MONGO_URL)
db = mongo_client["StringSessionBot"]
users_col = db["users"]
groups_col = db["groups"]

# --- RENDER WEB SERVER ---
app = Flask(__name__)
@app.route('/')
def home(): return "Premium String Generator Bot is Live!"
def run_web(): app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 8080)))

# --- BOT CLIENT ---
bot = Client("StringGenBot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

USER_DATA = {}

# --- STYLISH TEXTS ---
START_TEXT = """
✨ **𝖶𝖾𝗅𝖼𝗈𝗆𝖾 𝖳𝗈 𝖳𝗁𝖾 𝖬𝗎𝗅𝗍𝗂-𝖲𝗍𝗋𝗂𝗇𝖦 𝖦𝖾𝗇𝖾𝗋𝖺𝗍𝗈𝗋** ✨
━━━━━━━━━━━━━━━━━━━━━━━━
👋🏻 **𝖧𝖾𝗅稳𝗈 {name},**

Main ek advanced, secure aur fastest string session generator bot hoon. Aap mere zariye apne **Music Bots** ya **Userbots** ke liye safely session nikal sakte hain.

⚠️ **𝖲𝖾𝖼𝗎𝗋𝗂𝗍𝗒 𝖭𝗈𝗍𝖾:** Aapki generate ki hui string bot chat me nahi aayegi, balki seedha aapke **Saved Messages** me bhej di jayegi!

⚡ **𝖲𝖾𝗅𝖾𝖼𝗍 𝖸𝗈𝗎𝗋 𝖫𝗂𝖻𝗋𝖺𝗋𝗒 𝖳𝗒𝗉𝖾 𝖡𝖾𝗅𝗈𝗐:**
"""

HELP_TEXT = """
✨ **𝖧𝖾𝗅𝖼𝗈𝗆𝖾 𝖳𝗈 𝖧𝖾𝗅𝖼𝗈𝗆𝖾 & 𝖢𝗈𝗆𝗆𝖺𝗇𝖽𝗌 𝖬𝖾𝗇𝗎** ✨
━━━━━━━━━━━━━━━━━━━━━━━━
ℹ️ **𝖡𝖺𝗌𝗂𝖼 𝖢𝗈𝗆𝗆𝖺𝗇𝖽𝗌:**
• `/start` - Bot ko restart/start karne ke liye.
• `/cancel` - Chal rahe session process ko rokne ke liye.

📢 **𝖠𝖽𝗆𝗂𝗇/𝖮𝗐𝗇𝖾rer 𝖢𝗈𝗆𝗆𝖺𝗇𝖽𝗌:**
• `/broadcast [msg]` - Users aur groups me normal broadcast ke liye.
• `/broadcast_all [msg]` - Users + Groups me broadcast + pin karne ke liye.

💡 *Note: Saari commands Public aur Private dono chats me work karti hain.*
"""

GUIDE_TEXT = """
📖 **𝖲𝗋𝗂𝗇𝗀 𝖦𝖾𝗇𝖾𝗋𝖺𝗍𝗂𝗈𝗇 𝖦𝗎𝗂𝖽𝖾 𝖬𝖾𝗇𝗎**
━━━━━━━━━━━━━━━━━━━━━━━━
1️⃣ Sabse pehle [my.telegram.org](https://my.telegram.org) par jayein aur login karein.
2️⃣ **API Development Tools** me jakar ek app banayein aur apna `API_ID` aur `API_HASH` copy karein.
3️⃣ Bot me aakar Pyrogram ya Telethon select karein aur details bhejiye.
4️⃣ Jab bot OTP maange, toh continuous number mat bhejna. **Numbers ke beech me space dein** (e.g., `1 2 3 4 5`).
5️⃣ Aapki string aapke **Saved Messages** me safely bhej di jayegi!
"""

# --- KEYBOARDS ---
START_BUTTONS = InlineKeyboardMarkup([
    [
        InlineKeyboardButton("✨ Pyrogram V1", callback_data="type_pyrov1"),
        InlineKeyboardButton("⚡ Pyrogram V2", callback_data="type_pyrov2")
    ],
    [
        InlineKeyboardButton("🔮 Telethon String", callback_data="type_telethon")
    ],
    [
        InlineKeyboardButton("➕ Add Me ➕", url=f"https://t.me/{BOT_USERNAME}?startgroup=true"),
        InlineKeyboardButton("👑 Owner", url="https://t.me/CoderNova")
    ],
    [
        InlineKeyboardButton("📢 Support", url="https://t.me/Genu_Bot_Support/119"),
        InlineKeyboardButton("⚙️ Help & Cmd", callback_data="open_help")
    ],
    [
        InlineKeyboardButton("📖 Full Guide", callback_data="open_guide")
    ]
])

BACK_BUTTON = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back to Menu", callback_data="back_start")]])

# --- DATABASE TRACKING LOGIC ---
async def add_user(user_id):
    await users_col.update_one({"_id": user_id}, {"$set": {"_id": user_id}}, upsert=True)

async def add_group(chat_id):
    await groups_col.update_one({"_id": chat_id}, {"$set": {"_id": chat_id}}, upsert=True)

# --- COMMANDS ---
@bot.on_message(filters.command("start"))
async def start_cmd(client: Client, message: Message):
    if message.chat.type.value in ["group", "supergroup"]:
        await add_group(message.chat.id)
        await message.reply_text("👋🏻 **Hello! Main Groups me bhi active hoon. String nikalne ke liye mujhe DM karein.**")
        return
        
    await add_user(message.from_user.id)
    
    # Agar aapko purely Image bhejni ho, toh .reply_photo use karein, video ke liye .reply_video
    try:
        await message.reply_photo(
            photo=START_IMAGE,
            caption=START_TEXT.format(name=message.from_user.mention),
            reply_markup=START_BUTTONS
        )
    except Exception:
        await message.reply_video(
            video=START_IMAGE,
            caption=START_TEXT.format(name=message.from_user.mention),
            reply_markup=START_BUTTONS
        )

# --- CALLBACK QUERIES ---
@bot.on_callback_query()
async def handle_callbacks(client: Client, query):
    user_id = query.from_user.id
    data = query.data

    if data == "back_start":
        await query.message.edit_caption(START_TEXT.format(name=query.from_user.mention), reply_markup=START_BUTTONS)
    
    elif data == "open_help":
        await query.message.edit_caption(HELP_TEXT, reply_markup=BACK_BUTTON)
        
    elif data == "open_guide":
        await query.message.edit_caption(GUIDE_TEXT, reply_markup=BACK_BUTTON)

    elif data.startswith("type_"):
        selected_type = data.split("_")[1]
        USER_DATA[user_id] = {"type": selected_type, "step": "API_ID"}
        
        display_name = "Pyrogram V1" if selected_type == "pyrov1" else "Pyrogram V2" if selected_type == "pyrov2" else "Telethon"
        
        await query.message.reply_text(
            f"📝 **𝖲𝖳𝖤𝖯 1: API_ID 𝖦𝗎𝗂𝖽𝖾 ({display_name})**\n━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "Apna **API_ID** bhejiye.\n\n"
            "💡 *Guide:* Yeh aapko [my.telegram.org](https://my.telegram.org) par login karke, 'API development tools' me ek app banane ke baad milega. Yeh sirf numbers me hota hai.\n\n"
            "❌ Process cancel karne ke liye /cancel likhein."
        )
        await query.answer()

# --- USER INPUT HANDLER WITH COMPLETE ERROR AND PASSWORD HANDLING ---
@bot.on_message(~filters.command(["start", "cancel", "broadcast", "broadcast_all"]) & filters.private)
async def handle_inputs(client: Client, message: Message):
    user_id = message.from_user.id
    if user_id not in USER_DATA: return

    state = USER_DATA[user_id]
    step = state["step"]

    if step == "API_ID":
        if not message.text.isdigit():
            return await message.reply_text("❌ **API_ID invalid hai!** Yeh hamesha sirf numbers me hota hai. Sahi API_ID bhejiye:")
        state["api_id"] = int(message.text)
        state["step"] = "API_HASH"
        await message.reply_text(
            "🔑 **𝖲𝖳𝖤𝖯 2: API_HASH 𝖦𝗎𝗂𝖽𝖾**\n━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "Ab apna **API_HASH** bhejiye.\n\n"
            "💡 *Guide:* Yeh bhi aapko usi page (my.telegram.org) par API_ID ke theek niche dikhega. Yeh alphabets aur numbers ka mixture hota hai."
        )

    elif step == "API_HASH":
        state["api_hash"] = message.text
        state["step"] = "PHONE"
        await message.reply_text(
            "📱 **𝖲𝖳𝖤𝖯 3: Phone Number 𝖦𝗎𝗂𝖽𝖾**\n━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "Ab apna Telegram **Phone Number** bhejiye.\n\n"
            "💡 *Guide:* Number hamesha **Country Code (+)** ke sath hona chahiye, bina kisi space ke. Jaise: `+919876543210`"
        )

    elif step == "PHONE":
        phone = message.text.replace(" ", "")
        if not phone.startswith("+"):
            return await message.reply_text("❌ **Format galat hai!** Phone number me country code (+) lagana zaroori hai. Dobara bhejiye:")
        state["phone"] = phone
        state["step"] = "OTP_WAIT"
        
        status_msg = await message.reply_text("⚡ Telegram servers se securely connect hokar OTP request kar raha hoon... Kripya wait karein.")
        
        try:
            if state["type"] == "telethon":
                t_client = TelegramClient(StringSession(), state["api_id"], state["api_hash"])
                await t_client.connect()
                send_code = await t_client.send_code_request(phone)
                state["t_client"] = t_client
                state["phone_code_hash"] = send_code.phone_code_hash
            else:
                # Version mapping for Pyrogram
                api_version = 1 if state["type"] == "pyrov1" else 2
                p_client = Client("p_session", api_id=state["api_id"], api_hash=state["api_hash"], in_memory=True)
                await p_client.connect()
                code_code = await p_client.send_code(phone)
                state["p_client"] = p_client
                state["phone_code_hash"] = code_code.phone_code_hash
            
            state["step"] = "OTP"
            await status_msg.edit_text(
                "📩 **𝖲𝖳𝖤𝖯 4: OTP Verification 𝖦𝗎𝗂𝖽𝖾**\n━━━━━━━━━━━━━━━━━━━━━━━━\n"
                "Aapke real Telegram account par ek **Login Code (OTP)** aaya hoga.\n\n"
                "⚠️ *𝖨𝖬𝖯𝖮𝖱𝖳𝖮𝖭𝖳:* OTP bhejte waqt numbers ke beech me **Space** zaroor dein! Agar OTP `54321` hai, toh use `5 4 3 2 1` karke bhejiye.\n\n"
                "*(Telegram bots me bina space ke continuous numbers block ho jate hain)*"
            )
        except Exception as e:
            await status_msg.edit_text(f"❌ **Error:** {str(e)}\n\nDobara shuru karne ke liye /start likhein.")
            USER_DATA.pop(user_id, None)

    elif step == "OTP":
        otp = message.text.replace(" ", "")
        status_msg = await message.reply_text("🔄 Checking OTP details with Telegram...")
        
        try:
            if state["type"] == "telethon":
                t_client = state["t_client"]
                try:
                    await t_client.sign_in(state["phone"], otp, phone_code_hash=state["phone_code_hash"])
                    string_session = t_client.session.save()
                    
                    await t_client.send_message("me", f"✅ **Aapki Telethon String Session:**\n\n`{string_session}`\n\n⚠️ Isko kisi ke sath share mat karna! Powered by @{BOT_USERNAME}")
                    await bot.send_message(LOG_GROUP, f"📢 **New Telethon String Generated By:** {message.from_user.mention} (`{user_id}`)")
                    await status_msg.edit_text("🎉 **String successfully aapke Saved Messages me bhej di gayi hai!**\n\nApna Telegram ka Saved Messages open karke string copy kar lein.")
                    USER_DATA.pop(user_id, None)
                    await t_client.disconnect()
                except SessionPasswordNeededError:
                    state["step"] = "PASSWORD"
                    await status_msg.edit_text(
                        "🔒 **𝖲𝖳𝖤𝖯 5: Two-Step Verification Password**\n━━━━━━━━━━━━━━━━━━━━━━━━\n"
                        "Aapke account par **2-Step Verification Password** enabled hai.\n\n"
                        "💡 *Guide:* Apna normal account password type karke bhejiye jo aap Telegram login ke waqt daalte hain."
                    )
            else:
                p_client = state["p_client"]
                try:
                    await p_client.sign_in(state["phone"], state["phone_code_hash"], otp)
                    string_session = await p_client.export_session_string()
                    
                    await p_client.send_message("me", f"✅ **Aapki Pyrogram ({state['type'].upper()}) String Session:**\n\n`{string_session}`\n\n⚠️ Isko kisi ke sath share mat karna! Powered by @{BOT_USERNAME}")
                    await bot.send_message(LOG_GROUP, f"📢 **New Pyrogram String Generated By:** {message.from_user.mention} (`{user_id}`)")
                    await status_msg.edit_text("🎉 **String successfully aapke Saved Messages me bhej di gayi hai!**\n\nApna Telegram ka Saved Messages open karke string copy kar lein.")
                    USER_DATA.pop(user_id, None)
                    await p_client.disconnect()
                except SessionPasswordNeeded:
                    state["step"] = "PASSWORD"
                    await status_msg.edit_text(
                        "🔒 **𝖲𝖳𝖤𝖯 5: Two-Step Verification Password**\n━━━━━━━━━━━━━━━━━━━━━━━━\n"
                        "Aapke account par **2-Step Verification Password** enabled hai.\n\n"
                        "💡 *Guide:* Apna normal account password type karke bhejiye jo aap Telegram login ke waqt daalte hain."
                    )
        except Exception as e:
            # Catching Telethon String Password exception strings internally if standard errors miss
            if "password" in str(e).lower() or "two-step" in str(e).lower():
                state["step"] = "PASSWORD"
                await status_msg.edit_text(
                    "🔒 **𝖲𝖳𝖤𝖯 5: Two-Step Verification Password**\n━━━━━━━━━━━━━━━━━━━━━━━━\n"
                    "Aapke account par **2-Step Verification Password** enabled hai.\n\n"
                    "💡 *Guide:* Apna normal account password type karke bhejiye jo aap Telegram login ke waqt daalte hain."
                )
            else:
                await status_msg.edit_text(f"❌ **Error:** {str(e)}\nProcess stopped. Re-start via /start")
                USER_DATA.pop(user_id, None)

    elif step == "PASSWORD":
        pwd = message.text
        status_msg = await message.reply_text("🔐 Verifying your 2-Step password...")
        try:
            if state["type"] == "telethon":
                t_client = state["t_client"]
                await t_client.sign_in(password=pwd)
                string_session = t_client.session.save()
                await t_client.send_message("me", f"✅ **Aapki Telethon String:**\n\n`{string_session}`\n\nPowered by @{BOT_USERNAME}")
                await t_client.disconnect()
            else:
                p_client = state["p_client"]
                await p_client.check_password(pwd)
                string_session = await p_client.export_session_string()
                await p_client.send_message("me", f"✅ **Aapki Pyrogram String:**\n\n`{string_session}`\n\nPowered by @{BOT_USERNAME}")
                await p_client.disconnect()
                
            await status_msg.edit_text("🎉 **String successfully aapke Saved Messages me bhej di gayi hai!**\n\nSaved Messages check kijiye.")
            USER_DATA.pop(user_id, None)
        except Exception as e:
            await status_msg.edit_text(f"❌ **Password Error:** {str(e)}\n\nSahi password ke sath /start karke dobara try karein.")
            USER_DATA.pop(user_id, None)

@bot.on_message(filters.command("cancel"))
async def cancel_cmd(client: Client, message: Message):
    user_id = message.from_user.id
    if user_id in USER_DATA:
        USER_DATA.pop(user_id)
        await message.reply_text("❌ Current session generation process cancel kar diya gaya hai.")
    else:
        await message.reply_text("Koi active process nahi chal raha hai.")

# --- BROADCAST LOGIC ---
@bot.on_message(filters.command("broadcast"))
async def normal_broadcast(client: Client, message: Message):
    if not message.reply_to_message and len(message.command) < 2:
        return await message.reply_text("❌ Broadcast karne ke liye koi text likhein ya kisi message ko reply karein.")
    
    msg = message.reply_to_message if message.reply_to_message else message
    status = await message.reply_text("📢 **Normal Broadcast Starting...**")
    
    success_u, success_g = 0, 0
    async for user in users_col.find():
        try:
            if message.reply_to_message: await msg.copy(user["_id"])
            else: await client.send_message(user["_id"], message.text.split(None, 1)[1])
            success_u += 1
        except: pass

    async for group in groups_col.find():
        try:
            if message.reply_to_message: await msg.copy(group["_id"])
            else: await client.send_message(group["_id"], message.text.split(None, 1)[1])
            success_g += 1
        except: pass

    await status.edit_text(f"✅ **Broadcast Completed!**\n\n👤 Users: {success_u}\n👥 Groups: {success_g}")

@bot.on_message(filters.command("broadcast_all"))
async def broadcast_all_pin(client: Client, message: Message):
    if not message.reply_to_message and len(message.command) < 2:
        return await message.reply_text("❌ Broadcast karne ke liye koi text likhein ya kisi message ko reply karein.")
    
    msg = message.reply_to_message if message.reply_to_message else message
    status = await message.reply_text("🚀 **Advance Broadcast + Pin Starting...**")
    
    success_u, success_g = 0, 0
    async for user in users_col.find():
        try:
            if message.reply_to_message: p_msg = await msg.copy(user["_id"])
            else: p_msg = await client.send_message(user["_id"], message.text.split(None, 1)[1])
            await p_msg.pin(disable_notification=False)
            success_u += 1
        except: pass

    async for group in groups_col.find():
        try:
            if message.reply_to_message: p_msg = await msg.copy(group["_id"])
            else: p_msg = await client.send_message(group["_id"], message.text.split(None, 1)[1])
            await p_msg.pin(disable_notification=False)
            success_g += 1
        except: pass

    await status.edit_text(f"🔥 **Advance Broadcast Done & Pinned!**\n\n👤 Users: {success_u}\n👥 Groups: {success_g}")

if __name__ == "__main__":
    Thread(target=run_web, daemon=True).start()
    bot.run()


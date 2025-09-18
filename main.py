
import asyncio
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from pytgcalls import PyTgCalls, idle
from pytgcalls.types import AudioPiped
import yt_dlp

# =========================
API_ID = 21403039
API_HASH = "a32a74111275339f21ba7499acafd12f"
SESSION_STRING = "BQFGlZ8AFrsF5U0Xj70OLgZdF5sUL_nZEkFdThR6v0zmPeXAtXM-NXp4WjY9WG6wfFFvFD9ugXCYJEyvA_QSiM05mMOpxjfL6h5ADiZq_k1b8IefURMNjMmxDLzIWictU8tZ6nXJDXCsX9JIHWNpSyg3QSlgL4Z3SbOkl9UnG3VYPDQi8vxrCnIQm1IbdzN1AzwsJrF8S9cQEN90KwQhspcTM11UWb1UmVMSYkdy7nKjxSeJLRZGcECoTzVvIq2WNTplFKhl5GVg298v32wi28n8d8irsqrbWnf-cB9Z5dyhw3NS5z1Wz-99heagvNr0Z3rQtoP-RLI6ZwR8pa0tvk-4_D5LXwAAAAHtO9y1AA"

OWNER_ID = 6972508083
LOGGER_ID = -1001511253627
# =========================

app = Client("MusicUserBot", api_id=API_ID, api_hash=API_HASH, session_string=SESSION_STRING)
pytgcalls = PyTgCalls(app)

# yt-dlp function to get audio url
def get_audio_url(query: str):
    ydl_opts = {"format": "bestaudio/best"}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(query, download=False)
        return info["url"]

# Start Command
@app.on_message(filters.command("start"))
async def start(_, message):
    text = (
        "👋 **Welcome to Music Bot!**\n\n"
        "🎶 Use `/play song_name_or_url` to play music in VC.\n"
        "⏹ Use `/stop` to stop playback.\n\n"
        f"👑 Owner: [{OWNER_ID}](tg://user?id={OWNER_ID})"
    )

    # Inline buttons
    buttons = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("➕ Add Me", url="https://t.me/NEO_MUSIC_ROBOT")],
            [InlineKeyboardButton("📢 Updates", url="https://t.me/heroku_culb")]
        ]
    )

    await message.reply(text, reply_markup=buttons)

    # Logger log
    try:
        await app.send_message(
            LOGGER_ID,
            f"✅ User [{message.from_user.id}](tg://user?id={message.from_user.id}) ने /start किया।"
        )
    except:
        pass

# Play Command
@app.on_message(filters.command("play") & filters.group)
async def play(_, message):
    if len(message.command) < 2:
        return await message.reply("❌ Usage: /play song_name_or_url")
    
    query = " ".join(message.command[1:])
    await message.reply(f"🔍 Searching: {query} ...")

    try:
        url = get_audio_url(query)
        chat_id = message.chat.id

        await pytgcalls.join_group_call(
            chat_id,
            AudioPiped(url),
            stream_type="local_stream"
        )

        await message.reply(f"▶️ Playing: **{query}**")
        await app.send_message(LOGGER_ID, f"🎵 VC Play Started in {chat_id}\nQuery: {query}")
    except Exception as e:
        await message.reply(f"❌ Error: {e}")
        await app.send_message(LOGGER_ID, f"⚠️ Error in /play:\n`{e}`")

# Stop Command
@app.on_message(filters.command("stop") & filters.group)
async def stop(_, message):
    chat_id = message.chat.id
    try:
        await pytgcalls.leave_group_call(chat_id)
        await message.reply("⏹ Stopped playback.")
        await app.send_message(LOGGER_ID, f"⏹ VC stopped in {chat_id}")
    except:
        await message.reply("⚠️ Nothing is playing.")

# Broadcast Command (Only Owner)
@app.on_message(filters.command("broadcast") & filters.user(OWNER_ID))
async def broadcast(_, message):
    if len(message.command) < 2:
        return await message.reply("❌ Usage: /broadcast your_message")
    text = " ".join(message.command[1:])
    count = 0
    async for dialog in app.get_dialogs():
        try:
            await app.send_message(dialog.chat.id, f"📢 Broadcast:\n\n{text}")
            count += 1
        except:
            continue
    await message.reply(f"✅ Broadcast sent to {count} chats.")
    await app.send_message(LOGGER_ID, f"📢 Owner ने Broadcast किया:\n{text}")

async def main():
    await app.start()
    await pytgcalls.start()
    print("🎵 Music Bot Started (User Session)")
    await app.send_message(LOGGER_ID, "🚀 Bot Started Successfully!")
    await idle()
    await app.stop()

if __name__ == "__main__":
    asyncio.run(main())

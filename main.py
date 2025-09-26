import logging
import re
import requests
from html import escape
from io import BytesIO
from telegram import Update, InputFile, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

# ---- BOT TOKEN ----
BOT_TOKEN = "8331828004:AAFYNopAxkH0EbHdvNA8-C7DsysLK2DZyyA"  # senin token

# ---- LOGGING ----
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---- YouTube Handler ----
async def handle_youtube(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if "youtube.com" not in text and "youtu.be" not in text:
        return

    try:
        # Başlık çek (oEmbed API)
        oembed_url = f"https://www.youtube.com/oembed?url={text}&format=json"
        resp = requests.get(oembed_url, timeout=10)
        data = resp.json()
        title = data.get("title", "Başlık bulunamadı")

        # Video ID çıkar
        m = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11})", text)
        if not m:
            await update.message.reply_text("❌ Video ID bulunamadı.")
            return
        video_id = m.group(1)

        # Thumbnail URL
        thumb_url = f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"

        # Thumbnail indir
        r = requests.get(thumb_url, timeout=10)
        img = BytesIO(r.content)
        img.name = "thumbnail.jpg"

        # Buton oluştur
        button = InlineKeyboardButton("▶️ Videoyu Aç", url=text)
        keyboard = InlineKeyboardMarkup([[button]])

        # Fotoğrafı gönder, altına başlık ve buton ekle
        await update.message.reply_photo(
            InputFile(img),
            caption=f"<b>{escape(title)}</b>",
            parse_mode="HTML",
            reply_markup=keyboard
        )

    except Exception as e:
        logger.exception("Hata: %s", e)
        await update.message.reply_text(f"❌ Hata: {e}")

# ---- MAIN ----
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_youtube))

    print("✅ Bot çalışıyor...")
    app.run_polling()

if __name__ == "__main__":
    main()
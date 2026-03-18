import telebot
from telebot import types
import datetime
import yt_dlp
import os

# --- جلب البيانات من إعدادات ريلاوي (Variables) ---
# بدلاً من وضع الأرقام هنا، الكود سيقرأها من المنصة مباشرة
API_TOKEN = os.getenv('BOT_TOKEN')
SERVICES_API_KEY = os.getenv('SERVICES_API_KEY')
ADMIN_ID = int(os.getenv('ADMIN_ID', '0')) 

bot = telebot.TeleBot(API_TOKEN)

# تخزين الخدمات برمجياً
services = {} 

def get_info(message):
    name = message.from_user.first_name
    time_now = datetime.datetime.now().strftime("%I:%M %p")
    return f"👤 {name} | ⏰ {time_now}"

# --- 1. نظام الخدمات المصغرة ---
@bot.message_handler(commands=['add_service'])
def add_service(message):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "⚠️ مخصص للمطور فقط.")
        return
    try:
        parts = message.text.split(' ', 2)
        s_name, s_price = parts[1], int(parts[2])
        services[s_name] = {"price": s_price, "key": SERVICES_API_KEY}
        bot.reply_to(message, f"✅ تم إضافة خدمة: {s_name}\n💰 السعر: {s_price} نجمة")
    except:
        bot.reply_to(message, "⚠️ استخدم: `/add_service الاسم السعر`")

# --- 2. ميزة تحميل الفيديوهات ---
@bot.message_handler(func=lambda m: "http" in m.text and not m.text.startswith('/'))
def download_media(message):
    info = get_info(message)
    status = bot.reply_to(message, "⏳ جاري التحميل... يرجى الانتظار.")
    ydl_opts = {'format': 'best', 'quiet': True, 'outtmpl': 'video_%(id)s.%(ext)s'}
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            res = ydl.extract_info(message.text, download=True)
            file_path = ydl.prepare_filename(res)
        with open(file_path, 'rb') as video:
            bot.send_video(message.chat.id, video, caption=f"✅ تم التحميل بنجاح!\n\n{info}")
        os.remove(file_path)
        bot.delete_message(message.chat.id, status.message_id)
    except Exception:
        bot.edit_message_text(f"❌ خطأ في التحميل. تأكد من الرابط.\n\n{info}", message.chat.id, status.message_id)

# --- 3. أمر البداية ---
@bot.message_handler(commands=['start'])
def start(message):
    welcome = (
        f"🚀 **أهلاً بك في البوت المتكامل**\n\n"
        f"{get_info(message)}\n"
        "--------------------------\n"
        "📥 **التحميل:** أرسل رابط فيديو للتحميل فوراً.\n"
        "💼 /services : تصفح الخدمات المصغرة.\n"
        "--------------------------"
    )
    bot.reply_to(message, welcome, parse_mode='Markdown')

bot.infinity_polling()
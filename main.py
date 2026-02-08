import telebot
import requests
import time
import threading
from telebot import types

# --- আপনার তথ্যগুলো এখানে সেট করা হয়েছে ---
API_TOKEN = '8350921259:AAEua2lUTPFEk6b3OxIaLnkh9mb2w8YjEFw'
REFER_LINK = "Https://amarclub.top/#/register?invitationCode=443241142923"
SUPPORT_USER = "TEAM_AV_OWNER_AYMAN_VAi"
CHANNEL_LINK = "https://t.me/TEAM_AV_OFFICIAL_GROUP"

bot = telebot.TeleBot(API_TOKEN)
user_list = set() 
last_period = ""

# সিগনাল ক্যালকুলেশন লজিক (আপনার দেওয়া Logic অনুযায়ী)
def get_prediction(issue_number):
    digits_sum = sum(int(digit) for digit in issue_number if digit.isdigit())
    return "🔴 BIG" if digits_sum % 2 == 0 else "🟢 SMALL"

# অটো সিগনাল চেক ফাংশন
def auto_signal_checker():
    global last_period
    api_url = 'https://api.bdg88zf.com/api/webapi/GetGameIssue'
    payload = {
        "typeId": 1, "language": 0,
        "random": "e7fe6c090da2495ab8290dac551ef1ed",
        "signature": "1F390E2B2D8A55D693E57FD905AE73A7",
        "timestamp": int(time.time())
    }

    while True:
        try:
            response = requests.post(api_url, json=payload, timeout=10)
            data = response.json()
            if data and 'data' in data:
                current_issue = data['data']['issueNumber']
                if current_issue != last_period:
                    last_period = current_issue
                    prediction = get_prediction(current_issue)
                    
                    msg = (f"🔔 **TEAM AV OFFICIAL SIGNAL** 🔔\n\n"
                           f"🎮 Game: Win Go 1M\n"
                           f"📅 Period: `{current_issue[-5:]}`\n"
                           f"🎯 Prediction: **{prediction}**\n"
                           f"✅ Status: Waiting for result...")
                    
                    for user in list(user_list):
                        try: bot.send_message(user, msg, parse_mode="Markdown")
                        except: pass
        except: pass
        time.sleep(5)

# স্টার্ট মেনু
@bot.message_handler(commands=['start'])
def welcome(message):
    user_list.add(message.chat.id)
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    btn1 = types.InlineKeyboardButton("🚀 Register Now", url=REFER_LINK)
    btn2 = types.InlineKeyboardButton("📢 Official Channel", url=CHANNEL_LINK)
    btn3 = types.InlineKeyboardButton("📊 Live Signal", callback_data="manual_signal")
    btn4 = types.InlineKeyboardButton("📞 Admin Support", url=f"https://t.me/{SUPPORT_USER}")
    
    markup.add(btn1, btn2, btn3, btn4)

    text = (f"স্বাগতম {message.from_user.first_name}!\n\n"
            "এটি **TEAM AV OFFICIAL** এর অটো সিগনাল বট।\n"
            "এখান থেকে আপনি ১০০% নির্ভুল উইন-গো সিগনাল পাবেন।\n\n"
            "নিচের বাটনগুলো ব্যবহার করুন:")
    bot.send_message(message.chat.id, text, reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data == "manual_signal")
def manual_signal(call):
    if last_period:
        res = get_prediction(last_period)
        bot.send_message(call.message.chat.id, f"🎯 Current Period: `{last_period[-5:]}`\nPrediction: {res}", parse_mode="Markdown")
    else:
        bot.answer_callback_query(call.id, "সিগনাল লোড হচ্ছে...")

# ব্রডকাস্ট (অ্যাডমিন মেসেজ)
@bot.message_handler(commands=['broadcast'])
def broadcast(message):
    msg_text = message.text.replace('/broadcast ', '')
    for user in list(user_list):
        try: bot.send_message(user, f"📢 **NOTICE**\n\n{msg_text}", parse_mode="Markdown")
        except: pass

if __name__ == "__main__":
    threading.Thread(target=auto_signal_checker).start()
    bot.infinity_polling()

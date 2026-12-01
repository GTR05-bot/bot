import os
import requests
import threading
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.getenv("TOKEN")
API_KEY = os.getenv("API_KEY")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلا بيك ⚽\nكتب /live باش تشوف الماتشات الحية\nكتب /today باش تشوف ماتشات اليوم")

async def live(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = "https://v3.football.api-sports.io/fixtures?live=all"
    headers = {"x-apisports-key": API_KEY}
    r = requests.get(url, headers=headers).json()
    if not r.get("response"):
        await update.message.reply_text("ماكاين حتى ماتش دابا")
        return
    msg = "🔴 الماتشات الحية:\n\n"
    for m in r["response"][:10]:
        home = m["teams"]["home"]["name"]
        away = m["teams"]["away"]["name"]
        gh = m["goals"]["home"]
        ga = m["goals"]["away"]
        msg += f"{home} {gh} - {ga} {away}\n"
    await update.message.reply_text(msg)

async def today(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from datetime import date
    d = str(date.today())
    url = f"https://v3.football.api-sports.io/fixtures?date={d}"
    headers = {"x-apisports-key": API_KEY}
    r = requests.get(url, headers=headers).json()
    if not r.get("response"):
        await update.message.reply_text("ماكاين حتى ماتش اليوم")
        return
    msg = "📅 ماتشات اليوم:\n\n"
    for m in r["response"][:15]:
        home = m["teams"]["home"]["name"]
        away = m["teams"]["away"]["name"]
        msg += f"{home} vs {away}\n"
    await update.message.reply_text(msg)
web = Flask(__name__)

@web.route('/')
def home():
    return "Bot is running"

def run_web():
    web.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))

threading.Thread(target=run_web, daemon=True).start()
app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("live", live))
app.add_handler(CommandHandler("today", today))
app.run_polling()

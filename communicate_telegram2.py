import asyncio
from telegram import ForceReply, Update, ReplyKeyboardMarkup
from telegram.constants import ParseMode, ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from telegram.ext import ApplicationBuilder
from telegram.ext import Updater


BOT_TOKEN = "7806007337:AAGSoW5LfWoPseQZT3oS2LfORgsMP4L1lmM"
# 1. create async function
async def respond_hello(update: Update,
                        context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /hello is issued."""
    user = update.effective_user
    # bot replies to the message sending a string with the username
    await update.message.reply_html(
        f"Yoo {user.username}!",
        reply_markup=ForceReply(selective=True),
    )

async def send_more(chat, msg):
    application = ApplicationBuilder().token(BOT_TOKEN).build()
    await application.bot.sendMessage(chat_id=chat, text=msg)

if __name__ == "__main__":
    asyncio.run(send_more('5675222390', 'upwork info.'))

# updater = Updater(BOT_TOKEN,update_queue= )
# updater.bot.send_message(chat_id='5675222390',text='Please send OTP code in 15 minutes.')
# start and poll for updates, press CRTL+C to stop
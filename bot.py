#!/usr/bin/env python
import datetime
import time
import sys
import telegram
BOT_TOKEN = "7806007337:AAGSoW5LfWoPseQZT3oS2LfORgsMP4L1lmM" # TODO: put your bot token here

import logging
import random
from telegram import ForceReply, Update, ReplyKeyboardMarkup
from telegram.constants import ParseMode, ChatAction
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from functools import wraps
import asyncio
from telegram.ext import ApplicationBuilder
import subprocess

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO)
logger = logging.getLogger(__name__)
OTP_code = ""


def send_action(action):
    """Sends `action` while processing func command."""

    def decorator(func):
        @wraps(func)
        async def command_func(update, context, *args, **kwargs):
            await context.bot.send_chat_action(chat_id=update.effective_message.chat_id, action=action)
            return await func(update, context, *args, **kwargs)

        return command_func

    return decorator

async def admin_exit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.application.stop_running()
#_______________________________HANDLERS____________________________________
@send_action(ChatAction.TYPING)
async def unknown_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global  OTP_code
    chat = update.effective_chat
    text = update.effective_message.text
    if chat:
        OTP_code = text
        # # await context.bot.message
        # await context.bot.send_message(
        #     chat_id=chat.id,
        #     text=f"I am processing with this {text}")
    await admin_exit(update,context)

async def send_more(chat, msg):
    # application = ApplicationBuilder().token(BOT_TOKEN).build()
    application = Application.builder().token(BOT_TOKEN).build()
    await application.bot.sendMessage(chat_id=chat, text=msg)
    # application.stop_running()

def waiting_response():
    app = Application.builder().token(BOT_TOKEN).build()
    # chat = '5675222390'
    # msg = 'hehe'
    # app.bot.sendMessage(chat_id=chat, text=msg)
    app.add_handler(MessageHandler(filters.TEXT, unknown_command))
    app.run_polling()

# async def send(chat, msg):
#     await telegram.Bot(BOT_TOKEN).sendMessage(chat_id=chat, text=msg)
#     # asyncio.get_event_loop().close()
#     loop = asyncio.get_event_loop()
#     future = asyncio.run_coroutine_threadsafe(waiting_response(),loop)
#
#_______________________________MAIN________________________________________


# if __name__ == "__main__":
# 1. Build the .exe file
message = sys.argv[1]
asyncio.run(send_more('5675222390', f"{message}"))

# waiting_response()
# print(OTP_code)



# print("hihi")
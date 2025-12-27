import os
import subprocess
import pyautogui
import time
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from io import BytesIO
from selenium import webdriver
from selenium.webdriver.common.by import By

# Токен вашого бота
TOKEN = "7413685188:AAEHNlqQt0IHOMURjz70UY6Qfy15K7WcsiQ"

# Словник для збереження стану користувачів
user_state = {}

# Функція для зняття скріншоту
async def screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if user_state.get(user_id) != 'initialized':
        await update.message.reply_text("Будь ласка, спочатку запустіть бота за допомогою команди /start.")
        return

    try:
        screenshot = pyautogui.screenshot()
        bio = BytesIO()
        bio.name = 'screenshot.png'
        screenshot.save(bio, format='PNG')
        bio.seek(0)
        await update.message.reply_document(document=bio)
    except Exception as e:
        await update.message.reply_text(f"Помилка при знятті скріншоту: {str(e)}")

# Функція для команди /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    user_state[user_id] = 'initialized'
    welcome_message = (
        "Привіт! Я — ваш помічник для керування комп'ютером через Telegram.\n\n"
        "Можете виконувати те що забажаєте після натиснення /start — команди для початку роботи.\n"
    )
    await update.message.reply_text(welcome_message)

# Функція для команди /open_paint
async def open_paint(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        subprocess.Popen(["mspaint"])
        await update.message.reply_text("Програма Paint була успішно відкрита.")
    except Exception as e:
        await update.message.reply_text(f"Помилка при відкритті Paint: {str(e)}")

# Функція для команди /open_spotify
async def open_spotify(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        subprocess.Popen(["spotify"])
        await update.message.reply_text("Програма Spotify була успішно відкрита.")
    except Exception as e:
        await update.message.reply_text(f"Помилка при відкритті Spotify: {str(e)}")

# Функція для команди /resume_spotify
async def resume_spotify(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        pyautogui.press('playpause')  # натискає клавішу "Play/Pause"
        await update.message.reply_text(
            "Виконано: відтворення у Spotify було призупинено або поновлено, залежно від поточного стану."
        )
    except Exception as e:
        await update.message.reply_text(f"Помилка при виконанні команди: {str(e)}")

# Функція для команди /next_track
async def next_track(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        pyautogui.press('nexttrack')  # натискає клавішу "Next Track"
        await update.message.reply_text("Перемикання на наступний трек у Spotify виконано.")
    except Exception as e:
        await update.message.reply_text(f"Помилка при виконанні команди: {str(e)}")

# Функція для команди /website
async def open_website(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global browser_process
    user_id = update.message.from_user.id
    if user_state.get(user_id) != 'initialized':
        await update.message.reply_text("Будь ласка, спочатку запустіть бота за допомогою команди /start.")
        return

    if update.message.text == "/website_autoria":
        url = "https://auto.ria.com/uk/"
    elif update.message.text == "/website_youtube":
        url = "https://www.youtube.com"
    elif context.args:
        url = context.args[0]
    else:
        await update.message.reply_text("Будь ласка, надайте посилання для відкриття після команди /website.")
        return

    try:
        if browser_process and browser_process.poll() is None:
            await update.message.reply_text(f"Вебсайт вже відкритий: {url}")
            return

        browser_process = subprocess.Popen(["start", "chrome", url], shell=True)
        await update.message.reply_text(f"Вебсайт {url} було успішно відкрито.")
    except Exception as e:
        await update.message.reply_text(f"Помилка при відкритті вебсайту: {str(e)}")

# Функція для команди /youtube_search
async def youtube_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if user_state.get(user_id) != 'initialized':
        await update.message.reply_text("Будь ласка, спочатку запустіть бота за допомогою команди /start.")
        return

    if context.args:
        search_query = " ".join(context.args)
        try:
            # Відкриваємо браузер за допомогою Selenium
            driver = webdriver.Chrome()  # Тут може бути ваш шлях до chromedriver
            driver.get(f"https://www.youtube.com/results?search_query={search_query}")
            time.sleep(5)

            # Знаходимо перше відео на сторінці
            first_video = driver.find_element(By.XPATH, '//*[@id="video-title"]')
            first_video.click()  # Клікаємо на перше відео
            await update.message.reply_text(f"Перше відео за запитом '{search_query}' було відкрито!")

        except Exception as e:
            await update.message.reply_text(f"Помилка при виконанні пошуку: {str(e)}")
    else:
        await update.message.reply_text("Будь ласка, вкажіть запит після команди /youtube_search.")

# Створюємо об'єкт Application
application = Application.builder().token(TOKEN).build()

# Додаємо обробники для команд
application.add_handler(CommandHandler("start", start))
application.add_handler(CommandHandler("screenshot", screenshot))
application.add_handler(CommandHandler("website_autoria", open_website))
application.add_handler(CommandHandler("website", open_website))
application.add_handler(CommandHandler("website_youtube", open_website))
application.add_handler(CommandHandler("youtube_search", youtube_search))
application.add_handler(CommandHandler("open_paint", open_paint))
application.add_handler(CommandHandler("open_spotify", open_spotify))
application.add_handler(CommandHandler("resume_spotify", resume_spotify))
application.add_handler(CommandHandler("next_track", next_track))

# Запускаємо бота
application.run_polling()

# Telegram Reminder Bot

A Telegram bot that allows users to set reminders.

---

## Features

*   **/remind**: Initiates a conversation to set a reminder. The bot will ask for the reminder text and then provide options for when to send the reminder.
*   **Quick Time Options**: Set reminders for "In 10 minutes", "In 1 hour", "Tomorrow at 9:00", or "Day after tomorrow at 12:00".
*   **Custom Date & Time**: Provides an option to set a reminder at a specific date and time using the format `HH:MM DD.MM.YYYY`.
*   **/cancel**: Cancels the reminder creation process at any time.

---

## Tech Stack

*   Python 3.12
*   python-telegram-bot
*   apscheduler

---

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repository-url>
    cd telegram-reminder-bot
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Set your bot token:**
    Open `main.py` and replace `"YOUR_TELEGRAM_BOT_TOKEN_HERE"` with your actual Telegram bot token. 

4.  **Run the bot:**
    ```bash
    python main.py
    ```

---

## Demo

![demo](image.png)
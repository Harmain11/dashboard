import logging
import openai
import json
import http.client
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes


# Set your OpenAI API key and Telegram bot token
openai.REDACTED_SECRET_ASSIGNMENT =REDACTED_SECRET
BOT_REDACTED_SECRET_ASSIGNMENT =REDACTED_SECRET
# For now, we use localhost for the dashboard
DASHBOARD_URL = "https://7c35-2400-adc7-110e-5800-e94e-8c34-ef6e-5a30.ngrok-free.app/index.html"

# Common headers for RapidAPI calls
HEADERS = {
    'x-rapidapi-key': "85d1ab7533mshf1f46cdab74ca70p1d71fajsn0df626c3a9ee",
    'x-rapidapi-host': "free-api-live-football-data.p.rapidapi.com"
}

### Helper functions to fetch API data ###
def fetch_data(endpoint: str) -> str:
    """Fetch data from the provided endpoint."""
    conn = http.client.HTTPSConnection("free-api-live-football-data.p.rapidapi.com")
    conn.request("GET", endpoint, headers=HEADERS)
    res = conn.getresponse()
    data = res.read()
    return data.decode("utf-8")

def fetch_live_matches() -> str:
    """Retrieve data for today’s live matches."""
    return fetch_data("/football-current-live")

def fetch_upcoming_matches() -> str:
    """Retrieve upcoming match events using today's date (formatted as YYYYMMDD)."""
    today_date = datetime.now().strftime("%Y%m%d")
    endpoint = f"/football-get-matches-by-date?date={today_date}"
    return fetch_data(endpoint)

def fetch_trending_news() -> str:
    """Retrieve trending football news."""
    return fetch_data("/football-get-trendingnews")

### Analysis functions ###
def analyze_live_matches() -> str:
    """
    Fetch live match data, parse the JSON to generate a summary of matchups,
    then append trimmed raw data and an analysis prompt.
    """
    try:
        live_matches_raw = fetch_live_matches()
        live_matches_json = json.loads(live_matches_raw)
        summary = "=== LIVE MATCHES SUMMARY ===\n"
        if "data" in live_matches_json:
            for event in live_matches_json["data"]:
                home_team = event.get("homeTeam", "Unknown")
                away_team = event.get("awayTeam", "Unknown")
                summary += f"{home_team} vs {away_team}\n"
        else:
            summary += "No match summary available."
        trimmed_raw = live_matches_raw[:1000]
    except Exception as e:
        summary = f"Error processing live match summary: {e}"
        trimmed_raw = ""
    
    result = (
        summary + "\n\n" +
        "=== RAW LIVE MATCHES DATA (trimmed) ===\n" + trimmed_raw + "\n\n" +
        "=== ANALYSIS REQUEST ===\n" +
        "Based on the above live match data, please provide a detailed analysis including insights on team performance and predictions."
    )
    return result

def analyze_latest_news() -> str:
    """
    Fetch trending news, trim it, and append an analysis prompt.
    """
    try:
        news_raw = fetch_trending_news()
        trimmed_news = news_raw[:2000]
    except Exception as e:
        trimmed_news = f"Error fetching trending news: {e}"
    
    result = (
        "=== TRENDING NEWS ===\n" + trimmed_news + "\n\n" +
        "=== ANALYSIS REQUEST ===\n" +
        "Based on the above news, please provide a detailed analysis of the current state of football, highlighting key stories and their potential impact on teams."
    )
    return result

def analyze_upcoming_matches() -> str:
    """
    Fetch upcoming match data for today's date, parse the JSON to generate a summary of matchups,
    then append trimmed raw data and an analysis prompt.
    """
    try:
        upcoming_raw = fetch_upcoming_matches()
        upcoming_json = json.loads(upcoming_raw)
        summary = "=== UPCOMING MATCHES SUMMARY ===\n"
        if "data" in upcoming_json:
            for event in upcoming_json["data"]:
                home_team = event.get("homeTeam", "Unknown")
                away_team = event.get("awayTeam", "Unknown")
                summary += f"{home_team} vs {away_team}\n"
        else:
            summary += "No match summary available."
        trimmed_raw = upcoming_raw[:1000]
    except Exception as e:
        summary = f"Error processing upcoming match summary: {e}"
        trimmed_raw = ""
    
    result = (
        summary + "\n\n" +
        "=== RAW UPCOMING MATCHES DATA (trimmed) ===\n" + trimmed_raw + "\n\n" +
        "=== ANALYSIS REQUEST ===\n" +
        "Based on the above upcoming match data, please provide a detailed analysis including predictions and key fixture details."
    )
    return result

# New: Analysis function for Champions League predictions using the provided API endpoint.
def analyze_champions_league_predictions() -> str:
    """
    Fetch fixture and prediction data for the Champions League using the
    /football-get-all-matches-by-league?leagueid=42 API endpoint.
    Extract only matches that haven't started (i.e. "notStarted" is True),
    then append trimmed raw data and an analysis prompt for GPT to provide prediction percentages.
    """
    try:
        cl_raw = fetch_data("/football-get-all-matches-by-league?leagueid=42")
        cl_json = json.loads(cl_raw)
        summary = "=== CHAMPIONS LEAGUE FIXTURES (Not Started) ===\n"
        # Use the provided JSON structure to extract matches
        matches = cl_json.get("response", {}).get("matches", [])
        not_started_matches = [match for match in matches if match.get("notStarted") is True]
        for match in not_started_matches:
            home_team = match.get("home", {}).get("name", "Unknown")
            away_team = match.get("away", {}).get("name", "Unknown")
            summary += f"{home_team} vs {away_team}\n"
        trimmed_raw = cl_raw[:1000]
    except Exception as e:
        summary = f"Error processing Champions League fixtures: {e}"
        trimmed_raw = ""
    
    result = (
        summary + "\n\n" +
        "=== RAW FIXTURE DATA (trimmed) ===\n" + trimmed_raw + "\n\n" +
        "=== ANALYSIS REQUEST ===\n" +
        "Based on the above Champions League fixture data (only matches that haven't started), please provide a detailed analysis including prediction percentages for the winning team in each upcoming match."
    )
    return result

### GPT Analysis Function ###
def gpt_analysis_for_function_result(function_name: str, function_result: str) -> str:
    """
    Pass the function result to GPT along with an extra prompt requesting detailed analysis.
    Returns GPT's final analysis.
    """
    messages = [
        {"role": "system", "content": "You are an expert football analyst."},
        {"role": "function", "name": function_name, "content": function_result},
        {"role": "user", "content": "Now please provide your detailed analysis based on the above data."}
    ]
    response = openai.ChatCompletion.create(
        model="gpt-4-0613",
        messages=messages
    )
    final_message = response["choices"][0]["message"]["content"]
    return final_message

### Inline Keyboard Helper ###
def get_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton("Live Update", callback_data='live')],
        [InlineKeyboardButton("Upcoming Matches Analyse", callback_data='upcoming')],
        [InlineKeyboardButton("Latest News", callback_data='news')],
        [InlineKeyboardButton("Champions League Predictions", callback_data='champions')],  # New Button
        [InlineKeyboardButton("Dashboard", url=DASHBOARD_URL)]
    ]
    return InlineKeyboardMarkup(keyboard)

### Telegram Bot Handlers ###
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Please choose an option:", reply_markup=get_keyboard())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    choice = query.data
    if choice == "live":
        function_result = analyze_live_matches()
        analysis = gpt_analysis_for_function_result("analyze_live_matches", function_result)
        await query.edit_message_text(text="Live Update Analysis:\n" + analysis, reply_markup=get_keyboard())
    elif choice == "upcoming":
        function_result = analyze_upcoming_matches()
        analysis = gpt_analysis_for_function_result("analyze_upcoming_matches", function_result)
        await query.edit_message_text(text="Upcoming Matches Analysis:\n" + analysis, reply_markup=get_keyboard())
    elif choice == "news":
        function_result = analyze_latest_news()
        analysis = gpt_analysis_for_function_result("analyze_latest_news", function_result)
        await query.edit_message_text(text="Latest News Analysis:\n" + analysis, reply_markup=get_keyboard())
    elif choice == "champions":  # New branch for Champions League Predictions
        function_result = analyze_champions_league_predictions()
        analysis = gpt_analysis_for_function_result("analyze_champions_league_predictions", function_result)
        await query.edit_message_text(text="Champions League Predictions Analysis:\n" + analysis, reply_markup=get_keyboard())
    else:
        await query.edit_message_text(text="Unknown option selected.", reply_markup=get_keyboard())

async def unknown_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message_text = update.message.text
    bot_username = context.bot.username

    if f"@{bot_username}" in message_text:  # Check if bot was mentioned
        await update.message.reply_text("Please choose an option:", reply_markup=get_keyboard())
    else:
        await update.message.reply_text("ℹ️ Please use the provided buttons to interact with this bot.")

### Main Function ###
def main():
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO
    )
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown_handler))
    application.run_polling()

if __name__ == "__main__":
    main()

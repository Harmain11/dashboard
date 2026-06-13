Telegram Football Analysis Bot

This project implements a Telegram bot that provides detailed football analysis by fetching data from RapidAPI and using OpenAI's GPT-4 API to generate expert insights. The bot offers several options via an inline keyboard:

Live Update: Retrieves live match data, summarizes matchups (e.g., "Team A vs Team B"), and returns GPT-generated analysis on team performance and predictions.

Upcoming Matches Analyse: Retrieves upcoming match data (using today’s date), summarizes matchups, and returns GPT-generated analysis including fixture details and predictions.

Latest News: Retrieves trending football news and returns GPT-generated analysis of current football stories and their impact.

Dashboard: Opens a dashboard page that displays a live score widget. This page is hosted locally and exposed via ngrok.

Features

Real-Time Data: Fetches live football match data from RapidAPI.

GPT-4 Analysis: Uses OpenAI's GPT-4 to produce detailed football analysis and predictions.

Easy Interaction: Inline keyboard interface in Telegram for quick access to options.

Dashboard Integration: Opens a local dashboard (exposed via ngrok) that shows a live score widget.

Requirements

Python 3.7 or later

Telegram Bot Token (from BotFather)

OpenAI API Key (from OpenAI)

ngrok (to expose your local dashboard)

Installation

Clone the Repository:

git clone <repository_url>
cd <repository_directory>

Create a Virtual Environment (optional but recommended):

python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

Install the Required Packages:

pip install -r requirements.txt

Setup

Configure API Keys:

Replace "YOUR_TELEGRAM_BOT_TOKEN" in the bot code with your Telegram Bot Token.

Replace "YOUR_OPENAI_API_KEY" in the bot code with your OpenAI API Key.

Dashboard Setup with ngrok:

Place your index.html file (see below) in a folder.

Serve the folder locally (e.g., using Python’s HTTP server):

python -m http.server 80

Run ngrok to expose your local server:

ngrok http 80

Ngrok will provide you with a public URL (e.g., https://abcd1234.ngrok.io).

Update the DASHBOARD_URL variable in the bot code to:

DASHBOARD_URL = "https://abcd1234.ngrok.io/index.html"

index.html

Your index.html file should look like this:

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Live Score Widget Dashboard</title>
</head>
<body>
    <!-- LIVESCORE WIDGET SOCCERSAPI.COM -->
    <div id="ls-widget" data-w="awo_w8042_67b99e94975d9" class="livescore-widget"></div>
    <script type="text/javascript" src="https://ls.soccersapi.com/widget/res/awo_w8042_67b99e94975d9/widget.js"></script>
    <!-- LIVESCORE WIDGET SOCCERSAPI.COM -->
</body>
</html>

Running the Bot

Run the bot script as a standalone Python file:

python app.py

In Telegram, send the /start command to your bot. The inline keyboard will display four options:

Live Update

Upcoming Matches Analyse

Latest News

Dashboard

Selecting any of the first three options will return GPT-generated analysis, while the Dashboard button will open your live score widget dashboard in your browser.
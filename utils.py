# import yfinance as yf
# from bs4 import BeautifulSoup
# import requests
# from datetime import datetime, timedelta
# import random
# import pandas as pd

# # Use GPT-3.5 for now via OpenAI Free API (optional)
# import openai
# openai.api_key = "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"  # Replace or use local LLM later

# def get_ticker(company_name):
#     search = yf.Ticker(company_name)
#     return search.ticker or company_name


# def get_recent_trend(ticker):
#     try:
#         print(f"\n>>> Fetching data for: {ticker}")
#         data = yf.download(ticker, period="15d", interval="1d", auto_adjust=True, progress=False)

#         if data.empty:
#             raise ValueError("No stock data downloaded.")

#         # Flatten MultiIndex if necessary
#         if isinstance(data.columns, pd.MultiIndex):
#             data.columns = [' '.join(col).strip() for col in data.columns.values]

#         print("Available columns:", data.columns.tolist())

#         # Try to find a usable price column
#         price_col = f'Close {ticker}'

#         if not price_col:
#             raise ValueError("No 'Close' or equivalent price column found.")

#         # Calculate % change
#         data["Pct Change"] = data[price_col].pct_change() * 100
#         data = data.dropna(subset=["Pct Change"])

#         if data.empty:
#             raise ValueError("No valid data after computing % change.")

#         change_day = data["Pct Change"].abs().idxmax()
#         change_pct = data.loc[change_day, "Pct Change"]

#         return change_day.strftime("%Y-%m-%d"), round(change_pct, 2)

#     except Exception as e:
#         print("Error in get_recent_trend:", repr(e))
#         return "N/A", 0.0



# def scrape_google_news(company, date):
#     query = f"{company} stock news {date}"
#     headers = {"User-Agent": "Mozilla/5.0"}
#     url = f"https://www.google.com/search?q={query}&tbm=nws"
#     response = requests.get(url, headers=headers)
#     soup = BeautifulSoup(response.text, "html.parser")
#     headlines = [a.text for a in soup.select("div.BNeawe.vvjwJb.AP7Wnd")][:5]
#     return headlines or ["No major headlines found."]

# def ask_llm(company, date, pct, headlines):
#     prompt = f"""{company} stock moved {pct}% on {date}.
# Here are some headlines:
# {chr(10).join([f"{i+1}. {h}" for i, h in enumerate(headlines)])}

# Explain in simple terms why the stock might have moved.
# """
#     try:
#         response = openai.ChatCompletion.create(
#             model="gpt-3.5-turbo",
#             messages=[{"role": "user", "content": prompt}]
#         )
#         return response.choices[0].message.content.strip()
#     except:
#         return "No major events, Hence No explanation available."

# def explain_stock_move(company_name):
#     ticker = get_ticker(company_name)
#     date, pct = get_recent_trend(ticker)

#     if date == "N/A":
#         return {
#             "date": "N/A",
#             "pct_change": 0.0,
#             "headlines": ["No data available for this company."],
#             "reddit_sentiment": "Unknown",
#             "reddit_score": 0.0,
#             "reddit_posts": [],
#             "explanation": "Unable to generate explanation due to missing price data."
#         }

#     headlines = scrape_google_news(company_name, date)
#     #reddit_sentiment, reddit_score, reddit_posts = fetch_reddit_sentiment_scrape(company_name)
#     explanation = ask_llm(company_name, date, pct, headlines)

#     return {
#         "date": date,
#         "pct_change": pct,
#         "headlines": headlines,
#         #"reddit_sentiment": reddit_sentiment,
#        # "reddit_score": reddit_score,
#         #"reddit_posts": reddit_posts,
#         "explanation": explanation
#     }


import yfinance as yf
from bs4 import BeautifulSoup
import requests
from datetime import datetime, timedelta
import pandas as pd
import openai
import re

# Sentiment analysis dependencies
from textblob import TextBlob
import praw  # For Reddit API
from openai import OpenAI
# OpenAI key for LLM
#openai.api_key = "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"  # Replace with your OpenAI API key

# Reddit API credentials (register an app on Reddit to get these)
reddit = praw.Reddit(
    client_id="tehJ5XqbQNjLaKaDtEbirA",
    client_secret="	5U3PLbnrg22On-w983yAoA1ipxB1aA",
    user_agent="stock-sentiment-analyzer"
)

def get_ticker(company_name):
    try:
        ticker = yf.Ticker(company_name).info.get('symbol', company_name)
        return ticker
    except:
        return company_name

def safe_download(ticker, retries=3):
    for _ in range(retries):
        try:
            data = yf.download(ticker, period="15d", interval="1d", auto_adjust=True, progress=False)
            if not data.empty:
                return data
        except Exception as e:
            print(f"Retrying due to error: {e}")
    raise ValueError("No stock data downloaded after retries.")

def get_recent_trend(ticker):
    try:
        print(f"\n>>> Fetching data for: {ticker}")
        data = safe_download(ticker)

        if isinstance(data.columns, pd.MultiIndex):
            data.columns = [' '.join(col).strip() for col in data.columns.values]

        close_col = [col for col in data.columns if 'Close' in col]
        if close_col:
            price_col = close_col[0]
        else:
            raise ValueError("'Close' column missing after flattening.")

        data["Pct Change"] = data[price_col].pct_change() * 100
        data = data.dropna(subset=["Pct Change"])

        if data.empty:
            raise ValueError("No valid data after computing % change.")

        change_day = data["Pct Change"].abs().idxmax()
        change_pct = data.loc[change_day, "Pct Change"]

        return change_day.strftime("%Y-%m-%d"), round(change_pct, 2)

    except Exception as e:
        print("Error in get_recent_trend:", repr(e))
        return "N/A", 0.0

def scrape_google_news(company, date):
    try:
        query = f"{company} stock news {date}"
        headers = {"User-Agent": "Mozilla/5.0"}
        url = f"https://www.google.com/search?q={query}&tbm=nws"
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, "html.parser")
        headlines = [a.text for a in soup.select("div.BNeawe.vvjwJb.AP7Wnd")][:5]
        return headlines or ["No major headlines found."]
    except:
        return ["Error fetching headlines."]

def fetch_reddit_sentiment_scrape(company):
    try:
        query = company.lower()
        posts = []
        sentiment_score = 0
        for submission in reddit.subreddit("all").search(query, sort="new", time_filter="day", limit=10):
            if submission.title:
                posts.append(submission.title)
                blob = TextBlob(submission.title)
                sentiment_score += blob.sentiment.polarity

        avg_score = sentiment_score / len(posts) if posts else 0
        sentiment = "Positive" if avg_score > 0.1 else "Negative" if avg_score < -0.1 else "Neutral"
        return sentiment, round(avg_score, 3), posts[:5]
    except Exception as e:
        print("Reddit scraping error:", e)
        return "Unknown", 0.0, []

def ask_llm(company, date, pct, headlines, reddit_sentiment, reddit_score):
    prompt = f"""{company} stock moved {pct}% on {date}.

Google News Headlines:
{chr(10).join([f"- {h}" for h in headlines])}

Reddit Sentiment: {reddit_sentiment} (score: {reddit_score})

Explain in simple terms why the stock might have moved.
"""
    try:
        
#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
        client = OpenAI(api_key="")

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}]
        )

        reply = response.choices[0].message.content
        return response.choices[0].message.content.strip()
    except Exception as e:
        print("LLM error:", e)
        return "No explanation generated."

def explain_stock_move(company_name):
    ticker = get_ticker(company_name)
    date, pct = get_recent_trend(ticker)

    if date == "N/A":
        return {
            "date": "N/A",
            "pct_change": 0.0,
            "headlines": ["No data available for this company."],
            "reddit_sentiment": "Unknown",
            "reddit_score": 0.0,
            "reddit_posts": [],
            "explanation": "Unable to generate explanation due to missing price data."
        }

    headlines = scrape_google_news(company_name, date)
    reddit_sentiment, reddit_score, reddit_posts = fetch_reddit_sentiment_scrape(company_name)
    explanation = ask_llm(company_name, date, pct, headlines, reddit_sentiment, reddit_score)

    return {
        "date": date,
        "pct_change": pct,
        "headlines": headlines,
        "reddit_sentiment": reddit_sentiment,
        "reddit_score": reddit_score,
        "reddit_posts": reddit_posts,
        "explanation": explanation
    }

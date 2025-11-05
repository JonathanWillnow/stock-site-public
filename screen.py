import time
from datetime import datetime
import time
import pandas as pd
import os
import pandas as pd
import numpy as np
import yfinance as yf
import random
import requests
import json
from fake_useragent import UserAgent
from collections import Counter
from contextlib import redirect_stdout
import io



def send_message_to_bot(token, chat_id, message):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message}
    requests.post(url, json=payload)


run_on_win = 1
msg = f"{datetime.today().strftime('%Y-%m-%d')} - Daily screening started"
print(msg)
send_message_to_bot(TOKEN, CHAT_ID, message=msg)

# Connect to DB
import sqlite3
if run_on_win:
    conn = sqlite3.connect('flaskblog/site.db')
else:
    conn = sqlite3.connect('/home/ubuntu/deployed_app/stock-site/flaskblog/site.db')
c = conn.cursor()

sql_query = pd.read_sql_query ('''SELECT * FROM Stockscreener''', conn)
df_all = pd.DataFrame(sql_query)
conn.close()

# Load your list of tickers from df_all
dow_list = df_all.ticker.tolist()

# DataFrame to store the general metrics
df = pd.DataFrame({})
ls_exception = []

# Initialize a session
session = requests.Session()

# Set up a fake user agent
headers = {'User-Agent': UserAgent().random}

# Set headers for the session
session.headers.update(headers)

try:
    if bool(yf.Ticker(ticker="MMM", session=None).info):
        send_message_to_bot(TOKEN, CHAT_ID, message=f"Request successful. Total stocks for this run: {len(dow_list)}")
    else: print(yf.Ticker(ticker="MMM", session=None).info)
except Exception as e:
    print(f"An error occurred: {e}")
    send_message_to_bot(TOKEN, CHAT_ID, message=f"An error occurred: {e}. \nNot continuing with the screening for today")
    time.sleep(1)
    quit()

for ticker in dow_list:
    time.sleep(random.uniform(1, 1.4))  # Random sleep to avoid rate limiting
    try:
        stock = yf.Ticker(ticker=ticker, session=None)
        info = stock.info

        # General metrics
        df = pd.concat([
            df,
            pd.DataFrame({
                'Ticker': ticker,
                'ISIN': df_all[df_all.ticker == ticker].ISIN.values,
                'name': df_all[df_all.ticker == ticker].name.values,
                'Enterprise Value': info.get("enterpriseValue", np.nan),
                'Enterprise Value/EBITDA': info.get("enterpriseToEbitda", np.nan),
                'Enterprise Value/Revenue': info.get("enterpriseToRevenue", np.nan),
                'Forward P/E': info.get("forwardPE", np.nan),
                'Market Cap (intraday)': info.get("marketCap", np.nan),
                'PEG Ratio (5 yr expected)': info.get("trailingPegRatio", np.nan),
                'Price/Book (mrq)': info.get("priceToBook", np.nan),
                'Price/Sales (ttm)': info.get("priceToSalesTrailing12Months", np.nan),
                'Trailing P/E': info.get("trailingPE", np.nan),
                'debtToEquity': info.get("debtToEquity", np.nan),
                'revenuePerShare': info.get("revenuePerShare", np.nan),
                'returnOnAssets': info.get("returnOnAssets", np.nan),
                'returnOnEquity': info.get("returnOnEquity", np.nan),
                'grossMargins': info.get("grossMargins", np.nan),
                'ebitdaMargins': info.get("ebitdaMargins", np.nan),
                'operatingMargins': info.get("operatingMargins", np.nan),
                'dividendYield': info.get("dividendYield", np.nan),
                'payoutRatio': info.get("payoutRatio", np.nan),
                'fiveYearAvgDividendYield': info.get("fiveYearAvgDividendYield", np.nan),
                'industry': df_all[df_all.ticker == ticker].industry.values,
                'country': df_all[df_all.ticker == ticker].stockindex.values,
            }, index=[0])
        ])

       

    except Exception as e:
        print(f"Exception while processing {ticker}: {e}")
        ls_exception.append(e)

# Continues on working with the "normal" data
combined_stats_wide = df.reset_index(drop=True)


for index, row in combined_stats_wide.iterrows():
    for col in combined_stats_wide.columns:
        if col in ['Enterprise Value', 'Enterprise Value/EBITDA', 'Enterprise Value/Revenue', 'Forward P/E', 'Market Cap (intraday)', 'PEG Ratio (5 yr expected)', 'Price/Book (mrq)', 'Price/Sales (ttm)', 'Trailing P/E']:
            try:
                combined_stats_wide.at[index,col] = combined_stats_wide.at[index,col].split(" - ")[0]
            except:
                pass
            try:
                if "x" in combined_stats_wide.at[index,col]:
                    combined_stats_wide.at[index,col] = "NaN"
            except:
                pass

for col in combined_stats_wide.columns:
    if not col in ["Ticker", "ISIN", "name", "industry", "country"]:
        combined_stats_wide[col] = round(combined_stats_wide[col].astype(float),2)



# Last changes then saving as pickle
combined_stats_wide['Enterprise Value'] = combined_stats_wide['Enterprise Value'] / 1e6
combined_stats_wide['Market Cap (intraday)'] = combined_stats_wide['Market Cap (intraday)'] / 1e6
combined_stats_f = combined_stats_wide.drop_duplicates(subset = ["Ticker", "ISIN"])
combined_stats_f.to_pickle("flaskblog/processed_data/yf_data.pkl")
time.sleep(2)
send_message_to_bot(TOKEN, CHAT_ID, message=f"Summary of Exceptions: {dict(Counter(ls_exception).items())}")
time.sleep(5)
msg = f"{datetime.today().strftime('%Y-%m-%d')} - Daily screening process ended. Final dataset contains ~ {len(combined_stats_f.dropna(subset=['Enterprise Value']))} rows"
print(msg)
send_message_to_bot(TOKEN, CHAT_ID, message=msg)

time.sleep(2)
os.system('sudo supervisorctl restart flaskapp')




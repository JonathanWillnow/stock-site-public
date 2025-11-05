"""
    This file contains several functions that are used on the Dash-App in different pages and for different processes. Therefore, I decided to refactor them into a seperate file.
"""

import pandas as pd
import numpy as np
import yfinance as yf
from dateutil.relativedelta import relativedelta
from datetime import datetime
import ujson as json
import urllib.request, json, time
from datetime import datetime
import time


def get_data_daily(TICKR, time_months=120,  time=None, interval = None):  # sourcery skip: use-datetime-now-not-today
    """
    Function to build the chart of a specific stock on the Dash-App.
    This function uses the finance.yahoo.com API to obtain daily closing prices for the selected ticker to then build up a chart from it.

    Inputs:
        TICKR(str): Ticker of a specific stock.

    Returns:
        A pd.DataFrame that contains the simple return as well as log. return of the specified stock.
    """
    # first we get all data so we can calculate all the SMA
    df_yahoo = yf.download(
        TICKR,
        end=datetime.today().strftime("%Y-%m-%d"),
        start=(datetime.today() - relativedelta(months=time_months)).strftime("%Y-%m-%d"),
        progress=False,
        interval=interval
    )
    df = df_yahoo.loc[:, ["Close"]]
    df.rename(columns={"Close": "adj_close"}, inplace=True)
    return df.reset_index()
    # window_size = 200
    # moving_averages_list = pd.Series(df.adj_close).rolling(window_size).mean().tolist()
    # # Remove null entries from the list
    # final_list = [np.NaN]*199 + moving_averages_list[window_size - 1:]
    # df["200MA"] = final_list

    # window_size = 100
    # moving_averages_list = pd.Series(df.adj_close).rolling(window_size).mean().tolist()
    # # Remove null entries from the list
    # final_list = [np.NaN]*99 + moving_averages_list[window_size - 1:]
    # df["100MA"] = final_list

    # window_size = 50
    # moving_averages_list = pd.Series(df.adj_close).rolling(window_size).mean().tolist()
    # # Remove null entries from the list
    # final_list = [np.NaN]*49 + moving_averages_list[window_size - 1:]
    # df["50MA"] = final_list

    # # now cutoff the dates we dont need in the front end
    # return df[df.index >= (datetime.today() - relativedelta(months=time) - relativedelta(days=200)).strftime("%Y-%m-%d")]
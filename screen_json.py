import time
from datetime import datetime
import pandas as pd
import os
import numpy as np
import yfinance as yf
import random
import json
from fake_useragent import UserAgent
import requests

# Replace with your actual token and chat ID from environment variables or config
TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
CHAT_ID = "YOUR_CHAT_ID"

def send_message_to_bot(token, chat_id, message):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message}
    requests.post(url, json=payload)

test = 1

# Connect to DB
import sqlite3
if test:
    conn = sqlite3.connect('flaskblog/site.db')
else:
    conn = sqlite3.connect('/home/ubuntu/deployed_app/stock-site/flaskblog/site.db')
c = conn.cursor()

sql_query = pd.read_sql_query ('''SELECT * FROM Stockscreener''', conn)
df_all = pd.DataFrame(sql_query)
conn.close()

# Load your list of tickers from df_all
dow_list = df_all.ticker.tolist()
#dow_list  = dow_list[:100]

# Separate dictionaries for financial statements
income_statements = {}
balance_sheets = {}
cash_flows = {}


# Initialize a session
session = requests.Session()

# Set up a fake user agent
headers = {'User-Agent': UserAgent().random}

# Set headers for the session
session.headers.update(headers)

send_message_to_bot(TOKEN, CHAT_ID, message=f"{datetime.today().strftime('%Y-%m-%d')} - Extraction Financials, Balance Sheet and Cashlows starting")

try:
    if bool(yf.Ticker(ticker="MMM", session=None).info):
        send_message_to_bot(TOKEN, CHAT_ID, message=f"Extraction Financials - Total stocks for this run: {len(dow_list)}")
except Exception as e:
    print(f"An error occurred: {e}")
    send_message_to_bot(TOKEN, CHAT_ID, message=f"Extraction Financials - An error occurred: {e}. \nNot continuing with the screening for today")
    time.sleep(1)
    quit()

for ticker in dow_list:
    time.sleep(random.uniform(0.5, 1.25))  # Random sleep to avoid rate limiting
    ########################################################################################################
    #                                               Financials                                             #
    #['Tax Effect Of Unusual Items', 'Tax Rate For Calcs', 'Normalized EBITDA', 'Total Unusual Items', 'Total Unusual Items Excluding Goodwill', 'Net Income From Continuing Operation Net Minority Interest', 'Reconciled Depreciation', 'Reconciled Cost Of Revenue', 'EBITDA', 'EBIT', 'Net Interest Income', 'Interest Expense', 'Interest Income', 'Normalized Income', 'Net Income From Continuing And Discontinued Operation', 'Total Expenses', 'Total Operating Income As Reported', 'Diluted Average Shares', 'Basic Average Shares', 'Diluted EPS', 'Basic EPS', 'Diluted NI Availto Com Stockholders', 'Net Income Common Stockholders', 'Otherunder Preferred Stock Dividend', 'Net Income', 'Minority Interests', 'Net Income Including Noncontrolling Interests', 'Net Income Continuous Operations', 'Tax Provision', 'Pretax Income', 'Other Non Operating Income Expenses', 'Special Income Charges', 'Other Special Charges', 'Impairment Of Capital Assets', 'Restructuring And Mergern Acquisition', 'Net Non Operating Interest Income Expense', 'Total Other Finance Cost', 'Interest Expense Non Operating', 'Interest Income Non Operating', 'Operating Income', 'Operating Expense', 'Other Operating Expenses', 'Research And Development', 'Selling General And Administration', 'Selling And Marketing Expense', 'Gross Profit', 'Cost Of Revenue', 'Total Revenue', 'Operating Revenue']
    ########################################################################################################
    try:
        stock = yf.Ticker(ticker=ticker, session=None)
        try:
            if not stock.financials.empty:
                income_statements[ticker] = {
                    datetime.strftime(date, "%Y-%m-%d"): data.to_dict()
                    for date, data in stock.financials.T.drop(['Tax Effect Of Unusual Items', 'Tax Rate For Calcs', 'Normalized EBITDA',
                                                            'Total Unusual Items', 'Total Unusual Items Excluding Goodwill',
                                                            'Net Income From Continuing Operation Net Minority Interest',
                                                            'Reconciled Depreciation', 'Reconciled Cost Of Revenue'
                                                            ],
                                                                axis=1, errors='ignore').iterrows()
                }
        except Exception as e:
            print(f"Exception while processing Income Statement for {ticker}: {e}")


    ########################################################################################################
    #                                             Balance Sheet                                            #
    #['Treasury Shares Number', 'Ordinary Shares Number', 'Share Issued', 'Net Debt', 'Total Debt', 'Tangible Book Value', 'Invested Capital', 'Working Capital', 'Net Tangible Assets', 'Capital Lease Obligations', 'Common Stock Equity', 'Total Capitalization', 'Total Equity Gross Minority Interest', 'Minority Interest', 'Stockholders Equity', 'Gains Losses Not Affecting Retained Earnings', 'Treasury Stock', 'Capital Stock', 'Common Stock', 'Total Liabilities Net Minority Interest', 'Total Non Current Liabilities Net Minority Interest', 'Other Non Current Liabilities', 'Employee Benefits', 'Non Current Pension And Other Postretirement Benefit Plans', 'Non Current Deferred Liabilities', 'Non Current Deferred Taxes Liabilities', 'Long Term Debt And Capital Lease Obligation', 'Long Term Capital Lease Obligation', 'Long Term Debt', 'Long Term Provisions', 'Current Liabilities', 'Other Current Liabilities', 'Current Deferred Liabilities', 'Current Deferred Revenue', 'Current Debt And Capital Lease Obligation', 'Current Capital Lease Obligation', 'Current Debt', 'Other Current Borrowings', 'Line Of Credit', 'Commercial Paper', 'Pensionand Other Post Retirement Benefit Plans Current', 'Current Provisions', 'Payables And Accrued Expenses', 'Current Accrued Expenses', 'Interest Payable', 'Payables', 'Other Payable', 'Total Tax Payable', 'Income Tax Payable', 'Accounts Payable', 'Total Assets', 'Total Non Current Assets', 'Other Non Current Assets', 'Defined Pension Benefit', 'Non Current Deferred Assets', 'Non Current Deferred Taxes Assets', 'Non Current Note Receivables', 'Non Current Accounts Receivable', 'Investments And Advances', 'Other Investments', 'Investmentin Financial Assets', 'Held To Maturity Securities', 'Available For Sale Securities', 'Long Term Equity Investment', 'Investmentsin Associatesat Cost', 'Goodwill And Other Intangible Assets', 'Other Intangible Assets', 'Goodwill', 'Net PPE', 'Accumulated Depreciation', 'Gross PPE', 'Construction In Progress', 'Other Properties', 'Machinery Furniture Equipment', 'Buildings And Improvements', 'Land And Improvements', 'Properties', 'Current Assets', 'Other Current Assets', 'Hedging Assets Current', 'Prepaid Assets', 'Inventory', 'Finished Goods', 'Work In Process', 'Raw Materials', 'Receivables', 'Other Receivables', 'Taxes Receivable', 'Accounts Receivable', 'Allowance For Doubtful Accounts Receivable', 'Gross Accounts Receivable', 'Cash Cash Equivalents And Short Term Investments', 'Other Short Term Investments', 'Cash And Cash Equivalents', 'Cash Equivalents', 'Cash Financial']
    ########################################################################################################
        try:
            if not stock.balance_sheet.empty:
                balance_sheets[ticker] = {
                    datetime.strftime(date, "%Y-%m-%d"): data.to_dict()
                    for date, data in stock.balance_sheet.T.drop(['Treasury Shares Number', 'Total Equity Gross Minority Interest', 'Minority Interest',
                                                                'Total Non Current Liabilities Net Minority Interest', 'Other Non Current Liabilities',
                                                                'Employee Benefits', 'Non Current Pension And Other Postretirement Benefit Plans',
                                                                'Non Current Deferred Liabilities', 'Non Current Deferred Taxes Liabilities',
                                                                'Net PPE', 'Accumulated Depreciation', 'Gross PPE', 'Construction In Progress',
                                                                'Other Properties', 'Machinery Furniture Equipment', 'Buildings And Improvements',
                                                                'Land And Improvements', 'Properties'
                                                                ],
                                                                    axis=1, errors='ignore').iterrows()
                }
        except Exception as e:
            print(f"Exception while processing balance sheet for {ticker}: {e}")


    ########################################################################################################
    #                                               Cashflows                                              #
    # ['Free Cash Flow', 'Repurchase Of Capital Stock', 'Repayment Of Debt', 'Issuance Of Debt', 'Capital Expenditure', 'End Cash Position', 'Other Cash Adjustment Outside Changein Cash', 'Beginning Cash Position', 'Effect Of Exchange Rate Changes', 'Changes In Cash', 'Financing Cash Flow', 'Net Other Financing Charges', 'Cash Dividends Paid', 'Common Stock Dividend Paid', 'Net Common Stock Issuance', 'Common Stock Payments', 'Net Issuance Payments Of Debt', 'Net Short Term Debt Issuance', 'Net Long Term Debt Issuance', 'Long Term Debt Payments', 'Long Term Debt Issuance', 'Investing Cash Flow', 'Net Other Investing Changes', 'Net Investment Purchase And Sale', 'Net Business Purchase And Sale', 'Sale Of Business', 'Purchase Of Business', 'Net Intangibles Purchase And Sale', 'Purchase Of Intangibles', 'Capital Expenditure Reported', 'Operating Cash Flow', 'Taxes Refund Paid', 'Interest Received Cfo', 'Interest Paid Cfo', 'Dividend Received Cfo', 'Change In Working Capital', 'Change In Other Current Assets', 'Change In Accrued Expense', 'Change In Payable', 'Change In Prepaid Assets', 'Change In Inventory', 'Change In Receivables', 'Other Non Cash Items', 'Stock Based Compensation', 'Deferred Tax', 'Depreciation And Amortization', 'Amortization Cash Flow', 'Depreciation', 'Gain Loss On Investment Securities', 'Gain Loss On Sale Of Business', 'Net Income From Continuing Operations']
    ########################################################################################################
        try:
            if not stock.cashflow.empty:
                cash_flows[ticker] = {
                    datetime.strftime(date, "%Y-%m-%d"): data.to_dict()
                    for date, data in stock.cashflow.T.drop(['Repurchase Of Capital Stock', 'Repayment Of Debt','Other Cash Adjustment Outside Changein Cash',
                                                            'Beginning Cash Position', 'Effect Of Exchange Rate Changes','Net Issuance Payments Of Debt',
                                                            'Gain Loss On Investment Securities', 'Gain Loss On Sale Of Business', 'Sale Of Business',
                                                            'Purchase Of Business', 'Net Intangibles Purchase And Sale', 'Purchase Of Intangibles', 'Capital Expenditure Reported'
                                                            ],
                                                                axis=1, errors='ignore').iterrows()
                }
        except Exception as e:
            print(f"Exception while processing cash flows for {ticker}: {e}")
    except Exception as e:
        print(f"Exception for stock {ticker}: {e}")


# Income Statement
if bool(income_statements):
    with open("flaskblog/processed_data/income_statements.json", "w") as income_file:
        json.dump(income_statements, income_file, indent=4)
else:
    send_message_to_bot(TOKEN, CHAT_ID, message="ERROR - Income Statement dict is empty!")
is_len = len(income_statements.keys())
del income_statements

# Balance Sheet
if bool(balance_sheets):
    with open("flaskblog/processed_data/balance_sheets.json", "w") as balance_file:
        json.dump(balance_sheets, balance_file, indent=4)
else:
    send_message_to_bot(TOKEN, CHAT_ID, message="ERROR - Balance Sheet dict is empty!")
bs_len = len(balance_sheets.keys())
del balance_sheets

# Cashflows
if bool(cash_flows):
    with open("flaskblog/processed_data/cash_flows.json", "w") as cashflow_file:
        json.dump(cash_flows, cashflow_file, indent=4)
else:
    send_message_to_bot(TOKEN, CHAT_ID, message="ERROR - Cashflows dict is empty!")
cf_len = len(cash_flows.keys())
del cash_flows



send_message_to_bot(TOKEN, CHAT_ID, message=f"{datetime.today().strftime('%Y-%m-%d')} - Extraction Financials, Balance Sheet and Cashlows successfull: \n - Income Statement: {is_len} \n - Balance Sheet: {bs_len} \n - Cashflows: {cf_len}")





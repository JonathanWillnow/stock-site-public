
import pandas as pd
import numpy as np
import time
import random
from flaskblog.dart_api.utils import get_data_daily
from flaskblog.ideafactory.utils import get_finanzennet_data, calculate_BAQS
from datetime import datetime
import os
import sqlite3

debug = 0
if debug:
    print("debug run!")
    if os.name != "nt":
        conn = sqlite3.connect('/home/ubuntu/deployed_app/stock-site/flaskblog/site.db')
        c = conn.cursor()
    else: 
        conn = sqlite3.connect('flaskblog/site.db')
        c = conn.cursor()

    query = pd.read_sql_query ('''SELECT * FROM Stockscreener''', conn)
    df_all = pd.DataFrame(query)
    df_all = df_all[:10]
else:
    if os.name != "nt":
        conn = sqlite3.connect('/home/ubuntu/deployed_app/stock-site/flaskblog/site.db')
        c = conn.cursor()
    else: 
        conn = sqlite3.connect('flaskblog/site.db')
        c = conn.cursor()
    query = pd.read_sql_query ('''SELECT * FROM Stockscreener''', conn)
    df_all = pd.DataFrame(query)
conn.close()


 


baqs_lookup = pd.read_csv("flaskblog/processed_data/baqs.csv")
baqs_df = pd.DataFrame({})
print("Stocks are undergoing update")
benchmarkSP500 = get_data_daily("EUNL.DE", time_months=24, interval="1wk").adj_close.fillna(method="ffill")["EUNL.DE"].values
twoYearSPY = round((((benchmarkSP500[-1] - benchmarkSP500[0]) / benchmarkSP500[0]) * 100), 2)
print("Benchmark MSCIWorld is", twoYearSPY, "%")
print("Total number of stocks to screen: ", len(df_all))

df_metric = pd.read_pickle("flaskblog/processed_data/yf_data.pkl")
print(df_metric.columns)
for i in range(len(df_all)): 
    
    # if df_all.loc[i, "ticker"] != "AAPL":
    #     continue
    time.sleep(random.uniform(0.01,0.02))
    print("######", i, df_all.loc[i, "name"], "-", df_all.loc[i, "ticker"])
    try:
        df_metric_tmp = df_metric[df_metric.Ticker == df_all.loc[i, "ticker"]][["Forward P/E", "Trailing P/E", "PEG Ratio (5 yr expected)"]]
        if df_metric_tmp.empty:
            df_metric_tmp = df_metric[df_metric.name == df_all.loc[i, "name"]][["Forward P/E", "Trailing P/E", "PEG Ratio (5 yr expected)"]]
        if df_metric_tmp.empty:
            continue
        df_metric_tmp.reset_index(drop=True, inplace = True)
        fin_name = None
        fin_name = get_finanzennet_data(df_all.loc[i, "name"].replace(",",".").replace("LTD", "").replace(" Corp", "").replace("(ADRs)", "").replace(" AG", "").replace(" SE", "").replace(" LTD","").replace(" S.A.", "").replace(" inc", "").replace(" Inc", "").replace(".", "").rstrip(),"Umsatzerlöse", path = "bilanz_guv", five_year_growth = True, finname=True)
        time.sleep(random.uniform(0.01,0.1))
        five_y_u  = get_finanzennet_data(fin_name,"Umsatzerlöse", path = "bilanz_guv", five_year_growth = True) or 0
        if debug:
            print("five_y_u: ",  five_y_u)
        #time.sleep(random.uniform(0.05,0.2))
        five_y_o  = get_finanzennet_data(fin_name,"Operatives Ergebnis", path = "bilanz_guv", five_year_growth = True) or 0
        time.sleep(random.uniform(0.05,0.1))
        five_y_g  = get_finanzennet_data(fin_name, "Ergebnis nach Steuer", path = "bilanz_guv", five_year_growth = True) or 0
        if debug:
            print("five_y_g: ",  five_y_g)
        five_y_kgv = get_finanzennet_data(fin_name, "KGV (Jahresendkurs, Gewinn unverwässert)", path = "bilanz_guv", five_year_avg = True) or 99
        if debug:
            print("five_y_kgv: ",  five_y_kgv)
        time.sleep(random.uniform(0.01,0.1))
        div_growth = get_finanzennet_data(fin_name, "Dividende je Aktie", path = "bilanz_guv", five_year_growth = True)
        if debug:
            print("div_growth: ",  div_growth)

        #time.sleep(random.uniform(0.05,0.2))
        
        fundamental_df = get_finanzennet_data(fin_name, "langfristiges Wachstum", path = "fundamentalanalyse", five_year_growth = True)
        # time.sleep(random.uniform(0.01,0.1))
        longterm_growth = fundamental_df[fundamental_df.metric == "langfristiges Wachstum"].mvalue.reset_index(drop=True)[0] or 0
        MarketCap = fundamental_df[fundamental_df.metric == "Markt Kapitalisierung in Mrd. $"].mvalue.reset_index(drop=True)[0]
        DivRendite = fundamental_df[fundamental_df.metric == "Dividenden Rendite"].mvalue.reset_index(drop=True)[0]

        # Umsatz und Gewinn vorm Vorjahr erstmal rausgenommen
        EKQuote_v = get_finanzennet_data(fin_name, "Eigenkapitalquote in %", path = "bilanz_guv", last_year = True)
        time.sleep(random.uniform(0.1,0.1))
        Umsatz_v = get_finanzennet_data(fin_name, "Umsatzerlöse", path = "bilanz_guv", last_year = True)
       # time.sleep(random.uniform(0.05,0.2))
        
        Gewinn_v = get_finanzennet_data(fin_name, "Ergebnis nach Steuer", path = "bilanz_guv", last_year = True)
        # time.sleep(random.uniform(0.1,0.1))
        Ausschüttung_v = get_finanzennet_data(fin_name, "Gesamtdividendenausschüttung in Mio.", path = "bilanz_guv", last_year = True)
        Payout = round((Ausschüttung_v / Gewinn_v)*100,2)
        
    except Exception as e:
        if debug:
            print(e, "Exception while screening for stock", df_all.loc[i, "ticker"], "- continue with next")
        print(e, "Exception while screening for stock", df_all.loc[i, "ticker"], "- continue with next")
        continue
    try:
        peg_tmp = df_metric_tmp["Forward P/E"][0] / longterm_growth
        peg = peg_tmp or df_metric_tmp["PEG Ratio (5 yr expected)"][0]
    except:
        peg = np.nan
        print(peg, "peg calculation failed")
    try:
        # TODO: Case unternehmen weniger als 2 jahre an börse
        performance2y = get_data_daily(df_all.loc[i, "ticker"], time_months=24, interval="1wk").adj_close.fillna(method="ffill")[df_all.loc[i, "ticker"]].values
        twoYearP= round(((performance2y[-1] - performance2y[0]) / performance2y[0]) * 100,2)
        print("Performance two years;", twoYearP)
        if twoYearP >= twoYearSPY:  
            five_y_per_score = 2
        elif twoYearP <= 0.0:
            five_y_per_score = 0
        else:
            five_y_per_score = 1

        
        baqs = calculate_BAQS(df_metric_tmp, five_y_per_score, Umsatz_v, Gewinn_v, five_y_u, five_y_g, five_y_kgv, longterm_growth, EKQuote_v, DivRendite, Payout, peg)
        print(baqs)
    except Exception as e:
        if debug:
            print(e)
        continue
    try:
        delta_baqs = int(baqs - (baqs_lookup[baqs_lookup.Ticker == df_all.loc[i, "ticker"]].BAQS))
    except:
        delta_baqs = 0
    baqs_df = pd.concat([baqs_df, pd.DataFrame({"Ticker":df_all.loc[i, "ticker"],
                                                "name":df_all.loc[i, "name"],
                                                "five_y_u":five_y_u,
                                                "five_y_o":five_y_o,
                                                "five_y_g":five_y_g,
                                                "five_y_kgv":five_y_kgv,
                                                "DivRendite":float(DivRendite),
                                                "Payout":Payout,
                                                "div_growth":div_growth,
                                                "Umsatz_v":Umsatz_v,
                                                "Gewinn_v":Gewinn_v,
                                                "Lang. Wachstum":float(longterm_growth),
                                                "2y_performance":round(twoYearP,2),
                                                "EKQuote_v":EKQuote_v,
                                                "MarketCapMrd":MarketCap.astype(float),
                                                "BAQS":baqs,
                                                "deltaBAQS":delta_baqs,
                                                "PEG":round(peg,2),
                                                "date":datetime.today().strftime('%Y-%m-%d')}, index = [0])])

baqs_df.drop_duplicates(subset = ["Ticker","name"], inplace = True)
if debug:
    baqs_df.reset_index(drop=True).to_csv("flaskblog/processed_data/baqs_debug.csv")
else:
    baqs_df.reset_index(drop=True).to_csv("flaskblog/processed_data/baqs.csv")
time.sleep(10)
# Save top twenty to csv
df_ba = pd.read_csv("flaskblog/processed_data/baqs.csv", index_col = False)
df_ba = df_ba.loc[:, ~df_ba.columns.str.contains('^Unnamed')]
df_metric_tmp = pd.read_pickle("flaskblog/processed_data/yf_data.pkl")
df = df_metric_tmp.merge(df_ba, left_on=['Ticker','name'], right_on=['Ticker','name'])
df = df[df["Market Cap (intraday)"] > 2500]
df = df.reset_index(drop=True).sort_values(by="BAQS", ascending = False) 
top20df = df[["date", "name","Ticker","BAQS","Trailing P/E","Lang. Wachstum","PEG", "ISIN"]][:20]
top20df.set_index("date").to_csv('flaskblog/processed_data/baqs_hist.csv', mode='a', header=False)


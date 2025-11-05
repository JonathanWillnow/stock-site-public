import pandas as pd
import numpy as np
import pandas_datareader.data as web
from flask import flash
import requests
import time
from bs4 import BeautifulSoup



# def get_weights_ken_french(region):
#     """
#     Function to obtain the historic 5 Fama French Factors from the official webiste.
#     These will then be used for the weighting od the factors to build the final score.
#     Inputs:
#         - None

#     Returns:
#         - pd.DataFrame with the historic average monthly performance of the factors over the market return.

#     """

#     START_DATE = "2000-05-01"
#     END_DATE = "25-02-22"
#     if region == "EU":
#         ff_dict = web.DataReader(
#             "Europe_5_Factors", "famafrench", start=START_DATE, end=END_DATE
#         )  # default is monthly  #ff_dict.keys()  #print(ff_dict["DESCR"])
#     elif region == "US":
#         ff_dict = web.DataReader(
#             "F-F_Research_Data_5_Factors_2x3", "famafrench", start=START_DATE, end=END_DATE
#         )  # default is monthly  #ff_dict.keys()  #print(ff_dict["DESCR"])
#     elif region == "JP":
#         ff_dict = web.DataReader(
#             "Japan_5_Factors", "famafrench", start=START_DATE, end=END_DATE
#         )  # default is monthly  #ff_dict.keys()  #print(ff_dict["DESCR"])
#     elif region == "APexJP":
#         ff_dict = web.DataReader(
#             "Asia_Pacific_ex_Japan_5_Factors", "famafrench", start=START_DATE, end=END_DATE
#         )  # default is monthly  #ff_dict.keys()  #print(ff_dict["DESCR"])
#     factor_df = ff_dict[0]  # monthly factors. 1 for annual
#     factor_df.rename(
#         columns={
#             "Mkt-RF": "mkt_rf",
#             "SMB": "smb",
#             "HML": "hml",
#             "RMW": "rmw",
#             "CMA": "cma",
#             "RF": "rf",
#         },
#         inplace=True,
#     )
#     factor_df["mkt"] = factor_df.mkt_rf + factor_df.rf
#     factor_df = factor_df.apply(pd.to_numeric, errors="coerce").div(100)
#     # meandf = factor_df[["smb", "hml", "rmw", "cma"]].mean()*100
#     adjust_weights = factor_df[["smb", "hml", "rmw", "cma"]].mean() * 100
#     return adjust_weights.values


# def calculate_FamaFrench_score(rv_data, FFA_min, Industry,  PB_min, Rev_growth, OpInc_growth, region):
#     """
   
#     """
#     rv_data.replace([np.inf, -np.inf], np.nan, inplace = True)
#     if Industry == "All":
#         rv_dataframe = rv_data[(rv_data["\u2300FFA"] >= FFA_min) & (rv_data["P/B"] >= PB_min) & (rv_data["\u0394Rev"] >= Rev_growth) & (rv_data["\u0394OpInc"] >= OpInc_growth)].dropna(subset = ["Industry","Name"])
#     else:
#         rv_dataframe = rv_data[(rv_data["\u2300FFA"] >= FFA_min) & (rv_data["P/B"] >= PB_min) & (rv_data["Industry"] == Industry) & (rv_data["\u0394Rev"] >= Rev_growth) & (rv_data["\u0394OpInc"] >= OpInc_growth)].dropna(subset = ["Industry","Name"])

 
#     FF_metrics = {
#         "marketCap": "MC per",
#         "priceToBook": "PB per",
#         "FF_Quality_mean": "FFQ(i) per",
#         "FF_Assets_Growth_mean": "act. FFA per",
#     }

#     ff_weights = get_weights_ken_french(region)
#     for row in rv_dataframe.index:
#         value_percentiles = []
#         for i, metric in enumerate(FF_metrics.keys()):
#             value_percentiles.append(
#                 rv_dataframe.loc[row, FF_metrics[metric]] * ff_weights[i]
#             )
#         rv_dataframe.loc[row, "FFScore"] = sum(value_percentiles) / sum(ff_weights)

#     rv_dataframe.sort_values(by="FFScore", inplace=True)
#     rv_dataframe.reset_index(drop=True, inplace=True)
#     for metric in ['\u0394Rev',"\u0394GrossP","\u0394OpInc","\u0394FFQ" ]:
#         rv_dataframe[metric] = rv_dataframe[metric].astype(str) + '%'
#     return rv_dataframe[["Name", "Ticker", "Industry", "FFScore", "MC per","PB per", "\u2300FFA", "FFQ","\u2300FFQ", "\u0394FFQ",
#      "P/E TTM", "P/S TTM"]]#"\u0394Rev", "\u0394OpInc", "\u0394GrossP"]]




# def HGI_score(rv_data, add_metric_1, thresh_1):
#     """
#     Consists of:
#     1. EV/Sales	≤ 8	> 8 und ≤ 10	> 10 und ≤ 12
#     2. Gross Margin (TTM)	≥ 75%	< 75% und ≥ 65%	< 65% und ≥ 50%
#     3. Rule of 40 (TTM)	≥ 50%	< 50% und ≥ 45%	< 45% und ≥ 40%
#     4. Umsatzwachstum (TTM)	≥ 40%	< 40% und ≥ 30%	< 30% und ≥ 20%
#     5. Verschuldungsgrad	≤ 0,5	> 0,5 und ≤ 1	> 1 und ≤ 1,5
#     6. PEG (TTM)
#     """
#     rv_data["Rule of 40"] = rv_data["\u0394Rev"] + rv_data["PMargin\u0025"]
#     rv_data.replace([np.inf, -np.inf], np.nan, inplace = True)
#     if add_metric_1 != '-':
#         hgi_df = rv_data[rv_data[add_metric_1] >= thresh_1].dropna(subset = ["Industry","EV/RV","GMargin \u0025", "Rule of 40", "\u0394Rev","D/Equity"])
#     else:
#         hgi_df = rv_data.dropna(subset = ["Industry","EV/RV","GMargin \u0025", "Rule of 40", "\u0394Rev","D/Equity"])
#     hgi_df = hgi_df[(hgi_df["\u0394Rev"] >= 10) & (hgi_df["MC"] >= 3*1e6) & (hgi_df["GMargin \u0025"] <= 100)]
#     hgi_df = hgi_df[~hgi_df["Industry"].isin(["Biotechnology","Iron/Steel","Raw Materials","Oil/Gas","Wood/Paper", "Financial Services"])]
    
#     hgi_df["HGI Score"] = 0

#     for row in hgi_df.index:
#         if hgi_df.loc[row,"EV/RV"] <= 8:
#             hgi_df.loc[row,"HGI Score"] += 3
#         elif 8< hgi_df.loc[row,"EV/RV"] <=10:
#             hgi_df.loc[row, "HGI Score"] += 2
#         elif 10< hgi_df.loc[row,"EV/RV"] <=12:
#             hgi_df.loc[row, "HGI Score"] += 1
#         else:
#             pass
#         if hgi_df.loc[row,"GMargin \u0025"] >= 75:
#             hgi_df.loc[row,"HGI Score"] += 3
#         elif 65<= hgi_df.loc[row,"GMargin \u0025"] < 75:
#             hgi_df.loc[row, "HGI Score"] += 2
#         elif 50<= hgi_df.loc[row,"GMargin \u0025"] < 65:
#             hgi_df.loc[row, "HGI Score"] += 1
#         else:
#             pass
#         if hgi_df.loc[row,"Rule of 40"] >= 50:
#             hgi_df.loc[row,"HGI Score"] += 3
#         elif 45<= hgi_df.loc[row,"Rule of 40"] < 50:
#             hgi_df.loc[row, "HGI Score"] += 2
#         elif 45<= hgi_df.loc[row,"Rule of 40"] < 40:
#             hgi_df.loc[row, "HGI Score"] += 1
#         else:
#             pass
#         if hgi_df.loc[row,"\u0394Rev"] >= 40:
#             hgi_df.loc[row,"HGI Score"] += 3
#         elif 40<= hgi_df.loc[row,"\u0394Rev"] < 30:
#             hgi_df.loc[row, "HGI Score"] += 2
#         elif 30<= hgi_df.loc[row,"\u0394Rev"] < 20:
#             hgi_df.loc[row, "HGI Score"] += 1
#         else:
#             pass
#         if hgi_df.loc[row,"D/Equity"] <=0.5:
#             hgi_df.loc[row,"HGI Score"] += 3
#         elif 0.5< hgi_df.loc[row,"D/Equity"] < 1:
#             hgi_df.loc[row, "HGI Score"] += 2
#         elif 1<= hgi_df.loc[row,"D/Equity"] < 1.5:
#             hgi_df.loc[row, "HGI Score"] += 1
#         else:
#             pass
#         if 0 < hgi_df.loc[row,"PEG"] <1 :
#             hgi_df.loc[row,"HGI Score"] += 3
#         elif 1<= hgi_df.loc[row,"PEG"] <2:
#             hgi_df.loc[row, "HGI Score"] += 2
#         elif 2<= hgi_df.loc[row,"PEG"] < 4:
#             hgi_df.loc[row, "HGI Score"] += 1
#         else:
#             pass

#     hgi_df.replace(np.nan, "", inplace = True)
#     hgi_df.sort_values(by="HGI Score", inplace=True, ascending= False)
#     hgi_df.reset_index(drop=True, inplace=True)
#     for metric in ["GMargin \u0025", "\u0394Rev","PMargin\u0025",'ROE\u0025','ROA\u0025', 'CROIC\u0025']:
#         hgi_df[metric] = hgi_df[metric].astype(str) + '%'
#     if add_metric_1 != '-':
#         return round(hgi_df[["Name", "Ticker", "HGI Score", "Industry",  "EV/RV","GMargin \u0025", "Rule of 40", "\u0394Rev","D/Equity", "PMargin\u0025", "PEG", add_metric_1 ]], 2)
#     return round(hgi_df[["Name", "Ticker", "HGI Score", "Industry",  "EV/RV","GMargin \u0025", "Rule of 40", "\u0394Rev","D/Equity", "PMargin\u0025", "PEG" ]], 2)



# def Free_score(rv_data, val_dict, industry):
#     """
   
#     """
#     rv_data["Rule of 40"] = rv_data["\u0394Rev"] + rv_data["PMargin\u0025"]
#     #rv_data.replace([np.inf, -np.inf], np.nan, inplace = True)
#     if not industry == "All":
#         rv_data = rv_data[rv_data.Industry == industry]
#     cust_cols = []
#     for m in range(len(val_dict)):
#         #print(m)
#         if val_dict[m]["metric"] == "-":
#             continue
#         if val_dict[m]["metric"] not in ["EV", "MC"]:
#             try:
#                 if (val_dict[m]["t"] == None) & (val_dict[m]["l"] == None):
#                     rv_data = rv_data[(-99999 <= rv_data[val_dict[m]["metric"]]) &  (rv_data[val_dict[m]["metric"]]<= 99999)]
#                     continue
#                 elif val_dict[m]["t"] == None:
#                     rv_data = rv_data[(-99999 <= rv_data[val_dict[m]["metric"]]) &  (rv_data[val_dict[m]["metric"]]<= val_dict[m]["l"])]
#                 elif val_dict[m]["l"] == None:
#                     rv_data = rv_data[(val_dict[m]["t"] <= rv_data[val_dict[m]["metric"]]) &  (rv_data[val_dict[m]["metric"]]<= 99999)]
#                 else:
#                     rv_data = rv_data[(val_dict[m]["t"] <= rv_data[val_dict[m]["metric"]]) &  (rv_data[val_dict[m]["metric"]]<= val_dict[m]["l"])]
#             # I discovered some metics that were saved as str?! I dont know why, but this should fix this for now.
#             except TypeError:
#                 rv_data[val_dict[m]["metric"]] = pd.to_numeric(rv_data[val_dict[m]["metric"]], errors='coerce')
#                 if (val_dict[m]["t"] == None) & (val_dict[m]["l"] == None):
#                     rv_data = rv_data[(-99999 <= rv_data[val_dict[m]["metric"]]) &  (rv_data[val_dict[m]["metric"]]<= 99999)]
#                     continue
#                 elif val_dict[m]["t"] == None:
#                     rv_data = rv_data[(-99999 <= rv_data[val_dict[m]["metric"]]) &  (rv_data[val_dict[m]["metric"]]<= val_dict[m]["l"])]
#                 elif val_dict[m]["l"] == None:
#                     rv_data = rv_data[(val_dict[m]["t"] <= rv_data[val_dict[m]["metric"]]) &  (rv_data[val_dict[m]["metric"]]<= 99999)]
#                 else:
#                     rv_data = rv_data[(val_dict[m]["t"] <= rv_data[val_dict[m]["metric"]]) &  (rv_data[val_dict[m]["metric"]]<= val_dict[m]["l"])]
#             # KeyError might occur when we want to search worldwide for metrics like EPS / EPS FWD
#             except KeyError:
#                 error_metric = [val_dict[m]["metric"]][0]
#                 flash(f"Error for {error_metric}: This metric is not suported for worldwide search since currencies are reported differently.", "warning")
#                 continue

#         else:
#             if (val_dict[m]["t"] == None) & (val_dict[m]["l"] == None):
#                 rv_data = rv_data[(-np.inf <= rv_data[val_dict[m]["metric"]]) &  (rv_data[val_dict[m]["metric"]]<= np.inf)]
#                 continue
#             elif val_dict[m]["t"] == None:
#                 rv_data = rv_data[(-np.inf <= rv_data[val_dict[m]["metric"]]) &  (rv_data[val_dict[m]["metric"]]<= val_dict[m]["l"])]
#             elif val_dict[m]["l"] == None:
#                 rv_data = rv_data[(val_dict[m]["t"] <= rv_data[val_dict[m]["metric"]]) &  (rv_data[val_dict[m]["metric"]]<= np.inf)]
#             else:
#                 rv_data = rv_data[(val_dict[m]["t"] <= rv_data[val_dict[m]["metric"]]) &  (rv_data[val_dict[m]["metric"]]<= val_dict[m]["l"])]
#         cust_cols.append(val_dict[m]["metric"])
#     # else:
#     #     hgi_df = rv_data.dropna(subset = ["Industry","EV/RV","GMargin \u0025", "Rule of 40", "\u0394Rev","D/Equity"])
#     # hgi_df = hgi_df[(hgi_df["\u0394Rev"] >= 10) & (hgi_df["MC"] >= 3*1e6) & (hgi_df["GMargin \u0025"] <= 100)]
#     # hgi_df = hgi_df[~hgi_df["Industry"].isin(["Biotechnology","Iron/Steel","Raw Materials","Oil/Gas","Wood/Paper", "Financial Services"])]
#     # Biotechnologie, Finanzen, Rohstoffe und Ölindustrie
    
#     columns = ["Name", "Ticker"] + cust_cols

#     # for _ in columns[2:]:
#     #     rv_data[_] = rv_data[_].apply(lambda x: round(x, 2))

#     # hgi_df.replace(np.nan, "", inplace = True)
#     # hgi_df.sort_values(by="HGI Score", inplace=True, ascending= False)
#     # hgi_df.reset_index(drop=True, inplace=True)
#     for metric in ["GMargin \u0025", "\u0394Rev","PMargin\u0025",'ROE\u0025','ROA\u0025', 'CROIC\u0025',"Div\u0025","5y\u2300  Div\u0025","Payout\u0025", "\u0394Rev","\u0394OpInc", "\u0394GrossP","Shares Out\u0025","Insider \u0025" ]:
#         rv_data[metric] = rv_data[metric].astype(str) + '%'
#     try:
#         return rv_data[columns].sort_values(by= cust_cols[0])
#     except IndexError:
#         flash("No metrics selected for the calculation!", "warning")


headers = [{'User-Agent': "Mozilla/5.0 (Linux; Android 11; SAMSUNG SM-G973U) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/14.2 Chrome/87.0.4280.141 Mobile Safari/537.36", 
            "referer":"https://www.google.com", "Accept-Language": "de"
},
        #    {'User-Agent':"Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36", "referer":"google.com"},
        #    {"User-Agent":"Mozilla/5.0 (Windows NT 10.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/113.0.0.0 Safari/537.36", "referer":"google.com"}
        ]
import random

def get_finanzennet_data(stock, metric, five_year_avg = False, five_year_growth = False, path = "bilanz_guv", last_year = False, finname = False):

    URL = f"https://www.finanzen.net/{path}/{stock}"
    page = requests.get(URL, headers = random.choice(headers))
    soup = BeautifulSoup(page.content, "html.parser")

    def extract_fundamentalanalyse(soup):
        mapping = {0:"metric", 1:"mvalue", 2:"explaination", 3:"comment"}
        df = pd.DataFrame({})
        entries = soup.find("table", {"class": "table table--headline-first-col table--col-2-text-align-right"})
        rows = entries.find_all('tr', class_='table__tr')
        for r in rows:
            dfdict = {}
            td = r.find_all('td', class_='table__td')
            for t, count in zip(td, range(4)):
                if not count == 1:
                    dfdict[mapping[count]] = t.text
                else: #if the text ist our metric and has to be converted to float
                    try:
                        dfdict[mapping[count]] = float(t.text.replace(",",".").replace("+","").replace("%",""))
                    except:
                        dfdict[mapping[count]] = np.nan
            df = pd.concat([df, pd.DataFrame(dfdict, index = [0])])
        return(df.reset_index(drop=True))


    def extract_bilanz(soup):
        entries = soup.find_all("tr", {"class": "table__tr"})
        for e in entries:
            location = e.find("label", {"class": "checkbox__label"})
        
            if location != None and metric in location:
                res = e
                break
        kgv_ye_ls = []
        for e in res:
            kgv_ye_ls.append(e.text)
        assert kgv_ye_ls[0] == metric
        kgv_ye_ls = kgv_ye_ls[1:]
        kgv_ye_ls= [item.replace('.', '').replace(',', '.').replace('< 0 *', "NaN").replace('> 0 *', "NaN") for item in kgv_ye_ls]
        for i in range(10):
            try:
                kgv_ye_ls = [float(i) for i in kgv_ye_ls]
                break
            except:
                kgv_ye_ls.remove('-')
        # check if ls is empty --> all entries were "-"
        if len(kgv_ye_ls) == 0: return np.inf


        if five_year_avg:      
            if finname: return round(sum(kgv_ye_ls[:5]) / len(kgv_ye_ls[:5]), 2), stock
            return round(sum(kgv_ye_ls[:5]) / len(kgv_ye_ls[:5]), 2)

        #despite the nme we also take the avg but depending on rules
        
        elif five_year_growth:
            kgv_ye_ls = kgv_ye_ls[:5]
            years = 5
 

            # special cases
            if (stock == "cisco") and (metric == "Ergebnis nach Steuer"):
                #print("Special case for", stock)
                kgv_ye_ls = kgv_ye_ls[-4:]
                years = 4

            # loop over the numbers and ignore numbers <= 0
            for i in range(len(kgv_ye_ls)):
                if kgv_ye_ls[i]<= 0:
                    years -= 1
                    continue
                    
                # pct = (aktuellste Zahl - t-5 *100) / (t-5)
                pct = ((kgv_ye_ls[i] - kgv_ye_ls[-1]) * 100 / kgv_ye_ls[-1]) if kgv_ye_ls[-1] >= 0 else np.nan
                # return as soon as positive entry
                if finname:
                    return(round(pct/years,2), stock)
                return(round(pct/years,2))
        elif last_year:
            if finname:
                return round(kgv_ye_ls[0],2), stock
            return round(kgv_ye_ls[0],2)
        else:
            if finname:
                return round(kgv_ye_ls[0],2), stock
            return round(kgv_ye_ls[0],2)

    try:
        if path == "bilanz_guv": 
            res = extract_bilanz(soup)
            if finname:
                return stock
            return res
        else: 
            return extract_fundamentalanalyse(soup)
    except Exception as e:
        tables = soup.find_all("table", attrs={"class": "table"})
        finname = None
        for r in tables:
            urls = r.find_all('a', href=True)
            for u in urls:
                if 'href="/aktien' in str(u):
                    fin = str(u).split('"')[1][8:-6]
                    break
        if not fin:
            raise Exception('Could not find match for extracting values from FinanzenNet')
        #print("found correcet name for finanzen.net:", fin)
        return fin
        # time.sleep(random.uniform(0.1,0.3))
        # URL = f"https://www.finanzen.net/{path}/{fin}"
        # page = requests.get(URL, headers = random.choice(headers))
        # soup = BeautifulSoup(page.content, "html.parser")
        # if path == "bilanz_guv": return extract_bilanz(soup)
        # else: return extract_fundamentalanalyse(soup)
            
          
       
def calculate_BAQS(df, five_y_per_score, Umsatz_v, Gewinn_v, five_y_u, five_y_g, five_y_kgv, longterm_growth, EKQuote_v, DivRendite, Payout, PEG_r):
    baqs = five_y_per_score
    if Umsatz_v > 0:
        baqs +=1
    if Gewinn_v > 0:
        baqs +=1
    if five_y_u > 10:
        baqs +=1
    if five_y_g > 10:
        baqs +=1
    if five_y_kgv < 20:
        baqs +=1
    if df["Trailing P/E"][0] < 20:
            baqs +=1
    if longterm_growth > 10: 
        baqs +=1
    if 0 < PEG_r < 1.2:
        baqs +=1
    if EKQuote_v > 40: #EKQ ge 40% 40/100 -> 40/(40+60) -> EK / (EK+D) -> 60/40 -> 1.5
        baqs +=1
    if not DivRendite:
        baqs +=1
    elif (Payout < 50 and DivRendite < 5):
        baqs +=1

    return baqs





        


from flask import render_template, request, Blueprint, make_response, send_from_directory, current_app, abort, redirect
import json
import pandas as pd
import numpy as np
from datetime import datetime
import time
from flask_login import login_required
from functools import lru_cache


main = Blueprint('main', __name__)

# Cached data loading functions
@lru_cache(maxsize=8)
def load_baqs_data():
    """
    Load BAQS data from CSV file with caching.

    Returns:
        pd.DataFrame: Processed BAQS data
    """
    df_ba = pd.read_csv("flaskblog/processed_data/baqs.csv", index_col=False)
    df_ba = df_ba.loc[:, ~df_ba.columns.str.contains('^Unnamed')]
    return df_ba

@lru_cache(maxsize=8)
def load_metric_data():
    """
    Load metric data from pickle file with caching.

    Returns:
        pd.DataFrame: Processed metric data
    """
    return pd.read_pickle("flaskblog/processed_data/yf_data.pkl")

@lru_cache(maxsize=16)
def load_financial_statements():
    """
    Load income statements and cash flows from JSON files with caching.

    Returns:
        tuple: (income_statements, cash_flows) dictionaries
    """
    try:
        with open("flaskblog/processed_data/income_statements.json", "r") as income_file:
            income_statements = json.load(income_file)

        with open("flaskblog/processed_data/cash_flows.json", "r") as cashflow_file:
            cash_flows = json.load(cashflow_file)

        return income_statements, cash_flows
    except FileNotFoundError:
        current_app.logger.error("Financial data files not found")
        abort(500, description="Financial data is currently unavailable. Please try again later.")
    except json.JSONDecodeError:
        current_app.logger.error("Error parsing financial data JSON")
        abort(500, description="Error processing financial data. Please try again later.")

# SEO
@main.route('/sitemap.xml', methods=['GET'])
def sitemap_xml():
    from flaskblog.seo import update_sitemap_route
    xml_content = update_sitemap_route()
    response = make_response(xml_content)
    response.headers["Content-type"] = "application/xml"
    return response

@main.route('/robots.txt', methods=['GET'])
def robots_txt():
    response = make_response(open(f'flaskblog/static/seo/robots.txt').read())
    response.headers["Content-type"] = "text/plain"
    return response


@main.route("/home", methods=['GET', 'POST'])
@main.route("/", methods=['GET', 'POST'])
def landing():
    # Lade Daten mit Caching
    df_ba = load_baqs_data()
    df_metric_tmp = load_metric_data()

    # Merge DataFrames
    df = df_metric_tmp.merge(df_ba, left_on=['Ticker', 'name'], right_on=['Ticker', 'name'])

    # Filtere Daten
    df = df[df["Market Cap (intraday)"] > 2500]
    df["Button"] = "null"
    df = df[df["BAQS"] >= 2]
    df = df.reset_index(drop=True).sort_values(by="BAQS", ascending=False)

    # Bereinige Daten
    df.dropna(subset=["Ticker", "BAQS", "name"], inplace=True)

    # Fix numeric columns with appropriate numeric values
    numeric_columns = ["dividendYield", "div_growth", "fiveYearAvgDividendYield"]
    for column in numeric_columns:
        df[column] = df[column].fillna(0.0)
        df[column] = df[column] / 100

    # Fix string columns
    df["industry"] = df["industry"].fillna("")
    df["country"] = df["country"].fillna("")

    # Handle remaining missing values appropriately by column type
    # For numeric columns, use appropriate numeric values
    numeric_cols = df.columns
    for col in numeric_cols:
        df[col] = df[col].fillna("")

    # Handle infinity values
    numeric_cols = df.select_dtypes(include=['number']).columns
    for col in numeric_cols:
        df[col] = df[col].replace([np.inf, -np.inf], 0.0)

    # Entferne Duplikate
    df.drop_duplicates(subset=["Ticker"], inplace=True)

    # Konvertiere Daten in das richtige Format
    df["BAQS"] = pd.to_numeric(df["BAQS"], errors='coerce')
    df["div_growth"] = pd.to_numeric(df["div_growth"], errors='coerce')
    # Übergebe das DataFrame direkt an das Template
    return render_template(
        'ideafactory/besteaktien_stats.html',
        data=df.to_dict(orient='records'),  # Übergibt die Daten als JSON-ähnliches Format
        df_filter="Standart",
        title='BAQS',
        description='Alles zu den Besten Aktien: Der BAQS ist ein 12-Punkte-Score und berücksichtigt den Trend, die 5-Jahreshistorie sowie eine Kombination weiterer Kennzahlen wie KGV, Umsatz, Gewinn, Eigenkapital, Ausschüttungsquote sowie das erwartete Gewinnwachstum und PEG-Ratio'
    )


@main.route('/<ticker>', methods=['GET'])
def stock_info(ticker):
    # Helper function to get company name and country information
    def get_company_info(ticker_data, ticker_symbol):
        company_name = ""
        country = ""
        if not ticker_data.empty:
            if 'name' in ticker_data.columns:
                company_name = ticker_data['name'].iloc[0]

            # Try to get country information
            # First check if 'country' column exists directly
            if 'country' in ticker_data.columns:
                country = ticker_data['country'].iloc[0]
            # If not, try to infer from ticker suffix
            elif not country and '.' in ticker_symbol:
                suffix = ticker_symbol.split('.')[-1]
                country_mapping = {
                    'DE': 'Deutschland', 'SW': 'Schweiz', 'PA': 'Frankreich',
                    'MC': 'Spanien', 'MI': 'Italien', 'L': 'Großbritannien',
                    'HK': 'Hong Kong', 'T': 'Japan', 'TO': 'Kanada', 'AX': 'Australien'
                }
                country = country_mapping.get(suffix, '')
            # Default to USA for tickers without suffix
            if not country and '.' not in ticker_symbol:
                country = 'USA'
        return company_name, country

    try:
        # Normalize ticker to uppercase for consistency
        ticker = ticker.upper()

        # Load data from JSON files with caching
        income_statements, cash_flows = load_financial_statements()

        # Fetch data for the primary ticker
        income_data = income_statements.get(ticker, {})
        cashflow_data = cash_flows.get(ticker, {})

        # Check if data is available for the primary ticker
        if not income_data and not cashflow_data:
            current_app.logger.info(f"No data found for ticker: {ticker}")
            abort(404, description=f"No financial data found for {ticker}. Please check the ticker symbol and try again.")

        # Handle optional comparison ticker
        compare = request.args.get('compare')
        comparison_income_data = {}
        comparison_cashflow_data = {}
        compare_company_name = ""
        compare_country = ""

        if compare:
            # Normalize comparison ticker to uppercase
            compare = compare.upper()

            # Prevent comparing a ticker with itself
            if compare == ticker:
                return redirect(f'/{ticker}')

            comparison_income_data = income_statements.get(compare, {})
            comparison_cashflow_data = cash_flows.get(compare, {})

            if not comparison_income_data and not comparison_cashflow_data:
                # If comparison ticker doesn't exist, redirect back to the main ticker view
                # with a flash message instead of showing a 404
                current_app.logger.info(f"No data found for comparison ticker: {compare}")
                return redirect(f'/{ticker}')

            # Get company name and country for comparison ticker
            try:
                # Try to load the company name and country from the BAQS data with caching
                df_ba = load_baqs_data()
                compare_ticker_data = df_ba[df_ba['Ticker'] == compare]
                compare_company_name, compare_country = get_company_info(compare_ticker_data, compare)
            except Exception as e:
                current_app.logger.warning(f"Could not retrieve company info for comparison ticker {compare}: {str(e)}")

        # Get company name and country if available (for better SEO and display)
        company_name = ""
        country = ""
        try:
            # Try to load the company name and country from the BAQS data with caching
            df_ba = load_baqs_data()
            ticker_data = df_ba[df_ba['Ticker'] == ticker]
            company_name, country = get_company_info(ticker_data, ticker)
        except Exception as e:
            current_app.logger.warning(f"Could not retrieve company info for {ticker}: {str(e)}")

        # Create a descriptive meta description for SEO
        if company_name:
            meta_title = f"{company_name} ({ticker}) - Finanzanalyse & Kennzahlen"
            meta_description = f"Detaillierte Finanzanalyse für {company_name} ({ticker}). Income Statement, Cashflow-Analyse und Vergleichsdaten für fundierte Investitionsentscheidungen."
        else:
            meta_title = f"{ticker} - Aktienanalyse & Finanzkennzahlen"
            meta_description = f"Detaillierte Finanzanalyse für {ticker}. Income Statement, Cashflow-Analyse und Vergleichsdaten für fundierte Investitionsentscheidungen."

        # Render the data into the template
        return render_template(
            'stockdetails.html',
            ticker=ticker,
            income_data=income_data,
            cashflow_data=cashflow_data,
            compare=compare,
            comparison_income_data=comparison_income_data,
            comparison_cashflow_data=comparison_cashflow_data,
            company_name=company_name,
            country=country,
            compare_company_name=compare_company_name,
            compare_country=compare_country,
            title=meta_title,
            description=meta_description
        )

    except Exception as e:
        current_app.logger.error(f"Error in stock_info route for ticker {ticker}: {str(e)}")
        abort(500, description="An unexpected error occurred. Please try again later.")



@main.route("/about")
def about():
    return render_template('about.html', title='About', description='Über uns und die Besten Aktien')


@main.route("/disclaimer")
def disclaimer():
    return render_template('disclaimer.html', title='Disclaimer', description='Risikohinweis')

@main.route("/tools/")
def tools():
    return render_template('tools.html', title='Tools', description='Die Besten Tools für die Besten Aktien')

@main.route("/portfolios")
def portfolios():
    return render_template('portfolios.html', title='Portfolios', description='Unsere Portfolios für die Besten Aktien')


@main.route("/download")
@login_required  # Wenn du sicherstellen möchtest, dass nur eingeloggte User Zugriff haben
def download():
    date = datetime.today().strftime("%Y_%m_%d")
    directory = current_app.root_path + '/processed_data'
    # Use cached data loading functions
    df_ba = load_baqs_data()
    df_metric_tmp = load_metric_data()
    df = df_metric_tmp.merge(df_ba, left_on=['Ticker','name'], right_on=['Ticker','name'])
    df.to_csv(f"{directory}/full_data.csv")
    time.sleep(1)
    return send_from_directory(directory, "full_data.csv", as_attachment=True, download_name= f"baqs_{date}.csv")

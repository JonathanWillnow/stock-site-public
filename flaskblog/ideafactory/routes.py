from flask import render_template, Blueprint
import pandas as pd


ideafactory = Blueprint('ideafactory', __name__)

@ideafactory.route("/ideen", methods=['GET'])
def ideen():
    return render_template('ideafactory.html', title='Ideafactory', description='Die besten Inhalte für die Wahl der Besten Aktien.')

@ideafactory.route("/baqs_wp", methods=['GET'])
def baqs_wp():
    return render_template('ideafactory/besteaktien.html', title='BAQS White Paper', description='Das Whitepaper zum Beste Aktien Qualitäts Score')

@ideafactory.route("/baqs_kennzahlen", methods=['GET'])
def baqs_kennzahlen():
    return render_template('ideafactory/baqs_kennzahlen.html', title='Die besten Kennzahlen', description='Die Besten Kennzahlen für die besten Aktien')

@ideafactory.route("/baqs_hist", methods=['GET'])
def baqs_hist():
    file = pd.read_csv("flaskblog/processed_data/baqs_hist.csv")
    file.fillna("", inplace=True)
    json_data = file.to_dict(orient='records')  # Convert DataFrame to JSON
    return render_template('ideafactory/baqs_hist.html', data=json_data, title='Die besten Kennzahlen', description='Die Besten Kennzahlen für die besten Aktien')


# Commented-out routes for screeners removed

# Commented-out stock detail routes and functions removed




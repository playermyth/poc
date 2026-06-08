import flask
import yfinance as yf
from flask import render_template
import json

app = flask.Flask(__name__)

@app.route('/')
def index():
    # Fetch KOSPI data
    kospi = yf.Ticker("^KS11")

    # Get recent history for the chart (last 1 month)
    hist = kospi.history(period="1mo")

    # Extract dates and closing prices for Chart.js
    dates = hist.index.strftime('%Y-%m-%d').tolist()
    prices = hist['Close'].tolist()

    # Get the latest price and previous close to show current status
    if not hist.empty:
        latest_price = prices[-1]
        if len(prices) > 1:
            prev_price = prices[-2]
            change = latest_price - prev_price
            change_percent = (change / prev_price) * 100
        else:
            change = 0
            change_percent = 0
    else:
        latest_price = 0
        change = 0
        change_percent = 0

    return render_template('index.html',
                           latest_price=round(latest_price, 2),
                           change=round(change, 2),
                           change_percent=round(change_percent, 2),
                           dates=json.dumps(dates),
                           prices=json.dumps(prices))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

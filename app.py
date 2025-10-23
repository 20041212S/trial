from flask import Flask, request, jsonify
import yfinance as yf
from sklearn.linear_model import LinearRegression
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

app = Flask(__name__)

def get_stock_data(ticker, start_date, end_date):
    stock_data = yf.download(ticker, start=start_date, end=end_date)
    return stock_data

def predict_stock_price(data):
    data['Date'] = (data.index - data.index[0]).days
    X = np.array(data['Date']).reshape(-1, 1)
    y = data['Close']
    model = LinearRegression()
    model.fit(X, y)
    future_date = np.array([(data.index[-1] - data.index[0]).days + 1]).reshape(-1, 1)
    return model.predict(future_date)[0]

@app.route('/predict', methods=['GET'])
def predict():
    ticker = request.args.get('ticker', 'AAPL')
    start_date = request.args.get('start', (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d'))
    end_date = request.args.get('end', datetime.now().strftime('%Y-%m-%d'))

    try:
        data = get_stock_data(ticker, start_date, end_date)
        if data.empty:
            return jsonify({"error": "No data available for the given ticker or date range."}), 400
        predicted_price = predict_stock_price(data)
        return jsonify({"ticker": ticker, "predicted_price": predicted_price})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
a

from flask import Flask, request, jsonify
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime

app = Flask(__name__)

# -----------------------------
# 1️⃣ Company Information Endpoint
# -----------------------------
@app.route("/company/<symbol>", methods=["GET"])
def company_info(symbol):
    try:
        stock = yf.Ticker(symbol)
        info = stock.info

        response = {
            "company_name": info.get("longName"),
            "sector": info.get("sector"),
            "industry": info.get("industry"),
            "business_summary": info.get("longBusinessSummary"),
            "ceo": info.get("companyOfficers")[0]["name"] if info.get("companyOfficers") else None
        }

        return jsonify(response), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# 2️⃣ Real-Time Stock Data Endpoint
# -----------------------------
@app.route("/stock/<symbol>", methods=["GET"])
def stock_data(symbol):
    try:
        stock = yf.Ticker(symbol)
        info = stock.info

        response = {
            "market_state": info.get("marketState"),
            "current_price": info.get("currentPrice"),
            "previous_close": info.get("previousClose"),
            "price_change": info.get("currentPrice") - info.get("previousClose") if info.get("currentPrice") and info.get("previousClose") else None,
            "percent_change": (
                ((info.get("currentPrice") - info.get("previousClose")) / info.get("previousClose")) * 100
                if info.get("currentPrice") and info.get("previousClose")
                else None
            )
        }

        return jsonify(response), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# 3️⃣ Historical Market Data Endpoint
# -----------------------------
@app.route("/historical", methods=["POST"])
def historical_data():
    try:
        data = request.get_json()

        symbol = data.get("symbol")
        start_date = data.get("start_date")
        end_date = data.get("end_date")

        if not symbol or not start_date or not end_date:
            return jsonify({"error": "symbol, start_date and end_date are required"}), 400

        # Validate date format
        datetime.strptime(start_date, "%Y-%m-%d")
        datetime.strptime(end_date, "%Y-%m-%d")

        stock = yf.Ticker(symbol)
        hist = stock.history(start=start_date, end=end_date)

        if hist.empty:
            return jsonify({"error": "No data found"}), 404

        hist.reset_index(inplace=True)

        result = hist[["Date", "Open", "High", "Low", "Close", "Volume"]]
        return result.to_json(orient="records"), 200

    except ValueError:
        return jsonify({"error": "Date format must be YYYY-MM-DD"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# 4️⃣ Analytical Insights Endpoint
# -----------------------------
@app.route("/analysis", methods=["POST"])
def analysis():
    try:
        data = request.get_json()

        symbol = data.get("symbol")
        start_date = data.get("start_date")
        end_date = data.get("end_date")

        if not symbol or not start_date or not end_date:
            return jsonify({"error": "symbol, start_date and end_date are required"}), 400

        stock = yf.Ticker(symbol)
        hist = stock.history(start=start_date, end=end_date)

        if hist.empty:
            return jsonify({"error": "No data found"}), 404

        avg_close = hist["Close"].mean()
        highest_price = hist["High"].max()
        lowest_price = hist["Low"].min()

        first_close = hist["Close"].iloc[0]
        last_close = hist["Close"].iloc[-1]

        percent_growth = ((last_close - first_close) / first_close) * 100

        trend = "Uptrend" if percent_growth > 0 else "Downtrend"

        volatility = hist["Close"].std()

        response = {
            "average_close_price": round(avg_close, 2),
            "highest_price": round(highest_price, 2),
            "lowest_price": round(lowest_price, 2),
            "percentage_growth": round(percent_growth, 2),
            "trend": trend,
            "volatility": round(volatility, 2),
            "insight": f"The stock shows a {trend} with {round(percent_growth,2)}% change during the selected period."
        }

        return jsonify(response), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# Run App
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)
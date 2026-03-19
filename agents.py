print("agents.py loaded ✅")
import os
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

# ---------------- TREND AGENT ----------------
def trend_agent(data):
    prices = data['Close'].to_numpy().astype(float).reshape(-1)
    if len(prices) < 2:
        return "Sideways"
    avg_change = np.mean(np.diff(prices))
    if avg_change > 0:
        return "Uptrend"
    elif avg_change < 0:
        return "Downtrend"
    else:
        return "Sideways"

# ---------------- PREDICTION AGENT ----------------
def prediction_agent(data):
    prices = data['Close'].to_numpy().astype(float).reshape(-1)
    if len(prices) < 5:
        return float(prices[-1])
    X = np.arange(len(prices)).reshape(-1, 1)
    y = prices
    model = LinearRegression()
    model.fit(X, y)
    future_day = np.array([[len(prices) + 5]])
    prediction = model.predict(future_day)
    return float(prediction.item())

# ---------------- RISK AGENT ----------------
def risk_agent(data):
    prices = data['Close'].to_numpy().astype(float).reshape(-1)
    if len(prices) < 2:
        return "Low Risk"
    returns = np.diff(prices) / prices[:-1]
    volatility = float(np.std(returns))
    if volatility > 0.03:
        return "High Risk"
    elif volatility > 0.015:
        return "Medium Risk"
    else:
        return "Low Risk"

# ---------------- DECISION AGENT ----------------
def decision_agent(trend, risk, predicted_price, current_price):
    predicted_price = float(predicted_price)
    current_price = float(current_price)
    if trend == "Uptrend" and risk != "High Risk" and predicted_price > current_price:
        return "BUY"
    elif trend == "Downtrend" and risk == "High Risk":
        return "SELL"
    else:
        return "HOLD"

# ---------------- REASONING AGENT ----------------
def reasoning_agent(trend, risk, predicted_price, current_price, decision):
    reasons = []
    if trend == "Uptrend":
        reasons.append("The stock is showing consistent upward movement.")
    elif trend == "Downtrend":
        reasons.append("The stock is trending downward with selling pressure.")
    else:
        reasons.append("The stock is moving sideways without a clear direction.")
    diff_pct = ((predicted_price - current_price) / current_price) * 100
    if diff_pct > 2:
        reasons.append(f"The predicted price is {diff_pct:.2f}% above the current price, indicating upside potential.")
    elif diff_pct < -2:
        reasons.append(f"The predicted price is {abs(diff_pct):.2f}% below the current price, indicating downside risk.")
    else:
        reasons.append("The predicted price is close to the current price, suggesting limited movement.")
    if risk == "Low Risk":
        reasons.append("Low volatility suggests relatively stable price behavior.")
    elif risk == "Medium Risk":
        reasons.append("Moderate volatility suggests cautious trading.")
    else:
        reasons.append("High volatility increases uncertainty and risk.")
    if decision == "BUY":
        reasons.append("Overall indicators support a BUY decision.")
    elif decision == "SELL":
        reasons.append("Overall indicators support a SELL decision.")
    else:
        reasons.append("Signals are mixed, so HOLD is recommended.")
    return reasons

# ---------------- DAILY MARKET SUMMARY ----------------
def market_summary_agent(symbol, trend, risk, predicted_price, current_price, decision):
    summary = f"{symbol} is currently "
    if trend == "Uptrend":
        summary += "trading in an uptrend"
    elif trend == "Downtrend":
        summary += "trading in a downtrend"
    else:
        summary += "moving sideways"
    summary += f" with {risk.lower()}. "
    diff_pct = ((predicted_price - current_price) / current_price) * 100
    if diff_pct > 2:
        summary += "The predicted price is higher than the current price, indicating potential upside. "
    elif diff_pct < -2:
        summary += "The predicted price is lower than the current price, indicating possible downside. "
    else:
        summary += "The predicted price is close to the current price, suggesting limited movement. "
    if decision == "BUY":
        summary += "Overall market sentiment appears positive today."
    elif decision == "SELL":
        summary += "Overall market sentiment appears weak today."
    else:
        summary += "Overall market sentiment remains neutral today."
    return summary

# ---------------- TRADE SETUP GENERATOR ----------------
def trade_setup_agent(current_price, predicted_price, trend, risk, decision):
    current_price = float(current_price)
    predicted_price = float(predicted_price)
    if risk == "Low Risk":
        sl_pct, tp_pct = 0.02, 0.04
    elif risk == "Medium Risk":
        sl_pct, tp_pct = 0.03, 0.06
    else:
        sl_pct, tp_pct = 0.05, 0.10
    if decision == "BUY":
        entry = current_price
        stop_loss = entry * (1 - sl_pct)
        target = entry * (1 + tp_pct)
    elif decision == "SELL":
        entry = current_price
        stop_loss = entry * (1 + sl_pct)
        target = entry * (1 - tp_pct)
    else:
        entry = current_price
        stop_loss = None
        target = None
    if stop_loss and target:
        if decision == "BUY":
            rr = (target - entry) / (entry - stop_loss)
        else:
            rr = (entry - target) / (stop_loss - entry)
    else:
        rr = None
    return {"entry": entry, "stop_loss": stop_loss, "target": target, "risk_reward": rr}

# ---------------- SUPPORT & RESISTANCE AGENT ----------------
def support_resistance_agent(data, window=20):
    if len(data) < window:
        window = len(data)
    recent_data = data['Close'].iloc[-window:]
    support = float(recent_data.min())
    resistance = float(recent_data.max())
    return support, resistance
# ================= METAL AGENTS =================

import yfinance as yf
import numpy as np
from sklearn.linear_model import LinearRegression

# -------- METAL DATA --------
def metal_data_agent(metal, period):
    import yfinance as yf
    import pandas as pd

    symbol = "GC=F"  # Gold

    df = yf.download(symbol, period=period)

    if df.empty:
        return None

    # Fix columns if needed
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.reset_index()

    # Ensure numeric values
    for col in ['Open','High','Low','Close']:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # Moving averages
    df['MA20'] = df['Close'].rolling(20).mean()
    df['MA50'] = df['Close'].rolling(50).mean()

    # 🔥 Keep rows where MA20 exists (avoid empty chart)
    df = df[df['MA20'].notna()]

    return df
# -------- METAL PREDICTION --------
def metal_prediction_agent(df):
    prices = df['Close'].to_numpy().astype(float)

    if len(prices) < 5:
        return float(prices[-1])

    X = np.arange(len(prices)).reshape(-1, 1)
    model = LinearRegression()
    model.fit(X, prices)

    future = np.array([[len(prices) + 5]])

    prediction = model.predict(future)
    return float(prediction.item())
# -------- METAL TREND --------
def metal_trend_agent(df):
    prices = df['Close'].to_numpy().astype(float)

    if len(prices) < 2:
        return "Sideways"

    change = np.mean(np.diff(prices))

    if change > 0:
        return "Uptrend"
    elif change < 0:
        return "Downtrend"
    else:
        return "Sideways"


# -------- METAL RISK --------
def metal_risk_agent(metal):
    if metal == "Gold":
        return "Low Risk"
    elif metal == "Silver":
        return "Medium Risk"
    else:
        return "Low Risk"


# -------- METAL DECISION --------
def metal_decision_agent(trend, risk):
    if trend == "Uptrend" and risk != "High Risk":
        return "BUY"
    elif trend == "Downtrend":
        return "SELL"
    else:
        return "HOLD"


# -------- METAL REASONING --------
def metal_reasoning_agent(metal, trend, risk, decision):
    reasons = []

    reasons.append(f"{metal} is currently in {trend}.")
    reasons.append(f"Risk level is {risk}.")

    if decision == "BUY":
        reasons.append("Conditions are favorable for buying.")
    elif decision == "SELL":
        reasons.append("Market shows selling signals.")
    else:
        reasons.append("Better to wait and observe.")

    return reasons

def gold_signal_agent(df):

    # 🔥 Get last values safely
    ma20 = float(df['MA20'].iloc[-1])
    ma50 = float(df['MA50'].iloc[-1])

    # Handle NaN (important)
    if pd.isna(ma20) or pd.isna(ma50):
        return "HOLD"

    if ma20 > ma50:
        return "BUY"
    elif ma20 < ma50:
        return "SELL"
    else:
        return "HOLD"
    print("Functions available:", dir())
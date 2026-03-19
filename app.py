import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import sys, os
from datetime import datetime
import random
import requests

sys.path.append(os.path.dirname(__file__))

from agents import (
    trend_agent,
    prediction_agent,
    risk_agent,
    decision_agent,
    reasoning_agent,
    support_resistance_agent,
    metal_data_agent,
    metal_prediction_agent,
    metal_trend_agent,
    metal_risk_agent,
    metal_decision_agent,
    metal_reasoning_agent,
    gold_signal_agent   # 🔥 ADD THIS
)

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="AI Financial Advisor", layout="wide")
def usd_to_inr(price):
    return price * 83

# ---------------- PREMIUM UI ----------------
st.markdown("""
<style>
body {
    background: linear-gradient(135deg, #020617, #0f172a);
}

.main-title {
    font-size: 36px;
    font-weight: bold;
    color: #e5e7eb;
}

.card {
    background: rgba(17, 24, 39, 0.8);
    padding: 30px;
    border-radius: 20px;
    text-align: center;
    box-shadow: 0px 0px 20px rgba(59,130,246,0.3);
    transition: 0.3s;
}

.card:hover {
    transform: scale(1.03);
}

.green { color: #22c55e; }
.gold { color: #f59e0b; }

.stButton>button {
    background: linear-gradient(90deg,#2563eb,#1d4ed8);
    color:white;
    border-radius:10px;
    height:45px;
    font-weight:bold;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "page" not in st.session_state:
    st.session_state.page = "home"

# ---------------- USER STORAGE ----------------
USER_FILE = "users.csv"

def load_users():
    if not os.path.exists(USER_FILE):
        return {}

    df = pd.read_csv(USER_FILE)
    df["username"] = df["username"].astype(str).str.strip()
    df["password"] = df["password"].astype(str).str.strip()

    return dict(zip(df["username"], df["password"]))

def save_user(username, password):
    username = username.strip()
    password = password.strip()

    if os.path.exists(USER_FILE):
        df = pd.read_csv(USER_FILE)
    else:
        df = pd.DataFrame(columns=["username", "password"])

    new_user = pd.DataFrame([[username, password]], columns=["username", "password"])
    df = pd.concat([df, new_user], ignore_index=True)

    df.to_csv(USER_FILE, index=False)

# ---------------- GREETING ----------------
def get_greeting():
    hour = datetime.now().hour
    if hour < 12:
        return "Good Morning, Trader ☀️"
    elif hour < 18:
        return "Good Afternoon, Analyst 🌤️"
    else:
        return "Good Evening, Investor 🌙"

# ---------------- QUOTES ----------------
quotes = [
    "Trade Smart, Not Hard 📈",
    "Invest with patience, profit will follow 💰",
    "Discipline is the bridge between goals and success 🔥",
    "Markets reward consistency, not emotions 📊",
    "Risk management is the real strategy ⚖️"
]

def get_quote():
    return random.choice(quotes)

# ---------------- LOGIN ----------------
def login_page():

    users = load_users()

    # -------- CSS --------
    st.markdown("""
    <style>

    .stApp {
        background: linear-gradient(135deg, #020617, #0f172a);
    }

    .login-box {
        background: rgba(255,255,255,0.05);
        backdrop-filter: blur(10px);
        padding: 40px;
        border-radius: 20px;
        box-shadow: 0 0 40px rgba(0,0,0,0.6);
    }

    .title {
        text-align: center;
        font-size: 34px;
        font-weight: 600;
        color: white;
    }

    .subtitle {
        text-align: center;
        color: #94a3b8;
        margin-bottom: 20px;
    }

    .stTextInput>div>div>input {
        background-color: rgba(255,255,255,0.05);
        border: 1px solid rgba(0,229,255,0.3);
        border-radius: 10px;
        color: white;
        padding: 10px;
    }

    .stTextInput>div>div>input:focus {
        border: 1px solid #00e5ff;
        box-shadow: 0 0 10px #00e5ff;
    }

    .stButton>button {
        background: linear-gradient(90deg,#00e5ff,#6366f1);
        color: white;
        border-radius: 10px;
        height: 45px;
        width: 100%;
        font-weight: bold;
    }

    .stButton>button:hover {
        box-shadow: 0 0 15px #00e5ff;
        transform: scale(1.03);
    }

    </style>
    """, unsafe_allow_html=True)

    # -------- CENTER LAYOUT --------
    col1, col2, col3 = st.columns([1,2,1])

    with col2:
        st.markdown('<div class="login-box">', unsafe_allow_html=True)

        st.markdown('<div class="title">🔐 Login</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="subtitle">{get_greeting()}</div>', unsafe_allow_html=True)

        option = st.radio("Select Option", ["Login", "Signup"])

        username = st.text_input("👤 Username")
        password = st.text_input("🔒 Password", type="password")

        # LOGIN
        if option == "Login":
            if st.button("Login"):
                if username in users and users[username] == password:
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.rerun()
                else:
                    st.error("Invalid credentials")

        # SIGNUP
        else:
            if st.button("Create Account"):
                if username in users:
                    st.warning("User already exists")
                elif username == "" or password == "":
                    st.warning("Enter valid details")
                else:
                    save_user(username, password)
                    st.success("Account created! Please login.")

        st.markdown('</div>', unsafe_allow_html=True)
# ---------------- CHECK LOGIN ----------------
if not st.session_state.logged_in:
    login_page()
    st.stop()

# ---------------- HOME ----------------
if st.session_state.page == "home":

    colL, colR = st.columns([8,2])

    with colL:
        st.markdown(f"""
        <div style="
            background: linear-gradient(90deg,#0f172a,#1e293b);
            padding:15px;
            border-radius:12px;
            border-left:4px solid #22c55e;
            margin-bottom:15px;
        ">
            <h3 style="margin:0; color:#e5e7eb;">👤 Welcome, {st.session_state.username}</h3>
            <p style="margin:0; color:#9ca3af;">
                📅 {datetime.now().strftime('%B %d, %Y')} &nbsp; | &nbsp; {get_quote()}
            </p>
        </div>
        """, unsafe_allow_html=True)

    with colR:
        if st.button("🚪 Logout"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.rerun()

    st.markdown("## 🚀 Choose Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="card">
            <h2 class="green">📊 Stock Analysis</h2>
            <p style="color:#9ca3af;">AI-based stock predictions</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Analyze Stocks"):
            st.session_state.page = "stock"
            st.rerun()

    with col2:
        st.markdown("""
        <div class="card">
            <h2 class="gold">💎 Gold Analysis</h2>
            <p style="color:#9ca3af;">Smart gold insights</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Analyze Gold"):
            st.session_state.page = "gold"
            st.rerun()

    st.stop()

# ================= STOCK =================
if st.session_state.page == "stock":

    # 🔙 Back Button
    if st.button("⬅ Back", key="back_stock"):
        st.session_state.page = "home"
        st.rerun()

    st.title("📊 Stock AI Analysis")

    # 🔹 Inputs
    symbol = st.text_input("Stock Symbol", "AAPL", key="stock_symbol")
    period = st.selectbox("Period", ["1mo","3mo","6mo","1y"], key="stock_period")

    # 🔹 Run Analysis
    if st.button("Run Analysis", key="run_stock"):

        with st.spinner("Analyzing market..."):

            try:
                import requests

                response = requests.post(
                    "http://127.0.0.1:5000/analyze",
                    json={
                        "symbol": symbol,
                        "period": period
                    }
                )

                result = response.json()

            except Exception as e:
                st.error(f"❌ Backend error: {e}")
                st.stop()

        # ❌ Backend error
        if "error" in result:
            st.error(result["error"])

        else:
            current_price = float(result["price"])
            prediction = float(result["prediction"])
            trend = result["trend"]
            risk = result["risk"]
            decision = result["decision"]

            # ✅ ADD REASONING
            reasoning = result.get("reasoning", [])

            # 💰 INR Conversion
            def usd_to_inr(x):
                return x * 83

            price_inr = usd_to_inr(current_price)
            pred_inr = usd_to_inr(prediction)

            # 📊 Metrics
            col1, col2, col3 = st.columns(3)

            col1.metric("Price", f"${current_price:.2f} / ₹{price_inr:,.0f}")
            col2.metric("Prediction", f"${prediction:.2f} / ₹{pred_inr:,.0f}")
            col3.metric("Trend", trend)

            st.metric("Risk Level", risk)

            # 🎯 Decision
            if decision == "BUY":
                st.success("📈 BUY SIGNAL")
            elif decision == "SELL":
                st.error("📉 SELL SIGNAL")
            else:
                st.warning("⚖️ HOLD")

            # 🧠 AI Reasoning (FIXED)
            st.markdown("### 🧠 AI Reasoning")

            if reasoning:
                st.markdown(
                    "<br>".join(f"• {r}" for r in reasoning),
                    unsafe_allow_html=True
                )
            else:
                st.info("No reasoning available")

            # 📊 Chart
            df = yf.download(symbol, period=period)

            if not df.empty:

                if isinstance(df.columns, pd.MultiIndex):
                    df.columns = df.columns.get_level_values(0)

                df = df.reset_index()

                fig = go.Figure()

                fig.add_trace(go.Candlestick(
                    x=df['Date'],
                    open=df['Open'],
                    high=df['High'],
                    low=df['Low'],
                    close=df['Close'],
                    name="Price"
                ))

                fig.update_layout(
                    template="plotly_dark",
                    height=500,
                    xaxis_rangeslider_visible=False
                )

                st.plotly_chart(fig, use_container_width=True)

            else:
                st.warning("No chart data available")
# ---------------- GOLD ----------------
if st.session_state.page == "gold":

    if st.button("⬅ Back"):
        st.session_state.page = "home"
        st.rerun()

    st.title("💎 Gold AI Analysis")

    period = st.selectbox("Period", ["3mo", "6mo", "1y"])

    # 🔥 Conversion function
    def gold_per_gram(price_usd):
        usd_to_inr = 83
        return (price_usd * usd_to_inr) / 31.1035

    # 🔘 RUN ANALYSIS BUTTON
    if st.button("Run Gold Analysis"):

        df = metal_data_agent("Gold", period)

        if df is None or df.empty:
            st.error("No data")
        else:
            st.session_state.gold_df = df

    # 📌 USE STORED DATA (IMPORTANT FIX)
    df = st.session_state.get("gold_df", None)

    if df is not None:

        current_price = float(df['Close'].iloc[-1])
        prediction = float(metal_prediction_agent(df))
        trend = metal_trend_agent(df)
        risk = metal_risk_agent("Gold")

        # 💰 INR conversion
        per_gram = gold_per_gram(current_price)
        pred_per_gram = gold_per_gram(prediction)
        price_10g = per_gram * 10

        # 🎯 SIGNAL
        ma20 = float(df['MA20'].iloc[-1])
        ma50 = float(df['MA50'].iloc[-1])

        if ma20 > ma50:
            signal = "BUY"
        elif ma20 < ma50:
            signal = "SELL"
        else:
            signal = "HOLD"

        # 📊 METRICS
        col1, col2, col3 = st.columns(3)
        col1.metric("Gold (USD)", f"${current_price:.2f}")
        col2.metric("Per Gram (₹)", f"₹{per_gram:.2f}")
        col3.metric("10g Price", f"₹{price_10g:,.0f}")

        st.metric("Predicted (₹/gram)", f"₹{pred_per_gram:.2f}")
        st.metric("Trend", trend)
        st.metric("Risk", risk)

        # 🎯 SIGNAL DISPLAY
        if signal == "BUY":
            st.success("📈 BUY SIGNAL")
        elif signal == "SELL":
            st.error("📉 SELL SIGNAL")
        else:
            st.warning("⚖️ HOLD")

        # 📍 SUPPORT / RESISTANCE
        support = float(df['Low'].rolling(20).min().iloc[-1])
        resistance = float(df['High'].rolling(20).max().iloc[-1])

        st.markdown(f"""
        <div style="background:#1f2937;padding:12px;border-radius:10px;color:#facc15;">
        🔹 Support: ₹{gold_per_gram(support):.2f} /g<br>
        🔹 Resistance: ₹{gold_per_gram(resistance):.2f} /g
        </div>
        """, unsafe_allow_html=True)

        # 📊 CHART
        fig = go.Figure()

        fig.add_trace(go.Candlestick(
            x=df['Date'],
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name="Gold"
        ))

        fig.add_trace(go.Scatter(x=df['Date'], y=df['MA20'], name="MA20"))
        fig.add_trace(go.Scatter(x=df['Date'], y=df['MA50'], name="MA50"))

        fig.update_layout(
            template="plotly_dark",
            height=500,
            xaxis_rangeslider_visible=False
        )

        st.plotly_chart(fig, use_container_width=True)

        # 💍 JEWELLERY CALCULATOR (FIXED - NO REFRESH ISSUE)
        st.markdown("## 💍 Jewellery Price Calculator")

        weight = st.number_input("Weight (grams)", min_value=1.0, value=10.0)
        purity = st.selectbox("Purity", ["24K", "22K", "18K"])
        making = st.slider("Making Charges (%)", 0, 30, 10)

        purity_map = {
            "24K": 1.0,
            "22K": 0.916,
            "18K": 0.75
        }

        pure_value = per_gram * purity_map[purity] * weight
        making_charge = pure_value * (making / 100)
        total_price = pure_value + making_charge

        st.markdown(f"""
        <div style="background:#1e3a8a;padding:15px;border-radius:10px;color:#bfdbfe;">
        Gold Value: ₹{pure_value:,.0f}<br>
        Making Charges: ₹{making_charge:,.0f}<br>
        <b>Total Price: ₹{total_price:,.0f}</b>
        </div>
        """, unsafe_allow_html=True)

        # 🧠 EXPLANATION
        st.markdown("### 🧠 AI Explanation")

        explanation = []

        if signal == "BUY":
            explanation.append("Gold is bullish (MA20 > MA50).")
        elif signal == "SELL":
            explanation.append("Gold is bearish (MA20 < MA50).")
        else:
            explanation.append("Gold is moving sideways.")

        explanation.append("Per gram price helps real-world understanding.")
        explanation.append("Support & resistance indicate key levels.")
        explanation.append("Calculator shows actual jewellery cost.")

        st.markdown("<br>".join(f"• {e}" for e in explanation), unsafe_allow_html=True)
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from ta.momentum import RSIIndicator
from ta.trend import EMAIndicator, MACD
from streamlit_autorefresh import st_autorefresh

# إعدادات الصفحة
st.set_page_config(page_title="Smart Stock Dashboard", layout="wide")

# ---------------------------------------------------------
# 1. اختيار اللغة وتطبيق اتجاه الصفحة (RTL / LTR)
# ---------------------------------------------------------
lang_choice = st.sidebar.radio("🌐 اللغة / Language", ["العربية", "English"], horizontal=True)
lang = "ar" if lang_choice == "العربية" else "en"

if lang == "ar":
    st.markdown(
        "<style>body, .stApp { direction: rtl; text-align: right; }</style>",
        unsafe_allow_html=True
    )
else:
    st.markdown(
        "<style>body, .stApp { direction: ltr; text-align: left; }</style>",
        unsafe_allow_html=True
    )

# قاموس الترجمة الشامل
T = {
    "ar": {
        "title": "📈 داش بورد التحليل المالي والفني والمشورة الآلية",
        "market_header": "🌍 السوق وقائمة المتابعة",
        "select_market": "اختر السوق المتداول:",
        "saudi_market": "السوق السعودي (تداول)",
        "us_market": "السوق الأمريكي (US)",
        "select_stock": "اختر السهم:",
        "add_del_exp": "➕ إضافة / 🗑️ حذف سهم من القائمة",
        "new_symbol": "رمز السهم الجديد (مثال: 1180 أو AMZN):",
        "new_label": "اسم السهم (اختياري):",
        "add_btn": "إضافة للقائمة",
        "added_msg": "تمت إضافة",
        "del_btn": "حذف",
        "min_one_stock": "يجب بقاء سهم واحد على الأقل في القائمة.",
        "chart_settings": "⚙️ إعدادات الشارت والتحديث",
        "timeframe": "الإطار الزمني للشموع",
        "refresh": "التحديث التلقائي كل (دقائق):",
        "portfolio_header": "💼 إدارة المحفظة (للسهم المحدد)",
        "shares_qty": "عدد الأسهم المملوكة:",
        "buy_price": "متوسط سعر الشراء:",
        "no_data": "لم يتم العثور على بيانات كافية. تأكد من رمز السهم أو جرب إطاراً زمنياً آخر.",
        "na": "غير متوفر",
        "current_price": "السعر الحالي",
        "rsi_label": "مؤشر RSI (14)",
        "pe_label": "مكرر الربحية (P/E)",
        "div_label": "عائد التوزيعات",
        "tab_chart": "📊 الشارت والمؤشرات والمحفظة",
        "tab_report": "📑 التقرير الشامل والمشورة والاحتمالات",
        "portfolio_summary": "💼 ملخص مركزك في سهم",
        "total_cost": "إجمالي التكلفة",
        "market_value": "القيمة السوقية الحالية",
        "pnl": "الربح / الخسارة اللحظية",
        "chart_title": "الشارت اللحظي لسهم",
        "vol_title": "حجم التداول (Volume)",
        "rsi_title": "مؤشر القوة النسبية (RSI 14)",
        "macd_title": "مؤشر الماكد (MACD)",
        "price_trace": "السعر",
        "vol_trace": "الحجم",
        "report_header": "📑 التقرير التحليلي والمشورة لسهم",
        "suggested_decision": "القرار المقترح:",
        "prob_header": "⚖️ ميزان الاحتمالات (الشراء مقابل البيع)",
        "buy_prob": "احتمال الشراء / الصعود",
        "sell_prob": "احتمال البيع / التراجع",
        "market_read": "🌍 قراءة السوق العام",
        "tasi_name": "المؤشر العام السعودي (تاسي)",
        "sp500_name": "مؤشر السوق الأمريكي (S&P 500)",
        "market_pos": "حالة السوق إيجابية وتدعم استمرار الزخم الشرائي للأسهم القيادية.",
        "market_neg": "السوق يشهد ضغطاً بيعياً أو جني أرباح؛ يُنصح بالحذر وتوزيع الدخول.",
        "market_na": "بيانات المؤشر العام غير متاحة حالياً.",
        "fin_summary": "💰 ملخص التحليل المالي",
        "eps_label": "ربحية السهم (EPS)",
        "range_52w": "النطاق السنوي (52 أسبوعاً)",
        "from_to": "من `{low}` إلى `{high}`",
        "bull_header": "🟢 العوامل الداعمة للشراء",
        "bear_header": "🔴 العوامل الداعمة للبيع / الحذر",
        "no_bull": "لا توجد إشارات شرائية قوية حالياً.",
        "no_bear": "لا توجد إشارات بيعية قوية حالياً.",
        "levels_header": "🎯 مستويات الدعم والمقاومة والمشورة العملية",
        "res_1": "المقاومة القريبة (هدف)",
        "pivot": "نقطة الارتكاز (Pivot)",
        "sup_1": "الدعم القريب (منطقة تجميع)",
        "stop_loss": "وقف خسارة مقترح",
        "advice_header": "💡 النصيحة حسب أسلوبك:",
        "long_term": "**للمستثمر طويل الأجل:** السهم يتداول عند `{price}` بعائد توزيعات `{div}` ومكرر ربحية `{pe}`. ",
        "long_bull": "يُفضل التجميع التدريجي أو الاحتفاظ.",
        "long_bear": "يُفضل التريث ومراقبة استقرار السعر قرب الدعم.",
        "short_term": "**للمضارب قصير الأجل:** ",
        "short_bull": "الزخم إيجابي؛ يُفضل الشراء عند أي تراجع قرب الدعم `{sup}` أو بعد اختراق المقاومة `{res}` مع تفعيل وقف الخسارة أسفل `{sl}`.",
        "short_bear": "يُنصح بعدم الاستعجال في الدخول بكامل السيولة، ومراقبة ثبات السهم فوق `{sup}` قبل الشراء.",
        "disclaimer": "⚠️ تنويه: هذا التقرير مولّد آلياً بناءً على المؤشرات الفنية والبيانات المالية المتاحة لأغراض المساعدة في اتخاذ القرار، وليس توصية استثمارية ملزمة.",
        "verdict_strong_buy": "🟢 شراء قوي (كفة الشراء مرجحة بوضوح)",
        "verdict_buy": "🟢 شراء تدريجي / احتفاظ (ميل إيجابي)",
        "verdict_strong_sell": "🔴 بيع / تخفيف مراكز (كفة البيع مرجحة بوضوح)",
        "verdict_sell": "🟠 حذر / جني أرباح جزئي (ميل سلبي)",
        "verdict_neutral": "🟡 حياد / انتظار (توازن بين البيع والشراء)",
        "r_ema_bull": "تقاطع إيجابي للمتوسطات (EMA 9 أعلى من EMA 21) يدعم الاتجاه الصاعد.",
        "r_ema_bear": "تقاطع سلبي للمتوسطات (EMA 9 أقل من EMA 21) يشير لضغط بيعي.",
        "r_rsi_os": "مؤشر RSI عند ({val}) في منطقة تشبع بيعي (فرصة ارتداد).",
        "r_rsi_ob": "مؤشر RSI عند ({val}) في منطقة تشبع شرائي (احتمال جني أرباح).",
        "r_rsi_bull": "مؤشر RSI عند ({val}) يعكس زخماً شرائياً إيجابياً.",
        "r_rsi_bear": "مؤشر RSI عند ({val}) يعكس ضعفاً نسبياً في الزخم.",
        "r_macd_bull": "مؤشر الماكد (MACD) أعلى من خط الإشارة (زخم صاعد).",
        "r_macd_bear": "مؤشر الماكد (MACD) أدنى من خط الإشارة (زخم هابط).",
        "r_pe_bull": "مكرر الربحية ({val}) يعتبر جذاباً وعادلاً مالياً.",
        "r_pe_bear": "مكرر الربحية ({val}) مرتفع نسبياً مما يزيد المخاطرة.",
        "r_mkt_bull": "{idx} مرتفع بنسبة ({val}) مما يدعم معنويات السوق.",
        "r_mkt_bear": "{idx} متراجع بنسبة ({val}) مما يضغط على الأسهم.",
        "sar": "ر.س"
    },
    "en": {
        "title": "📈 Financial, Technical Analysis & AI Advisory Dashboard",
        "market_header": "🌍 Market & Watchlist",
        "select_market": "Select Market:",
        "saudi_market": "Saudi Market (Tadawul)",
        "us_market": "US Market",
        "select_stock": "Select Stock:",
        "add_del_exp": "➕ Add / 🗑️ Remove Stock",
        "new_symbol": "New Ticker (e.g., 1180 or AMZN):",
        "new_label": "Stock Name (Optional):",
        "add_btn": "Add to Watchlist",
        "added_msg": "Added",
        "del_btn": "Delete",
        "min_one_stock": "At least one stock must remain in the list.",
        "chart_settings": "⚙️ Chart & Refresh Settings",
        "timeframe": "Candle Timeframe",
        "refresh": "Auto-Refresh Every (Minutes):",
        "portfolio_header": "💼 Portfolio Tracker (Selected Stock)",
        "shares_qty": "Shares Owned:",
        "buy_price": "Average Buy Price:",
        "no_data": "Insufficient data found. Check the ticker symbol or try another timeframe.",
        "na": "N/A",
        "current_price": "Current Price",
        "rsi_label": "RSI (14)",
        "pe_label": "P/E Ratio",
        "div_label": "Dividend Yield",
        "tab_chart": "📊 Chart, Indicators & Portfolio",
        "tab_report": "📑 Full Report, Advice & Probabilities",
        "portfolio_summary": "💼 Your Position Summary in",
        "total_cost": "Total Cost",
        "market_value": "Current Market Value",
        "pnl": "Unrealized P&L",
        "chart_title": "Live Chart for",
        "vol_title": "Trading Volume",
        "rsi_title": "Relative Strength Index (RSI 14)",
        "macd_title": "MACD Indicator",
        "price_trace": "Price",
        "vol_trace": "Volume",
        "report_header": "📑 Analytical Report & Advisory for",
        "suggested_decision": "Suggested Action:",
        "prob_header": "⚖️ Probability Meter (Buy vs. Sell)",
        "buy_prob": "Buy / Upside Probability",
        "sell_prob": "Sell / Downside Probability",
        "market_read": "🌍 Broad Market Overview",
        "tasi_name": "Saudi All Share Index (TASI)",
        "sp500_name": "US Market Index (S&P 500)",
        "market_pos": "Broad market sentiment is positive, supporting bullish momentum.",
        "market_neg": "Market is experiencing selling pressure; caution and staged entries are advised.",
        "market_na": "Market index data is currently unavailable.",
        "fin_summary": "💰 Fundamental Summary",
        "eps_label": "Earnings Per Share (EPS)",
        "range_52w": "52-Week Range",
        "from_to": "From `{low}` to `{high}`",
        "bull_header": "🟢 Bullish Factors (Buy)",
        "bear_header": "🔴 Bearish Factors (Sell / Caution)",
        "no_bull": "No strong bullish signals currently.",
        "no_bear": "No strong bearish signals currently.",
        "levels_header": "🎯 Support, Resistance & Practical Advice",
        "res_1": "Near Resistance (Target)",
        "pivot": "Pivot Point",
        "sup_1": "Near Support (Accumulation)",
        "stop_loss": "Suggested Stop-Loss",
        "advice_header": "💡 Tailored Advice:",
        "long_term": "**Long-Term Investor:** Trading at `{price}` with `{div}` dividend yield and `{pe}` P/E. ",
        "long_bull": "Gradual accumulation or holding is favored.",
        "long_bear": "Patience is advised; watch for price stability near support.",
        "short_term": "**Short-Term Trader:** ",
        "short_bull": "Momentum is positive; consider buying pullbacks near `{sup}` or a breakout above `{res}` with a stop-loss below `{sl}`.",
        "short_bear": "Avoid entering with full capital now; wait for confirmed support above `{sup}`.",
        "disclaimer": "⚠️ Disclaimer: This report is auto-generated from technical and financial data for informational purposes only and is not binding financial advice.",
        "verdict_strong_buy": "🟢 Strong Buy (Bullish edge is clear)",
        "verdict_buy": "🟢 Gradual Buy / Hold (Positive bias)",
        "verdict_strong_sell": "🔴 Sell / Reduce Exposure (Bearish edge is clear)",
        "verdict_sell": "🟠 Caution / Partial Profit-Taking (Negative bias)",
        "verdict_neutral": "🟡 Neutral / Wait (Balanced buy & sell signals)",
        "r_ema_bull": "Bullish EMA crossover (EMA 9 above EMA 21) supports an uptrend.",
        "r_ema_bear": "Bearish EMA crossover (EMA 9 below EMA 21) indicates selling pressure.",
        "r_rsi_os": "RSI at ({val}) is oversold (potential rebound).",
        "r_rsi_ob": "RSI at ({val}) is overbought (possible profit-taking).",
        "r_rsi_bull": "RSI at ({val}) reflects healthy bullish momentum.",
        "r_rsi_bear": "RSI at ({val}) reflects relatively weak momentum.",
        "r_macd_bull": "MACD is above the Signal line (bullish momentum).",
        "r_macd_bear": "MACD is below the Signal line (bearish momentum).",
        "r_pe_bull": "P/E ratio ({val}) looks fundamentally attractive and fair.",
        "r_pe_bear": "P/E ratio ({val}) is relatively high, increasing valuation risk.",
        "r_mkt_bull": "{idx} is up ({val}), supporting positive market sentiment.",
        "r_mkt_bear": "{idx} is down ({val}), weighing on equities.",
        "sar": "SAR"
    }
}[lang]

st.title(T["title"])

# تهيئة قوائم المتابعة الافتراضية لكل سوق (بمفاتيح ثابتة SA و US)
if "watchlists" not in st.session_state:
    st.session_state.watchlists = {
        "SA": {
            "Aramco / أرامكو (2222)": "2222.SR",
            "Al Rajhi / الراجحي (1120)": "1120.SR",
            "SABIC / سابك (2010)": "2010.SR",
            "STC / إس تي سي (7010)": "7010.SR",
        },
        "US": {
            "Apple (AAPL)": "AAPL",
            "NVIDIA (NVDA)": "NVDA",
            "Tesla (TSLA)": "TSLA",
            "Microsoft (MSFT)": "MSFT",
        }
    }

# ---------------------------------------------------------
# القائمة الجانبية: السوق وقائمة المتابعة والإعدادات والمحفظة
# ---------------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.header(T["market_header"])
market_options = {"SA": T["saudi_market"], "US": T["us_market"]}
market_key = st.sidebar.radio(
    T["select_market"],
    options=["SA", "US"],
    format_func=lambda x: market_options[x]
)
current_list = st.session_state.watchlists[market_key]

selected_name = st.sidebar.selectbox(T["select_stock"], list(current_list.keys()))
ticker = current_list[selected_name]

with st.sidebar.expander(T["add_del_exp"]):
    new_symbol = st.text_input(T["new_symbol"]).strip().upper()
    new_label = st.text_input(T["new_label"]).strip()

    if st.button(T["add_btn"]):
        if new_symbol:
            formatted_ticker = new_symbol if (market_key != "SA" or new_symbol.endswith(".SR")) else f"{new_symbol}.SR"
            display_name = f"{new_label} ({new_symbol})" if new_label else new_symbol
            st.session_state.watchlists[market_key][display_name] = formatted_ticker
            st.success(f"{T['added_msg']} {display_name}")
            st.rerun()

    st.markdown("---")
    if len(current_list) > 1:
        if st.button(f"{T['del_btn']} ({selected_name})"):
            del st.session_state.watchlists[market_key][selected_name]
            st.rerun()
    else:
        st.caption(T["min_one_stock"])

st.sidebar.markdown("---")
st.sidebar.header(T["chart_settings"])
timeframe = st.sidebar.selectbox(T["timeframe"], ["1m", "2m", "5m", "15m", "1d"], index=4)
refresh_min = st.sidebar.selectbox(T["refresh"], [1, 3, 5], index=0)

st.sidebar.markdown("---")
st.sidebar.header(T["portfolio_header"])
shares_qty = st.sidebar.number_input(T["shares_qty"], min_value=0, value=0, step=10)
buy_price = st.sidebar.number_input(T["buy_price"], min_value=0.0, value=0.0, step=0.10, format="%.2f")

st_autorefresh(interval=refresh_min * 60 * 1000, key="datarefresh")

period_map = {"1m": "5d", "2m": "5d", "5m": "5d", "15m": "1mo", "1d": "6mo"}

# ---------------------------------------------------------
# جلب بيانات السهم والمؤشر العام
# ---------------------------------------------------------
stock = yf.Ticker(ticker)
df = stock.history(period=period_map[timeframe], interval=timeframe)
df = df.dropna(subset=['Close'])

index_symbol = "^TASI.SR" if market_key == "SA" else "^GSPC"
index_name = T["tasi_name"] if market_key == "SA" else T["sp500_name"]
market_change_pct = 0.0
market_price = None

try:
    idx_df = yf.Ticker(index_symbol).history(period="5d", interval="1d").dropna(subset=['Close'])
    if len(idx_df) >= 2:
        market_price = idx_df['Close'].iloc[-1]
        market_prev = idx_df['Close'].iloc[-2]
        market_change_pct = ((market_price - market_prev) / market_prev) * 100
except Exception:
    pass

if df.empty or len(df) < 2:
    st.error(T["no_data"])
else:
    info = stock.info
    raw_currency = info.get('currency', 'SAR' if ticker.endswith('.SR') else 'USD')
    currency_symbol = T["sar"] if raw_currency == "SAR" else ("$" if raw_currency == "USD" else raw_currency)

    # حساب المؤشرات الفنية
    df['RSI'] = RSIIndicator(close=df['Close'], window=14).rsi()
    df['EMA9'] = EMAIndicator(close=df['Close'], window=9).ema_indicator()
    df['EMA21'] = EMAIndicator(close=df['Close'], window=21).ema_indicator()

    macd_ind = MACD(close=df['Close'])
    df['MACD'] = macd_ind.macd()
    df['MACD_Signal'] = macd_ind.macd_signal()
    df['MACD_Hist'] = macd_ind.macd_diff()

    last_row = df.iloc[-1]
    prev_row = df.iloc[-2]
    current_price = last_row['Close']
    price_change = current_price - prev_row['Close']
    price_change_pct = (price_change / prev_row['Close']) * 100

    # الدعم والمقاومة
    recent_df = df.tail(20)
    resistance_1 = recent_df['High'].max()
    support_1 = recent_df['Low'].min()
    pivot = (last_row['High'] + last_row['Low'] + current_price) / 3
    stop_loss = support_1 * 0.985

    # البيانات المالية
    pe_val = info.get('trailingPE')
    pe_text = f"{pe_val:.2f}" if isinstance(pe_val, (int, float)) else T["na"]

    div_val = info.get('dividendYield')
    if isinstance(div_val, (int, float)):
        div_pct = div_val * 100 if div_val < 1 else div_val
        div_text = f"{div_pct:.2f}%"
    else:
        div_text = T["na"]

    eps_val = info.get('trailingEps')
    eps_text = f"{eps_val:.2f} {currency_symbol}" if isinstance(eps_val, (int, float)) else T["na"]
    high_52w = info.get('fiftyTwoWeekHigh')
    low_52w = info.get('fiftyTwoWeekLow')
    rsi_val = last_row['RSI']
    rsi_text = f"{rsi_val:.1f}" if pd.notna(rsi_val) else T["na"]

    # ---------------------------------------------------------
    # محرك الاحتمالات والتوصية
    # ---------------------------------------------------------
    buy_score = 50
    reasons_bull = []
    reasons_bear = []

    if pd.notna(last_row['EMA9']) and pd.notna(last_row['EMA21']):
        if last_row['EMA9'] > last_row['EMA21']:
            buy_score += 15
            reasons_bull.append(T["r_ema_bull"])
        else:
            buy_score -= 15
            reasons_bear.append(T["r_ema_bear"])

    if pd.notna(rsi_val):
        if rsi_val < 30:
            buy_score += 15
            reasons_bull.append(T["r_rsi_os"].format(val=f"{rsi_val:.1f}"))
        elif rsi_val > 70:
            buy_score -= 15
            reasons_bear.append(T["r_rsi_ob"].format(val=f"{rsi_val:.1f}"))
        elif 50 <= rsi_val <= 70:
            buy_score += 5
            reasons_bull.append(T["r_rsi_bull"].format(val=f"{rsi_val:.1f}"))
        else:
            buy_score -= 5
            reasons_bear.append(T["r_rsi_bear"].format(val=f"{rsi_val:.1f}"))

    if pd.notna(last_row['MACD']) and pd.notna(last_row['MACD_Signal']):
        if last_row['MACD'] > last_row['MACD_Signal']:
            buy_score += 10
            reasons_bull.append(T["r_macd_bull"])
        else:
            buy_score -= 10
            reasons_bear.append(T["r_macd_bear"])

    if isinstance(pe_val, (int, float)) and 0 < pe_val < 18:
        buy_score += 5
        reasons_bull.append(T["r_pe_bull"].format(val=f"{pe_val:.2f}"))
    elif isinstance(pe_val, (int, float)) and pe_val > 35:
        buy_score -= 5
        reasons_bear.append(T["r_pe_bear"].format(val=f"{pe_val:.2f}"))

    if market_change_pct > 0.2:
        buy_score += 5
        reasons_bull.append(T["r_mkt_bull"].format(idx=index_name, val=f"{market_change_pct:+.2f}%"))
    elif market_change_pct < -0.2:
        buy_score -= 5
        reasons_bear.append(T["r_mkt_bear"].format(idx=index_name, val=f"{market_change_pct:+.2f}%"))

    buy_prob = max(5, min(95, int(buy_score)))
    sell_prob = 100 - buy_prob

    if buy_prob >= 70:
        verdict, verdict_color = T["verdict_strong_buy"], "success"
    elif buy_prob >= 55:
        verdict, verdict_color = T["verdict_buy"], "success"
    elif buy_prob <= 30:
        verdict, verdict_color = T["verdict_strong_sell"], "error"
    elif buy_prob <= 45:
        verdict, verdict_color = T["verdict_sell"], "warning"
    else:
        verdict, verdict_color = T["verdict_neutral"], "info"

    # البطاقات العلوية
    col1, col2, col3, col4 = st.columns(4)
    col1.metric(T["current_price"], f"{current_price:.2f} {currency_symbol}", f"{price_change:+.2f} ({price_change_pct:+.2f}%)")
    col2.metric(T["rsi_label"], rsi_text)
    col3.metric(T["pe_label"], pe_text)
    col4.metric(T["div_label"], div_text)

    tab1, tab2 = st.tabs([T["tab_chart"], T["tab_report"]])

    # ================= التبويب الأول: الشارت والمحفظة =================
    with tab1:
        if shares_qty > 0 and buy_price > 0:
            st.subheader(f"{T['portfolio_summary']} {ticker}")
            total_cost = shares_qty * buy_price
            current_value = shares_qty * current_price
            pnl = current_value - total_cost
            pnl_pct = (pnl / total_cost) * 100

            p_col1, p_col2, p_col3 = st.columns(3)
            p_col1.metric(T["total_cost"], f"{total_cost:,.2f} {currency_symbol}")
            p_col2.metric(T["market_value"], f"{current_value:,.2f} {currency_symbol}")
            p_col3.metric(T["pnl"], f"{pnl:,.2f} {currency_symbol}", f"{pnl_pct:+.2f}%")
            st.markdown("---")

        fig = make_subplots(
            rows=4, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.04,
            row_heights=[0.50, 0.15, 0.17, 0.18],
            subplot_titles=(
                f"{T['chart_title']} {ticker} ({currency_symbol})",
                T["vol_title"],
                T["rsi_title"],
                T["macd_title"]
            )
        )

        fig.add_trace(go.Candlestick(
            x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'], name=T["price_trace"]
        ), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['EMA9'], line=dict(color='blue', width=1.5), name="EMA 9"), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['EMA21'], line=dict(color='orange', width=1.5), name="EMA 21"), row=1, col=1)

        vol_colors = ['green' if c >= o else 'red' for c, o in zip(df['Close'], df['Open'])]
        fig.add_trace(go.Bar(x=df.index, y=df['Volume'], marker_color=vol_colors, name=T["vol_trace"], opacity=0.7), row=2, col=1)

        fig.add_trace(go.Scatter(x=df.index, y=df['RSI'], line=dict(color='purple', width=1.5), name="RSI"), row=3, col=1)
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=3, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=3, col=1)

        hist_colors = ['green' if val >= 0 else 'red' for val in df['MACD_Hist'].fillna(0)]
        fig.add_trace(go.Bar(x=df.index, y=df['MACD_Hist'], marker_color=hist_colors, name="MACD Hist", opacity=0.5), row=4, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['MACD'], line=dict(color='blue', width=1.5), name="MACD"), row=4, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['MACD_Signal'], line=dict(color='orange', width=1.5), name="Signal"), row=4, col=1)

        fig.update_layout(height=900, xaxis_rangeslider_visible=False, showlegend=True)
        st.plotly_chart(fig, use_container_width=True)

    # ================= التبويب الثاني: التقرير والمشورة =================
    with tab2:
        st.header(f"{T['report_header']} {selected_name}")

        if verdict_color == "success":
            st.success(f"### {T['suggested_decision']} {verdict}")
        elif verdict_color == "error":
            st.error(f"### {T['suggested_decision']} {verdict}")
        elif verdict_color == "warning":
            st.warning(f"### {T['suggested_decision']} {verdict}")
        else:
            st.info(f"### {T['suggested_decision']} {verdict}")

        st.subheader(T["prob_header"])
        prob_col1, prob_col2 = st.columns(2)
        prob_col1.metric(T["buy_prob"], f"{buy_prob}%")
        prob_col2.metric(T["sell_prob"], f"{sell_prob}%")
        st.progress(buy_prob / 100)

        st.markdown("---")

        c_market, c_fin = st.columns(2)
        with c_market:
            st.subheader(T["market_read"])
            if market_price:
                st.metric(index_name, f"{market_price:,.2f}", f"{market_change_pct:+.2f}%")
                st.write(T["market_pos"] if market_change_pct > 0 else T["market_neg"])
            else:
                st.write(T["market_na"])

        with c_fin:
            st.subheader(T["fin_summary"])
            st.write(f"- **{T['pe_label']}:** {pe_text}")
            st.write(f"- **{T['eps_label']}:** {eps_text}")
            st.write(f"- **{T['div_label']}:** {div_text}")
            if high_52w and low_52w:
                st.write(f"- **{T['range_52w']}:** " + T["from_to"].format(
                    low=f"{low_52w:.2f}", high=f"{high_52w:.2f} {currency_symbol}"
                ))

        st.markdown("---")

        c_bull, c_bear = st.columns(2)
        with c_bull:
            st.subheader(T["bull_header"])
            if reasons_bull:
                for r in reasons_bull:
                    st.write(f"- {r}")
            else:
                st.write(f"- {T['no_bull']}")

        with c_bear:
            st.subheader(T["bear_header"])
            if reasons_bear:
                for r in reasons_bear:
                    st.write(f"- {r}")
            else:
                st.write(f"- {T['no_bear']}")

        st.markdown("---")

        st.subheader(T["levels_header"])
        lv1, lv2, lv3, lv4 = st.columns(4)
        lv1.metric(T["res_1"], f"{resistance_1:.2f} {currency_symbol}")
        lv2.metric(T["pivot"], f"{pivot:.2f} {currency_symbol}")
        lv3.metric(T["sup_1"], f"{support_1:.2f} {currency_symbol}")
        lv4.metric(T["stop_loss"], f"{stop_loss:.2f} {currency_symbol}")

        st.markdown(f"#### {T['advice_header']}")
        st.write(
            "- " + T["long_term"].format(
                price=f"{current_price:.2f} {currency_symbol}", div=div_text, pe=pe_text
            ) + (T["long_bull"] if buy_prob >= 50 else T["long_bear"])
        )
        st.write(
            "- " + T["short_term"] + (
                T["short_bull"].format(
                    sup=f"{support_1:.2f}", res=f"{resistance_1:.2f}", sl=f"{stop_loss:.2f} {currency_symbol}"
                )
                if buy_prob >= 55
                else T["short_bear"].format(sup=f"{support_1:.2f} {currency_symbol}")
            )
        )
        st.caption(T["disclaimer"])
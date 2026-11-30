import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="الأدوات والتطبيقات الإضافية", layout="wide")
st.title("🧰 مركز التطبيقات والأدوات الإضافية")

# تقسيم التطبيقات الستة إلى تبويبات منظمة
tab_gdp, tab_movies, tab_chat, tab_qa, tab_tickets, tab_inv = st.tabs([
    "🌍 GDP Dashboard",
    "🎬 Movies Dataset",
    "🤖 Chatbot",
    "📄 Document QA",
    "🎫 Support Tickets",
    "📦 Inventory Tracker"
])

# ---------------------------------------------------------
# 1. GDP Dashboard (لوحة الناتج المحلي الإجمالي)
# ---------------------------------------------------------
with tab_gdp:
    st.subheader("🌍 لوحة الناتج المحلي الإجمالي (GDP Dashboard)")
    gdp_data = pd.DataFrame({
        "السنة": [2020, 2021, 2022, 2023, 2024, 2025] * 3,
        "الدولة": ["السعودية"] * 6 + ["أمريكا"] * 6 + ["الإمارات"] * 6,
        "الناتج المحلي (تريليون $)": [
            0.70, 0.83, 1.11, 1.07, 1.10, 1.15,
            21.06, 23.32, 25.46, 27.36, 28.78, 29.80,
            0.35, 0.41, 0.51, 0.50, 0.53, 0.56
        ]
    })
    countries = st.multiselect("اختر الدول:", gdp_data["الدولة"].unique(), default=["السعودية", "الإمارات"])
    filtered_gdp = gdp_data[gdp_data["الدولة"].isin(countries)]
    fig_gdp = px.line(filtered_gdp, x="السنة", y="الناتج المحلي (تريليون $)", color="الدولة", markers=True)
    st.plotly_chart(fig_gdp, use_container_width=True)

# ---------------------------------------------------------
# 2. Movies Dataset (تحليل بيانات الأفلام)
# ---------------------------------------------------------
with tab_movies:
    st.subheader("🎬 مستكشف بيانات الأفلام (Movies Dataset)")
    movies_df = pd.DataFrame({
        "الفيلم": ["Inception", "Interstellar", "The Dark Knight", "Avatar", "Oppenheimer", "Dune"],
        "النوع": ["Sci-Fi", "Sci-Fi", "Action", "Sci-Fi", "Drama", "Sci-Fi"],
        "السنة": [2010, 2014, 2008, 2009, 2023, 2021],
        "التقييم": [8.8, 8.7, 9.0, 7.9, 8.4, 8.0],
        "الإيرادات (مليون $)": [836, 731, 1006, 2923, 976, 407]
    })
    genre = st.selectbox("تصفية حسب النوع:", ["الكل"] + list(movies_df["النوع"].unique()))
    m_filtered = movies_df if genre == "الكل" else movies_df[movies_df["النوع"] == genre]
    st.dataframe(m_filtered, use_container_width=True)
    st.plotly_chart(px.bar(m_filtered, x="الفيلم", y="الإيرادات (مليون $)", color="التقييم"), use_container_width=True)

# ---------------------------------------------------------
# 3. LLM App: Chatbot (محادثة ذكية)
# ---------------------------------------------------------
with tab_chat:
    st.subheader("🤖 المساعد الذكي (Chatbot)")
    if "messages" not in st.session_state:
        st.session_state.messages = [{"role": "assistant", "content": "مرحباً! كيف يمكنني مساعدتك اليوم؟"}]

    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).write(msg["content"])

    if prompt := st.chat_input("اكتب رسالتك هنا..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.chat_message("user").write(prompt)
        reply = f"تم استلام سؤالك: '{prompt}'. (لربط الردود بالذكاء الاصطناعي الحقيقي، يمكنك إضافة مفتاح Gemini أو OpenAI API لاحقاً)."
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.chat_message("assistant").write(reply)

# ---------------------------------------------------------
# 4. LLM App: Document QA (الأسئلة والأجوبة على المستندات)
# ---------------------------------------------------------
with tab_qa:
    st.subheader("📄 البحث والأسئلة في المستندات (Document QA)")
    uploaded_file = st.file_uploader("ارفع ملفاً نصياً (.txt أو .md):", type=["txt", "md"])
    if uploaded_file:
        text_content = uploaded_file.read().decode("utf-8", errors="ignore")
        st.text_area("محتوى الملف:", text_content, height=150)
        question = st.text_input("ابحث عن كلمة أو عبارة داخل المستند:")
        if question:
            matches = [line for line in text_content.splitlines() if question.lower() in line.lower()]
            if matches:
                st.success(f"تم العثور على {len(matches)} نتائج:")
                for m in matches:
                    st.write(f"- {m}")
            else:
                st.warning("لم يتم العثور على تطابق في المستند.")

# ---------------------------------------------------------
# 5. Tool: Support Tickets (نظام تذاكر الدعم الفني)
# ---------------------------------------------------------
with tab_tickets:
    st.subheader("🎫 نظام تذاكر الدعم الفني (Support Tickets)")
    if "tickets" not in st.session_state:
        st.session_state.tickets = pd.DataFrame([
            {"رقم التذكرة": "TK-101", "المشكلة": "تأخر تحديث البيانات", "الأولوية": "عالية", "الحالة": "مفتوحة"},
            {"رقم التذكرة": "TK-102", "المشكلة": "طلب إضافة سهم جديد", "الأولوية": "متوسطة", "الحالة": "قيد المعالجة"}
        ])

    with st.form("new_ticket"):
        issue = st.text_input("وصف المشكلة:")
        priority = st.selectbox("الأولوية:", ["منخفضة", "متوسطة", "عالية"])
        if st.form_submit_button("إرسال التذكرة") and issue:
            new_id = f"TK-{101 + len(st.session_state.tickets)}"
            new_row = pd.DataFrame([{"رقم التذكرة": new_id, "المشكلة": issue, "الأولوية": priority, "الحالة": "مفتوحة"}])
            st.session_state.tickets = pd.concat([st.session_state.tickets, new_row], ignore_index=True)
            st.success(f"تم فتح التذكرة {new_id}")

    st.session_state.tickets = st.data_editor(st.session_state.tickets, use_container_width=True, num_rows="dynamic")

# ---------------------------------------------------------
# 6. Tool: Inventory Tracker (متتبع المخزون)
# ---------------------------------------------------------
with tab_inv:
    st.subheader("📦 متتبع المخزون (Inventory Tracker)")
    if "inventory" not in st.session_state:
        st.session_state.inventory = pd.DataFrame([
            {"المنتج": "لابتوب ماك بوك", "الكمية": 15, "السعر (ر.س)": 5500},
            {"المنتج": "شاشة 4K", "الكمية": 8, "السعر (ر.س)": 1800},
            {"المنتج": "لوحة مفاتيح", "الكمية": 30, "السعر (ر.س)": 250}
        ])

    st.info("يمكنك تعديل الكميات والأسعار أو إضافة صفوف جديدة مباشرة داخل الجدول:")
    edited_inv = st.data_editor(st.session_state.inventory, use_container_width=True, num_rows="dynamic")
    st.session_state.inventory = edited_inv
    total_val = (edited_inv["الكمية"].fillna(0) * edited_inv["السعر (ر.س)"].fillna(0)).sum()
    st.metric("إجمالي قيمة المخزون الحالي", f"{total_val:,.2f} ر.س")
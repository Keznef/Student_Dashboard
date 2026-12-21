import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------------------------------
# Бет параметрлері
# ---------------------------------------------------------
st.set_page_config(
    page_title="Student Performance",
    page_icon="🎓",
    layout="wide"
)

# Дизайн: CSS стильдері
st.markdown(
    """
    <style>
    .main-title {
        background: linear-gradient(90deg, #0F9D58, #00A6A6);
        color: white;
        padding: 18px 24px;
        border-radius: 14px;
        font-size: 32px;
        font-weight: 700;
        margin-bottom: 6px;
    }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #CDEBD9;
        border-left: 6px solid #0F9D58;
        border-radius: 12px;
        padding: 12px 16px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown(
    '<div class="main-title">🎓 STUDENT PERFORMANCE DASHBOARD</div>',
    unsafe_allow_html=True
)
st.caption("Студенттердің оқу үлгерімін аналитикалық талдау")
st.divider()

COLORS = ["#0F9D58", "#00A6A6", "#F4B400", "#DB4437", "#4285F4"]


# Балды әріптік бағаға айналдыру функциясы
def letter_grade(score):
    if score >= 90:
        return "A (өте жақсы)"
    elif score >= 75:
        return "B (жақсы)"
    elif score >= 50:
        return "C (қанағаттанарлық)"
    else:
        return "F (қанағаттанарлықсыз)"


# ---------------------------------------------------------
# CSV файл жүктеу
# ---------------------------------------------------------
uploaded_file = st.file_uploader(
    "📂 CSV файлын жүктеңіз",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Жұмысты бастау үшін CSV файлын жүктеңіз.")
    st.write("Dashboard студенттердің бағаларын автоматты түрде талдайды.")
    st.stop()

df = pd.read_csv(uploaded_file)

# Деректерді тексеру
required_columns = ["date", "student", "group", "subject", "score", "attendance"]
if not all(col in df.columns for col in required_columns):
    st.error("CSV файлында қажетті бағандар жоқ!")
    st.stop()

# Деректерді Pandas көмегімен өңдеу
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["score"] = pd.to_numeric(df["score"], errors="coerce")
df["attendance"] = pd.to_numeric(df["attendance"], errors="coerce")
df = df.dropna(subset=required_columns)
df = df[df["score"].between(0, 100) & df["attendance"].between(0, 100)].copy()

if df.empty:
    st.warning("Талдауға жарамды деректер жоқ!")
    st.stop()

# Жаңа баған: әріптік баға
df["grade"] = df["score"].apply(letter_grade)

# ---------------------------------------------------------
# Сүзгілер
# ---------------------------------------------------------
st.sidebar.header("🔎 Сүзгі параметрлері")

groups = st.sidebar.multiselect(
    "Топты таңдаңыз",
    df["group"].unique(),
    default=df["group"].unique()
)

subjects = st.sidebar.multiselect(
    "Пәнді таңдаңыз",
    df["subject"].unique(),
    default=df["subject"].unique()
)

filtered_df = df[
    (df["group"].isin(groups)) &
    (df["subject"].isin(subjects))
]

if filtered_df.empty:
    st.warning("Таңдалған сүзгілер бойынша дерек жоқ!")
    st.stop()

# ---------------------------------------------------------
# KPI көрсеткіштері (4 дана)
# ---------------------------------------------------------
average_score = filtered_df["score"].mean()
student_count = filtered_df["student"].nunique()
pass_rate = (filtered_df["score"] >= 50).mean() * 100
average_attendance = filtered_df["attendance"].mean()

st.subheader("📈 Негізгі көрсеткіштер")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Орташа балл", f"{average_score:.1f}")
col2.metric("Студенттер саны", student_count)
col3.metric("Сәтті тапсыру", f"{pass_rate:.0f}%")
col4.metric("Орташа қатысу", f"{average_attendance:.0f}%")

st.divider()

# ---------------------------------------------------------
# Диаграммалар
# ---------------------------------------------------------
st.subheader("📊 Үлгерім аналитикасы")
left, right = st.columns(2)

# 1) Бағандық диаграмма: пәндер бойынша орташа балл
with left:
    subject_data = (
        filtered_df.groupby("subject")["score"]
        .mean()
        .round(1)
        .reset_index()
    )
    fig1 = px.bar(
        subject_data,
        x="subject",
        y="score",
        color="subject",
        color_discrete_sequence=COLORS,
        title="Пәндер бойынша орташа балл",
        labels={"subject": "Пән", "score": "Орташа балл"}
    )
    st.plotly_chart(fig1)

# 2) Дөңгелек диаграмма: бағалардың үлесі
with right:
    grade_data = filtered_df["grade"].value_counts().reset_index()
    grade_data.columns = ["grade", "count"]
    fig2 = px.pie(
        grade_data,
        names="grade",
        values="count",
        title="Бағалардың бөлінуі",
        hole=0.4,
        color_discrete_sequence=COLORS
    )
    st.plotly_chart(fig2)

# 3) Нүктелік диаграмма: қатысу мен балл байланысы
st.subheader("🔗 Қатысу мен балл байланысы")
fig3 = px.scatter(
    filtered_df,
    x="attendance",
    y="score",
    color="group",
    hover_name="student",
    hover_data=["subject"],
    color_discrete_sequence=COLORS,
    title="Сабаққа қатысу (%) және балл",
    labels={"attendance": "Қатысу (%)", "score": "Балл", "group": "Топ"}
)
st.plotly_chart(fig3)

# 4) Сызықтық диаграмма: топтардың емтихан күндері бойынша орташа баллы
st.subheader("📅 Үлгерім динамикасы")
daily_data = (
    filtered_df.groupby(["date", "group"])["score"]
    .mean()
    .reset_index()
)
fig4 = px.line(
    daily_data,
    x="date",
    y="score",
    color="group",
    markers=True,
    color_discrete_sequence=COLORS,
    title="Емтихан күндері бойынша орташа балл",
    labels={"date": "Күні", "score": "Орташа балл", "group": "Топ"}
)
st.plotly_chart(fig4)

# ---------------------------------------------------------
# Үздік студенттер
# ---------------------------------------------------------
student_avg = (
    filtered_df.groupby(["student", "group"])["score"]
    .mean()
    .round(1)
    .sort_values(ascending=False)
    .reset_index()
)
student_avg.columns = ["Студент", "Топ", "Орташа балл"]

st.subheader("🏆 Үздік студент")
best = student_avg.iloc[0]
st.success(f"{best['Студент']} ({best['Топ']}) — орташа балл {best['Орташа балл']}")

left2, right2 = st.columns(2)
with left2:
    st.write("**Үздік 3 студент**")
    st.dataframe(student_avg.head(3), hide_index=True)
with right2:
    st.write("**Назар аудару керек студенттер (орташа балл < 60)**")
    st.dataframe(student_avg[student_avg["Орташа балл"] < 60], hide_index=True)

# ---------------------------------------------------------
# Толық кесте және CSV жүктеп алу
# ---------------------------------------------------------
st.subheader("📋 Деректер кестесі")
st.dataframe(filtered_df)

csv = filtered_df.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    label="⬇️ Талдау нәтижесін жүктеу",
    data=csv,
    file_name="student_analysis.csv",
    mime="text/csv"
)

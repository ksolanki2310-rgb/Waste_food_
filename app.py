
import streamlit as st
import pandas as pd
import sqlite3
from datetime import date

st.set_page_config(
    page_title="SmartMess AI",
    page_icon="🍃",
    layout="wide"
)

# Database
def get_connection():
    return sqlite3.connect("smartmess.db")

with get_connection() as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_date TEXT,
            students INTEGER,
            meal TEXT,
            special TEXT,
            prepared REAL,
            consumed REAL
        )
    """)

# Styling
st.markdown("""
<style>
.stApp {background: #F4F8F5;}
[data-testid="stSidebar"] {background: #153D2C;}
[data-testid="stSidebar"] * {color: white;}
.hero {
    background: linear-gradient(120deg, #153D2C, #36815A);
    padding: 28px; border-radius: 18px; color: white;
}
.hero h1 {color: white;}
.card {
    background: white; padding: 20px; border-radius: 14px;
    border: 1px solid #DCE9DF; min-height: 115px;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🍃 SmartMess AI")
st.sidebar.caption("Smart Food Management")
page = st.sidebar.radio(
    "NAVIGATION",
    ["Dashboard", "Daily Entry", "Food Prediction", "Analytics", "History"]
)

def load_data():
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT * FROM records ORDER BY record_date DESC, id DESC",
            conn
        )

df = load_data()

# DASHBOARD
if page == "Dashboard":
    st.markdown("""
    <div class="hero">
        <h1>🍃 SmartMess AI Dashboard</h1>
        <p>Reduce food waste through smarter food planning.</p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📊 Mess Overview")

    if df.empty:
        st.info("No records available. Open Daily Entry to add your first record.")
    else:
        latest_date = df["record_date"].max()
        latest = df[df["record_date"] == latest_date]

        students = int(latest["students"].max())
        prepared = latest["prepared"].sum()
        consumed = latest["consumed"].sum()
        wasted = prepared - consumed
        waste_pct = wasted / prepared * 100 if prepared > 0 else 0

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("👥 Students Present", students)
        c2.metric("🍲 Food Prepared", f"{prepared:.1f} kg")
        c3.metric("🥗 Food Consumed", f"{consumed:.1f} kg")
        c4.metric("♻️ Food Waste", f"{wasted:.1f} kg")

        st.caption(f"Latest recorded date: {latest_date}")
        st.subheader("Waste Status")
        st.progress(min(waste_pct / 100, 1.0))
        st.write(f"Food waste: **{waste_pct:.1f}%**")

        st.subheader("Latest Meal Records")
        st.dataframe(latest, use_container_width=True, hide_index=True)

        st.subheader("💡 Recommendation")
        if waste_pct > 15:
            st.warning("Review meal quantities and attendance before preparing food.")
        else:
            st.success("Continue monitoring daily food preparation and leftovers.")

# DAILY ENTRY
elif page == "Daily Entry":
    st.title("📝 Daily Mess Entry")
    st.write("Enter the actual details for each meal.")

    with st.form("entry_form"):
        record_date = st.date_input("Date", value=date.today())
        students = st.number_input("Students Present", 1, 2000, 200)
        meal = st.selectbox(
            "Meal Type", ["breakfast", "lunch", "snacks", "dinner"]
        )
        special = st.selectbox("Special Dish?", ["no", "yes"])
        prepared = st.number_input("Food Prepared (kg)", 0.1, 5000.0, 200.0)
        consumed = st.number_input("Food Actually Consumed (kg)", 0.0, 5000.0, 180.0)
        submit = st.form_submit_button("Save Record")

    if submit:
        if consumed > prepared:
            st.error("Consumed quantity cannot exceed prepared quantity.")
        else:
            with get_connection() as conn:
                conn.execute("""
                    INSERT INTO records
                    (record_date, students, meal, special, prepared, consumed)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    str(record_date), students, meal, special, prepared, consumed
                ))
            st.success("Record saved successfully!")

# FOOD PREDICTION
elif page == "Food Prediction":
    st.title("🔮 Food Consumption Prediction")
    st.write("Enter details to prepare a food demand estimate.")

    with st.form("prediction_form"):
        students = st.number_input("Expected Students", 1, 2000, 200)
        meal = st.selectbox(
            "Meal", ["breakfast", "lunch", "snacks", "dinner"]
        )
        special = st.selectbox("Special Dish?", ["no", "yes"])
        prepared = st.number_input("Proposed Food Quantity (kg)", 1.0, 5000.0, 220.0)
        predict = st.form_submit_button("Estimate Consumption")

    if predict:
        st.info(
            "ML model abhi connect nahi hua hai. "
            "Neeche sirf illustrative estimate dikhaya gaya hai."
        )
        estimate = min(students * 0.8, prepared)
        estimated_waste = max(prepared - estimate, 0)

        c1, c2 = st.columns(2)
        c1.metric("Illustrative Consumption", f"{estimate:.1f} kg")
        c2.metric("Illustrative Leftover", f"{estimated_waste:.1f} kg")
        st.caption(
            "Ye ML prediction nahi hai. Real prediction ke liye trained model connect karna hoga."
        )

# ANALYTICS
elif page == "Analytics":
    st.title("📈 Food Analytics")

    if df.empty:
        st.info("Add daily records first to view analytics.")
    else:
        df["waste"] = df["prepared"] - df["consumed"]

        st.subheader("Food Prepared vs Consumed")
        chart = df.groupby("meal")[["prepared", "consumed"]].sum()
        st.bar_chart(chart)

        st.subheader("Waste by Meal")
        st.bar_chart(df.groupby("meal")["waste"].sum())

        st.subheader("Daily Records")
        st.dataframe(df, use_container_width=True, hide_index=True)

# HISTORY
elif page == "History":
    st.title("📅 Saved Records")

    if df.empty:
        st.info("No history yet. Save a record from Daily Entry.")
    else:
        dates = sorted(df["record_date"].unique(), reverse=True)
        chosen_date = st.selectbox("Filter by Date", ["All dates"] + dates)

        shown = df if chosen_date == "All dates" else df[
            df["record_date"] == chosen_date
        ]

        st.dataframe(shown, use_container_width=True, hide_index=True)
        st.download_button(
            "Download CSV",
            shown.to_csv(index=False).encode("utf-8"),
            file_name="smartmess_history.csv",
            mime="text/csv"
        )

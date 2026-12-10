
import numpy as np
import pandas as pd
import sqlite3
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Student Dashboard", layout="wide")

st.title("Student Performance Management System")
st.divider()

DB_NAME = "students.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            Student_Id INTEGER PRIMARY KEY AUTOINCREMENT,
            Hours_Studied INTEGER,
            Attendance INTEGER,
            Parental_Involvement TEXT,
            Access_to_Resources TEXT,
            Extracurricular_Activities TEXT,
            Sleep_Hours INTEGER,
            Previous_Scores INTEGER,
            Motivation_Level TEXT,
            Internet_Access TEXT,
            Tutoring_Sessions INTEGER,
            Family_Income TEXT,
            Teacher_Quality TEXT,
            School_Type TEXT,
            Peer_Influence TEXT,
            Physical_Activity INTEGER,
            Learning_Disabilities TEXT,
            Parental_Education_Level TEXT,
            Distance_from_Home TEXT,
            Gender TEXT,
            Exam_Score INTEGER
        )
        """
    )
    conn.commit()
    conn.close()


def load_data_from_db():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM students", conn)
    conn.close()
    return df


def insert_csv_to_db(file):
    df = pd.read_csv(file)
    conn = sqlite3.connect(DB_NAME)
    df.to_sql("students", conn, if_exists="append", index=False)
    conn.commit()
    conn.close()


def insert_single_record(
    Hours_Studied,
    Attendance,
    Parental_Involvement,
    Access_to_Resources,
    Extracurricular_Activities,
    Sleep_Hours,
    Previous_Scores,
    Motivation_Level,
    Internet_Access,
    Tutoring_Sessions,
    Family_Income,
    Teacher_Quality,
    School_Type,
    Peer_Influence,
    Physical_Activity,
    Learning_Disabilities,
    Parental_Education_Level,
    Distance_from_Home,
    Gender,
    Exam_Score,
):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute(
        """
        INSERT INTO students (
            Hours_Studied, Attendance, Parental_Involvement, Access_to_Resources,
            Extracurricular_Activities, Sleep_Hours, Previous_Scores, Motivation_Level,
            Internet_Access, Tutoring_Sessions, Family_Income, Teacher_Quality,
            School_Type, Peer_Influence, Physical_Activity, Learning_Disabilities,
            Parental_Education_Level, Distance_from_Home, Gender, Exam_Score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            Hours_Studied,
            Attendance,
            Parental_Involvement,
            Access_to_Resources,
            Extracurricular_Activities,
            Sleep_Hours,
            Previous_Scores,
            Motivation_Level,
            Internet_Access,
            Tutoring_Sessions,
            Family_Income,
            Teacher_Quality,
            School_Type,
            Peer_Influence,
            Physical_Activity,
            Learning_Disabilities,
            Parental_Education_Level,
            Distance_from_Home,
            Gender,
            Exam_Score,
        ),
    )
    conn.commit()
    conn.close()


init_db()

df = load_data_from_db()
if df.empty:
    try:
        df = pd.read_csv("StudentPerformanceFactors.csv")
    except FileNotFoundError:
        st.error("No data found in SQLite DB and 'StudentPerformanceFactors.csv' is missing.")
        st.stop()


if "Student_ID" not in df.columns:
    if "Student_Id" in df.columns:
        df["Student_ID"] = df["Student_Id"]
    else:
        df["Student_ID"] = df.index + 1


st.write("## Missing Values Audit & Cleaning")
missing_before = df.isnull().sum()
missing_cols = missing_before[missing_before > 0]

if not missing_cols.empty:
    st.warning("Missing values detected before cleaning:")
    st.dataframe(missing_cols.rename("Missing Count").to_frame().T, use_container_width=True)
else:
    st.info("No missing values detected in the dataset.")

num_cols = df.select_dtypes(include=[np.number]).columns
cat_cols = df.select_dtypes(exclude=[np.number]).columns

for col in num_cols:
    if df[col].isnull().any():
        df[col] = df[col].fillna(df[col].median())

for col in cat_cols:
    if df[col].isnull().any():
        mode_val = df[col].mode()
        df[col] = df[col].fillna(mode_val[0] if not mode_val.empty else "Unknown")

st.write("## Student Performance Overview")
st.dataframe(df.head(10), use_container_width=True)

with st.expander("View Statistical Summary (Dataset Information)"):
    st.dataframe(df.describe(include="all"), use_container_width=True)


exam_mean = df["Exam_Score"].mean()
exam_median = df["Exam_Score"].median()
exam_std = df["Exam_Score"].std()

hours_min = df["Hours_Studied"].min()
hours_max = df["Hours_Studied"].max()

safe_hours = df["Hours_Studied"].replace(0, np.nan)
df["Study_Efficiency"] = df["Exam_Score"] / safe_hours
average_efficiency = df["Study_Efficiency"].mean()


df["Performance"] = pd.cut(
    df["Exam_Score"],
    bins=[-np.inf, 60, 80, np.inf],
    labels=["Needs Improvement", "Good", "Excellent"],
    include_lowest=True,
).astype(str)


col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Mean Exam Score", f"{exam_mean:.2f}")
col2.metric("Median Exam Score", f"{exam_median:.2f}")
col3.metric("STD Exam Score", f"{exam_std:.2f}")
col4.metric("Hours Studied Range", f"{hours_min} - {hours_max}")
col5.metric("Avg Study Efficiency", f"{average_efficiency:.2f}")


search_col, top_col = st.columns([1, 2])

with search_col:
    st.write("### Find Student by ID")
    student_query = st.text_input("Enter Student ID:", key="student-filter").strip()
    if student_query:
        if student_query.isdigit():
            student_match = df[df["Student_ID"] == int(student_query)]
            if not student_match.empty:
                st.success(f"Found student with ID: {student_query}")
                st.dataframe(student_match, use_container_width=True)
            else:
                st.error(f"No student found with ID: {student_query}")
        else:
            st.warning("Please enter a valid numeric Student ID.")

with top_col:
    above_80 = df[df["Exam_Score"] > 80]
    st.write(f"### Students Scoring Above 80 ({len(above_80)} Students)")
    st.dataframe(above_80, use_container_width=True, height=220)


st.header("Interactive Performance Analytics")

f_col1, f_col2, f_col3, f_col4 = st.columns(4)

with f_col1:
    gender_opts = sorted(df["Gender"].unique().tolist())
    selected_gender = st.multiselect("Gender", options=gender_opts, default=gender_opts)

with f_col2:
    parent_opts = sorted(df["Parental_Involvement"].unique().tolist())
    selected_parent = st.multiselect(
        "Parental Involvement", options=parent_opts, default=parent_opts
    )

with f_col3:
    resource_opts = sorted(df["Access_to_Resources"].unique().tolist())
    selected_resources = st.multiselect(
        "Access to Resources", options=resource_opts, default=resource_opts
    )

with f_col4:
    motivation_opts = sorted(df["Motivation_Level"].unique().tolist())
    selected_motivation = st.multiselect(
        "Motivation Level", options=motivation_opts, default=motivation_opts
    )


filtered_df = df[
    (df["Gender"].isin(selected_gender))
    & (df["Parental_Involvement"].isin(selected_parent))
    & (df["Access_to_Resources"].isin(selected_resources))
    & (df["Motivation_Level"].isin(selected_motivation))
]

if filtered_df.empty:
    st.warning("No student records match the selected filters. Adjust your filter criteria.")
else:

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("Filtered Students", f"{len(filtered_df):,}")
    kpi2.metric("Avg Exam Score", f"{filtered_df['Exam_Score'].mean():.2f}")
    kpi3.metric("Avg Attendance", f"{filtered_df['Attendance'].mean():.2f}%")
    kpi4.metric("Avg Study Hours", f"{filtered_df['Hours_Studied'].mean():.2f} hrs")


    chart1, chart2 = st.columns(2)

    with chart1:

        avg_gender = (
            filtered_df.groupby("Gender", as_index=False)["Exam_Score"]
            .mean()
            .round(2)
        )
        fig_bar = px.bar(
            avg_gender,
            x="Gender",
            y="Exam_Score",
            color="Gender",
            text="Exam_Score",
            title="Average Exam Score by Gender",
            labels={"Exam_Score": "Average Exam Score"},
        )
        fig_bar.update_traces(textposition="outside")
        st.plotly_chart(fig_bar, use_container_width=True)

    with chart2:

        perf_counts = (
            filtered_df["Performance"]
            .value_counts()
            .reset_index()
        )
        perf_counts.columns = ["Performance", "Count"]
        fig_pie = px.pie(
            perf_counts,
            names="Performance",
            values="Count",
            title="Performance Category Distribution",
            hole=0.35,
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    chart3, chart4 = st.columns(2)

    with chart3:
        fig_hist = px.histogram(
            filtered_df,
            x="Exam_Score",
            nbins=20,
            title="Exam Score Distribution",
            labels={"Exam_Score": "Exam Score"},
            marginal="box",
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    with chart4:
        
        fig_scatter = px.scatter(
            filtered_df,
            x="Hours_Studied",
            y="Exam_Score",
            color="Study_Efficiency",
            hover_data=["Student_ID", "Attendance", "Performance"],
            title="Hours Studied vs. Exam Score (Study Efficiency Ratio)",
            labels={
                "Hours_Studied": "Hours Studied",
                "Exam_Score": "Exam Score",
                "Study_Efficiency": "Score/Hour Ratio",
            },
            color_continuous_scale="Viridis",
        )
        st.plotly_chart(fig_scatter, use_container_width=True)


    st.subheader("Filtered Student Records")
    st.dataframe(filtered_df, use_container_width=True)

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Filtered Records as CSV",
        data=csv_data,
        file_name="filtered_student_performance.csv",
        mime="text/csv",
    )
import streamlit as st
from openai import OpenAI
import os
import pandas as pd

# -----------------------------
# 可选密码保护
# -----------------------------
ENABLE_PASSWORD = True  # 改成 False 不需要密码
PASSWORD = "1234"       # 密码，可修改

if ENABLE_PASSWORD:
    password_input = st.text_input("Enter password:", type="password")
    if password_input != PASSWORD:
        st.warning("Wrong password. Access denied!")
        st.stop()

# -----------------------------
# OpenAI API
# -----------------------------
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

st.title("AI Batch Text Rewriter (Professional Version)")

# -----------------------------
# 文件上传
# -----------------------------
uploaded_file = st.file_uploader(
    "Upload a TXT, CSV, or Excel file",
    type=["txt", "csv", "xlsx"]
)

mode = st.selectbox("Select mode", ["formal", "casual", "correct"])
MAX_LINES = 50
MAX_FILE_SIZE = 2_000_000  # 2 MB

# -----------------------------
# 文件处理
# -----------------------------
if uploaded_file is not None:

    if uploaded_file.size > MAX_FILE_SIZE:
        st.error("File too large! Maximum allowed size: 2 MB")
        st.stop()

    # 读取文件
    if uploaded_file.name.endswith(".txt"):
        lines = uploaded_file.read().decode("utf-8").splitlines()
        lines = lines[:MAX_LINES]
        original_type = "txt"

    elif uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
        col_names = df.columns.tolist()
        column_to_process = st.selectbox("Select column to process", col_names)
        lines = df[column_to_process].astype(str).tolist()[:MAX_LINES]
        original_type = "csv"

    elif uploaded_file.name.endswith(".xlsx"):
        df = pd.read_excel(uploaded_file)
        col_names = df.columns.tolist()
        column_to_process = st.selectbox("Select column to process", col_names)
        lines = df[column_to_process].astype(str).tolist()[:MAX_LINES]
        original_type = "xlsx"

    results = []
    progress = st.progress(0)

    # -----------------------------
    # 批量 AI 处理
    # -----------------------------
    for i, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue

        if mode == "formal":
            system_prompt = "Rewrite the sentence in a formal and professional way."
        elif mode == "casual":
            system_prompt = "Rewrite the sentence in a casual and natural way."
        else:
            system_prompt = "Correct the grammar of the sentence."

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": line}
            ]
        )

        result = response.choices[0].message.content
        results.append(result)
        progress.progress((i + 1) / len(lines))

    # -----------------------------
    # 保存结果
    # -----------------------------
    if results:
        if original_type == "txt":
            result_text = "\n".join(results)
            st.download_button(
                label="Download results",
                data=result_text,
                file_name="rewritten_results.txt",
                mime="text/plain"
            )
        else:  # CSV / Excel
            df[column_to_process] = results
            if original_type == "csv":
                csv_data = df.to_csv(index=False)
                st.download_button(
                    label="Download results",
                    data=csv_data,
                    file_name="rewritten_results.csv",
                    mime="text/csv"
                )
            else:  # Excel
                excel_file = "rewritten_results.xlsx"
                df.to_excel(excel_file, index=False)
                with open(excel_file, "rb") as f:
                    st.download_button(
                        label="Download results",
                        data=f,
                        file_name=excel_file,
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )

    st.text_area("Results Preview", "\n".join(results), height=300)
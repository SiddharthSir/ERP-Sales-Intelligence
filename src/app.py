
import streamlit as st
import os
import sqlite3
import re
import pandas as pd

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="ERP Sales Intelligence",
    page_icon="📊",
    layout="wide"
)


# ==========================================
# 2. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()


# ==========================================
# 3. LOAD SALES DATA
# ==========================================

@st.cache_data
def load_sales_data():

    file_path = "reports/cleaned_sales_data.csv"

    if not os.path.exists(file_path):
        raise FileNotFoundError(
            f"Sales dataset not found: {file_path}"
        )

    return pd.read_csv(file_path)


try:
    sales_data = load_sales_data()

except Exception as e:
    st.error(f"Unable to load sales data: {e}")
    st.stop()


# ==========================================
# 4. INITIALIZE GEMINI
# ==========================================

@st.cache_resource
def get_gemini_model():

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError(
            "Gemini API key not found in .env"
        )

    return ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=api_key,
        temperature=0
    )


# ==========================================
# 5. EXTRACT GEMINI RESPONSE TEXT
# ==========================================

def extract_response_text(response):

    content = response.content

    if isinstance(content, list):

        parts = []

        for block in content:

            if isinstance(block, dict):
                parts.append(block.get("text", ""))

            else:
                parts.append(str(block))

        return "\n".join(parts).strip()

    return str(content).strip()


# ==========================================
# 6. GENERATE SQL FROM USER QUESTION
# ==========================================

def generate_sql(question, df):

    model = get_gemini_model()

    columns = ", ".join(df.columns)

    prompt = f"""
You are a SQLite SQL expert.

The database contains one table named sales_data.

Available columns:
{columns}

User question:
{question}

Rules:
- Generate only one read-only SELECT query.
- Use only the sales_data table.
- Use only the available columns.
- Do not use INSERT, UPDATE, DELETE, DROP, ALTER,
  CREATE, PRAGMA, ATTACH or other modification commands.
- For detailed row-level results, use LIMIT 20.
- Return only SQL without markdown or explanation.

SQL:
"""

    response = model.invoke(prompt)

    sql = extract_response_text(response)

    # Remove SQL markdown formatting
    sql = re.sub(
        r"```(?:sql)?",
        "",
        sql,
        flags=re.IGNORECASE
    ).strip()

    sql = sql.replace("```", "").strip()

    # Remove optional trailing semicolon
    sql = sql.rstrip(";").strip()

    # Allow only SELECT statements
    if not re.match(r"^SELECT\b", sql, re.IGNORECASE):
        raise ValueError(
            "Only SELECT queries are allowed."
        )

    # Reject multiple SQL statements
    if ";" in sql:
        raise ValueError(
            "Multiple SQL statements are not allowed."
        )

    # Reject dangerous SQL commands
    blocked = (
        r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|"
        r"REPLACE|PRAGMA|ATTACH|DETACH|VACUUM|"
        r"TRIGGER|TRANSACTION)\b"
    )

    if re.search(blocked, sql, re.IGNORECASE):
        raise ValueError(
            "Unsafe SQL command detected."
        )

    # Require the approved table
    if not re.search(
        r"\bFROM\s+sales_data\b",
        sql,
        re.IGNORECASE
    ):
        raise ValueError(
            "Query must use the sales_data table."
        )

    return sql


# ==========================================
# 7. EXECUTE SQL USING SQLITE
# ==========================================

def execute_sql_query(sql, df):

    connection = sqlite3.connect(":memory:")

    try:

        # Load cleaned CSV data into SQLite
        df.to_sql(
            "sales_data",
            connection,
            index=False,
            if_exists="replace"
        )

        # Restrict database operations
        def authorize(action, arg1, arg2, database, trigger):

            if action == sqlite3.SQLITE_SELECT:
                return sqlite3.SQLITE_OK

            if action == sqlite3.SQLITE_READ:
                if arg1 == "sales_data":
                    return sqlite3.SQLITE_OK

                return sqlite3.SQLITE_DENY

            if action == sqlite3.SQLITE_FUNCTION:
                return sqlite3.SQLITE_OK

            return sqlite3.SQLITE_DENY

        connection.set_authorizer(authorize)

        # Execute query and retrieve results
        result = pd.read_sql_query(
            sql,
            connection
        )

        return result

    finally:
        connection.close()


# ==========================================
# 8. SALES DATA ANALYSIS
# ==========================================

def get_sales_summary(df):

    total_sales = df["SalesAmount"].sum()

    total_profit = df["Profit"].sum()

    total_records = len(df)

    average_sales = df["SalesAmount"].mean()

    average_profit_margin = df["ProfitMargin"].mean()

    region_sales = (
        df.groupby("Region")["SalesAmount"]
        .sum()
        .sort_values(ascending=False)
    )

    top_region = region_sales.index[0]

    top_region_sales = region_sales.iloc[0]

    monthly_sales = (
        df.groupby("Month")["SalesAmount"]
        .sum()
    )

    top_month = monthly_sales.idxmax()

    top_month_sales = monthly_sales.max()

    return {
        "total_sales": total_sales,
        "total_profit": total_profit,
        "total_records": total_records,
        "average_sales": average_sales,
        "average_profit_margin": average_profit_margin,
        "top_region": top_region,
        "top_region_sales": top_region_sales,
        "top_month": top_month,
        "top_month_sales": top_month_sales
    }


sales_summary = get_sales_summary(sales_data)


# ==========================================
# 9. APPLICATION HEADING
# ==========================================

st.title("ERP Sales Intelligence")

st.subheader(
    "AI-powered Sales Analytics Assistant"
)

st.write(
    "Ask questions about your SAP-style sales data "
    "and get business insights using Gemini AI."
)


# ==========================================
# 10. DATASET OVERVIEW
# ==========================================

st.success(
    "Sales dataset loaded successfully!"
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Sales",
    f"₹{sales_summary['total_sales']:,.2f}"
)

col2.metric(
    "Total Profit",
    f"₹{sales_summary['total_profit']:,.2f}"
)

col3.metric(
    "Total Records",
    f"{sales_summary['total_records']:,}"
)


with st.expander("View Sales Dataset"):

    st.write(
        "Total Records:",
        len(sales_data)
    )

    st.write(
        "Total Columns:",
        len(sales_data.columns)
    )

    st.dataframe(
        sales_data.head(20),
        use_container_width=True
    )


# ==========================================
# 11. CONVERSATION HISTORY
# ==========================================

if "messages" not in st.session_state:

    st.session_state.messages = []


for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.write(message["content"])


# ==========================================
# 12. CHAT INPUT
# ==========================================

user_question = st.chat_input(
    "Ask about your sales data..."
)


# ==========================================
# 13. PROCESS USER QUESTION
# ==========================================

if user_question:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_question
        }
    )

    with st.chat_message("user"):

        st.write(user_question)

    try:

        with st.chat_message("assistant"):

            with st.spinner(
                "Understanding your question and querying sales data..."
            ):

                # Step 1: Generate SQL
                sql_query = generate_sql(
                    user_question,
                    sales_data
                )

                # Step 2: Execute SQL
                query_result = execute_sql_query(
                    sql_query,
                    sales_data
                )

                if query_result.empty:

                    answer = (
                        "No matching records were found "
                        "in the sales dataset."
                    )

                else:

                    # Step 3: Explain actual database results
                    llm = get_gemini_model()

                    explanation_prompt = f"""
You are an ERP Sales Intelligence Assistant.

User question:
{user_question}

SQL query executed:
{sql_query}

Actual database results:
{query_result.to_string(index=False)}

Instructions:
- Explain the results in simple business language.
- Use only the actual database results.
- Do not invent figures or assumptions.
- Highlight relevant business insights.
- Clearly explain what the numbers represent.
"""

                    response = llm.invoke(
                        explanation_prompt
                    )

                    answer = extract_response_text(
                        response
                    )

                    # Display actual query results
                    st.subheader("Query Results")

                    st.dataframe(
                        query_result,
                        use_container_width=True
                    )

                # Display AI explanation
                st.write(answer)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer
            }
        )

    except Exception as e:

        st.error(
            f"Something went wrong: {e}"
        )

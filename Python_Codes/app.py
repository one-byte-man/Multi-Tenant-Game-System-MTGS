import streamlit as st
import mysql.connector
import pandas as pd
import os

# PAGE CONFIGURATION,
st.set_page_config(page_title="MTGS Dashboard", layout="wide")
st.title("🚀 MTGS (Multi-Tenant Gaming System) Admin Dashboard")

# Initialize Session State for Recent Searches
if 'recent_searches' not in st.session_state:
    st.session_state.recent_searches = []

# HELPER FUNCTIONS
def run_query(query):
    """Executes a given SQL query and returns the result as a Pandas DataFrame."""
    try:
        # IMPORTANT: Enter your actual MySQL password here
        db = mysql.connector.connect(
            host="localhost",
            user="root",
            password="31800", 
            database="MTGS_Database" 
        )
        df = pd.read_sql(query, db)
        db.close()
        return df, None
    except Exception as e:
        return None, str(e)

def load_queries_from_file():
    """
    Parses the queries.sql file dynamically.
    Resolves the path by stepping out of 'Python_Codes' and into 'Databse'.
    """
    reports = {}
    
    # Dynamic Path Resolution (Robust against working directory issues)
    current_dir = os.path.dirname(os.path.abspath(__file__)) # Gets .../Python_Codes
    target_path = os.path.join(current_dir, "..", "Database", "queries.sql")
    filepath = os.path.normpath(target_path)
    
    if not os.path.exists(filepath):
        return reports
        
    with open(filepath, 'r', encoding='utf-8') as file:
        content = file.read()
        
    blocks = content.split("-- ==========================================================")
    
    for block in blocks:
        if block.strip():
            lines = block.strip().split('\n')
            if len(lines) > 0:
                title = lines[0].strip('-- ').strip()
                sql_lines = [line for line in lines if not line.startswith('--') and line.strip() != '']
                sql_query = '\n'.join(sql_lines).strip()
                
                if sql_query and "UPDATE" not in sql_query and "select * from" not in sql_query.lower():
                    reports[title] = sql_query
                    
    return reports

# SIDEBAR NAVIGATION
st.sidebar.header("Navigation")
menu = st.sidebar.radio(
    "Select Module", 
    ["📂 Explore Tables", "📊 Business Intelligence (BI)", "💻 Terminal (Custom SQL)"]
)

st.sidebar.markdown("---")
st.sidebar.info("Developer: Ahmet Akpınar\n\nVersion: 1.2 (Dynamic Routing)")

# MODULE 1: EXPLORE TABLES
if menu == "📂 Explore Tables":
    st.subheader("Database Tables")
    st.write("View the raw data populated in the MTGS prototype.")
    
    tables = [
        "DEVELOPER_ACCOUNT", "GAME", "PLAYER", "VIRTUAL_ITEM", 
        "PLAYER_INVENTORY", "TELEMETRY_LOCATION", "PLAYER_SESSION", 
        "PLAYER_PURCHASE", "PLAYER_AD_LOG"
    ]
    selected_table = st.selectbox("Select a table to view:", tables)
    
    if st.button("Fetch Table"):
        with st.spinner('Fetching data...'):
            query = f"SELECT * FROM {selected_table} LIMIT 100;"
            df, error = run_query(query)
            
            if error:
                st.error(f"Error occurred: {error}")
            else:
                st.success(f"Table '{selected_table}' loaded successfully!")
                st.dataframe(df, use_container_width=True)

# MODULE 2: BUSINESS INTELLIGENCE (BI)
elif menu == "📊 Business Intelligence (BI)":
    st.subheader("Analytical Reports")
    st.write("Execute pre-defined complex SQL queries directly from the 'Databse' folder.")
    
    dynamic_reports = load_queries_from_file()
    
    if not dynamic_reports:
        st.error("Could not locate 'queries.sql' in the '../Databse/' directory. Please check folder names.")
    else:
        selected_report = st.selectbox("Select a report to execute:", list(dynamic_reports.keys()))
        
        with st.expander("👁️ View SQL Source Code"):
            st.code(dynamic_reports[selected_report], language="sql")
        
        if st.button("Run Report"):
            with st.spinner('Calculating metrics...'):
                df, error = run_query(dynamic_reports[selected_report])
                if error:
                    st.error(f"Execution Error: {error}")
                else:
                    st.balloons()
                    st.toast('Report successfully compiled', icon='🚀')
                    st.success("Report generated successfully!")
                    st.dataframe(df, use_container_width=True)

# MODULE 3: CUSTOM SQL TERMINAL
elif menu == "💻 Terminal (Custom SQL)":
    st.subheader("Execute Custom SQL Queries")
    st.info("🛡️ Security Enforced: This terminal is restricted to 'SELECT' queries only to prevent data modification.")
    
    query_input_value = ""
    if st.session_state.recent_searches:
        st.write("🕒 **Recent Searches**")
        history_options = ["-- Write a new query --"] + st.session_state.recent_searches
        selected_history = st.selectbox("Select from your last 3 queries:", history_options)
        
        if selected_history != "-- Write a new query --":
            query_input_value = selected_history

    custom_query = st.text_area(
        "Write your SQL code here:", 
        value=query_input_value,
        height=150, 
        placeholder="SELECT * FROM PLAYER WHERE CurrentLevel > 10;"
    )
    
    if st.button("Execute Query"):
        clean_query = custom_query.strip()
        
        if clean_query:
            # 🚨 GÜVENLİK DUVARI (FIREWALL): Sadece SELECT ile başlayanlara izin ver
            if not clean_query.upper().startswith("SELECT"):
                st.error("⛔ Security Violation: You can only execute 'SELECT' statements in this environment. Commands like UPDATE, DELETE, INSERT, or SET are strictly prohibited.")
            else:
                # Sadece geçerli ve güvenli sorguları geçmişe ekle
                if clean_query not in st.session_state.recent_searches:
                    st.session_state.recent_searches.insert(0, clean_query)
                    st.session_state.recent_searches = st.session_state.recent_searches[:3]
                
                with st.spinner('Executing query...'):
                    df, error = run_query(clean_query)
                    if error:
                        st.error(f"SQL Error: {error}")
                    else:
                        st.success("Query executed successfully!")
                        st.dataframe(df, use_container_width=True)
        else:
            st.warning("Please enter a valid SQL query.")
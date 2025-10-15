import streamlit as st
import pandas as pd
import os
import re

# --- PATH AND FILE DEFINITIONS (MUST MATCH YOUR PROJECT STRUCTURE) ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
FINAL_MASTER_FILE = os.path.join(OUTPUT_DIR, 'final_enriched_mca_master_data.csv')
LOG_D2_FILE = os.path.join(OUTPUT_DIR, 'Change_Log_2025-10-14.csv')

# --- HELPER FUNCTIONS (From analytics.py and change.py) ---

def standardize_column_names(df):
    """Renames columns to the standardized format."""
    df.columns = [str(col).strip() for col in df.columns]
    mapping = {
        'CompanyStatus': 'STATUS',
        'CompanyName': 'COMPANY_NAME',
        'AuthorizedCapital': 'AUTHORIZED_CAPITAL',
        'PaidupCapital': 'PAIDUP_CAPITAL',
        'CompanyIndian/Foreign Company': 'COMPANY_TYPE',
        'CompanyRegistrationdate_date': 'DATE_OF_INCORPORATION',
        'CompanyStateCode': 'STATE_CODE',
        'CompanyROCcode': 'ROC_CODE',
        'nic_code': 'NIC_CODE',
        'STATE': 'STATE',
    }
    cols_to_rename = {c: mapping[c] for c in df.columns if c in mapping}
    # Ensure CIN is always standardized for indexing
    for col in df.columns:
        if 'CIN' in col.upper() and col not in cols_to_rename:
             cols_to_rename[col] = 'CIN'
    return df.rename(columns=cols_to_rename)


@st.cache_data
def load_and_process_data():
    """Loads and preprocesses the enriched master dataset and one change log."""
    try:
        master_df = pd.read_csv(FINAL_MASTER_FILE, dtype=str, encoding='utf-8-sig')
        change_log_df = pd.read_csv(LOG_D2_FILE, dtype=str, encoding='utf-8')

        # Apply standardization and cleaning
        master_df = standardize_column_names(master_df)
        master_df['STATUS'] = master_df['STATUS'].str.strip().str.upper().fillna('N/A')
        master_df['CIN'] = master_df['CIN'].str.strip().str.upper()
        
        # Clean numeric columns for display/search
        for col in ['AUTHORIZED_CAPITAL', 'PAIDUP_CAPITAL']:
            if col in master_df.columns:
                 # Attempt to clean numerical strings
                master_df[col] = master_df[col].astype(str).str.replace(r'[^\d.]', '', regex=True)
                master_df[col] = pd.to_numeric(master_df[col], errors='coerce').fillna(0)


        return master_df, change_log_df
        
    except FileNotFoundError:
        st.error(f"Error: Required file not found. Ensure {FINAL_MASTER_FILE} and logs exist.")
        return pd.DataFrame(), pd.DataFrame()


def analyze_company_status(master_df):
    """Calculates the ratio of Active vs. Deregistered companies."""
    status_counts = master_df['STATUS'].value_counts()
    active_count = status_counts.get('ACTIVE', 0)
    deregistered_count = status_counts.get('DEREGISTERED', 0) + status_counts.get('STRIKE OFF', 0)
    
    ratio = f"{active_count / deregistered_count:.2f} : 1" if deregistered_count > 0 else "N/A"
    
    st.metric(label="Active Companies", value=f"{active_count:,}")
    st.metric(label="Deregistered/Struck Off", value=f"{deregistered_count:,}")
    st.metric(label="Active : Deregistered Ratio", value=ratio)


# --- CORE CHATBOT LOGIC (Task E.2) ---

def process_chatbot_query(df, query):
    """Rule-based interpretation of natural language queries."""
    query = query.lower().strip()
    
    # 1. New Incorporations in a State
    match_state = re.search(r'show new incorporations in ([\w\s]+)', query)
    if match_state:
        state = match_state.group(1).strip().upper()
        # In a master file, 'new incorporations' are typically ACTIVE
        result = df[df['STATUS'] == 'ACTIVE']
        result = result[result['STATE'].str.upper().str.contains(state, na=False)]
        return f"New Active Companies in {state}", result
    
    # 2. Companies in a Sector with Capital
    match_sector_cap = re.search(r'list all companies in the ([\w\s]+) sector with authorized capital above (rs\.?\s?([\d,.]+)\s?lakh)', query)
    if match_sector_cap:
        sector = match_sector_cap.group(1).strip()
        capital_str = match_sector_cap.group(3).replace(',', '').strip()
        
        try:
            # Convert Lakhs to absolute number (e.g., 10 lakh = 1000000)
            capital_threshold = float(capital_str) * 100000 
        except ValueError:
            return "Error", "Could not parse capital amount. Please use numbers."

        result = df[df['ENRICHED_SECTOR'].str.lower().str.contains(sector, na=False)]
        # Filter by capital (using the cleaned numerical column)
        result = result[df['AUTHORIZED_CAPITAL'] > capital_threshold]
        
        return f"Companies in '{sector.title()}' with Auth. Capital > Rs. {capital_str} Lakh", result
    
    # 3. Simple Status Count
    if "how many companies were struck off" in query or "how many deregistered" in query:
        count = len(df[df['STATUS'].str.contains('STRIKE OFF|DEREGISTERED', na=False)])
        return "Summary", f"Total companies found as Struck Off or Deregistered: **{count:,}**"

    return "Error", "Sorry, I couldn't understand that query. Try: 'show new incorporations in Maharashtra' or 'list all companies in the manufacturing sector with authorized capital above Rs.10 lakh'."

# --- STREAMLIT APP LAYOUT ---

def main():
    st.set_page_config(layout="wide")
    st.title("🛡️ MCA Insights Engine: Query Layer")
    st.caption("Developed using Python, Pandas, and Streamlit ")

    master_df, change_log_df = load_and_process_data()

    if master_df.empty:
        return

    tab1, tab2 = st.tabs(["Analytics Dashboard (Task D)", "Chat with MCA Data (Task E.2)"])

    with tab1:
        st.header("Core Analytics & Trends")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            analyze_company_status(master_df)
        
        st.markdown("---")
        
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.subheader("Top 5 Changing States")
            # Analysis from Core D
            merged_df = change_log_df.merge(master_df[['CIN', 'STATE']], on='CIN', how='left').dropna(subset=['STATE'])
            state_counts = merged_df['STATE'].str.upper().value_counts().head(5)
            st.dataframe(state_counts.reset_index().rename(columns={'index': 'State', 'STATE': 'Total Changes'}))
            
        with col_right:
            st.subheader("Top 5 Enriched Sectors (From Changed Companies)")
            # Analysis from Core D
            enriched_companies = master_df.dropna(subset=['ENRICHED_SECTOR'])
            sector_counts = enriched_companies['ENRICHED_SECTOR'].value_counts().head(5)
            st.dataframe(sector_counts.reset_index().rename(columns={'index': 'Enriched Sector', 'ENRICHED_SECTOR': 'Count'}))


        st.markdown("---")
        st.subheader("Search Utility")
        
        search_term = st.text_input("Search by CIN or Company Name (e.g., U72900DL2002PTC118174 or TECHNOLOGIES)")
        if search_term:
            search_df = master_df[
                (master_df['CIN'].str.contains(search_term.upper(), na=False)) |
                (master_df['COMPANY_NAME'].str.upper().str.contains(search_term.upper(), na=False))
            ].head(10)

            if not search_df.empty:
                st.dataframe(search_df[['CIN', 'COMPANY_NAME', 'STATUS', 'AUTHORIZED_CAPITAL', 'ENRICHED_SECTOR', 'ENRICHED_DIRECTORS']])
            else:
                st.info("No companies found matching your search term.")

    with tab2:
        st.header("Chat with MCA Data (Conversational Query Layer)")
        st.markdown("Ask natural language questions about the enriched data.")
        
        example_queries = [
            "show new incorporations in Maharashtra",
            "list all companies in the manufacturing sector with authorized capital above Rs.10 lakh",
            "how many companies were struck off"
        ]
        st.info("Try one of these examples: " + " | ".join(example_queries))
        
        user_input = st.text_input("Your Query:", key="chatbot_input")
        
        if user_input:
            title, result = process_chatbot_query(master_df, user_input)
            
            st.subheader(f"Chatbot Result: {title}")
            
            if isinstance(result, str):
                st.warning(result) # Error or simple count
            elif not result.empty:
                st.dataframe(result[['CIN', 'COMPANY_NAME', 'STATUS', 'STATE', 'ENRICHED_SECTOR', 'AUTHORIZED_CAPITAL']].head(50))
                st.success(f"Found {len(result)} records matching your request.")
            else:
                st.info("No records found matching your specific query.")


if __name__ == "__main__":
    main()
import pandas as pd
import os


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR) 
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

FINAL_MASTER_FILE = os.path.join(OUTPUT_DIR, 'final_enriched_mca_master_data.csv')
LOG_D2_FILE = os.path.join(OUTPUT_DIR, 'Change_Log_2025-10-14.csv')

def standardize_column_names(df):
    """
    Renames columns from the raw file format to the standardized format.
    CRITICAL FIX: Cleans headers before mapping.
    """
    # 1. Clean Headers: Strip whitespace from all headers
    df.columns = [str(col).strip() for col in df.columns]

    # 2. Define Mapping (Only need the required columns, but full map is safer)
    mapping = {
        'CIN': 'CIN',
        'CompanyName': 'COMPANY_NAME',
        'CompanyROCcode': 'ROC_CODE',
        'CompanyCategory': 'COMPANY_CATEGORY',
        'CompanySubCategory': 'COMPANY_SUB_CATEGORY',
        'CompanyClass': 'COMPANY_CLASS',
        'AuthorizedCapital': 'AUTHORIZED_CAPITAL',
        'PaidupCapital': 'PAIDUP_CAPITAL',
        'CompanyRegistrationdate_date': 'DATE_OF_INCORPORATION',
        'Registered_Office_Address': 'REGISTERED_OFFICE_ADDRESS',
        'Listingstatus': 'LISTING_STATUS',
        'CompanyStatus': 'STATUS',  
        'CompanyStateCode': 'STATE_CODE',
        'CompanyIndian/Foreign Company': 'COMPANY_TYPE',
        'nic_code': 'NIC_CODE',
        'CompanyIndustrialClassification': 'INDUSTRIAL_CLASSIFICATION',
        'STATE': 'STATE'
    }
    
    # 3. Apply Mapping
    cols_to_rename = {}
    for old_col in df.columns:
        if old_col in mapping:
            cols_to_rename[old_col] = mapping[old_col]
        elif 'CIN' in old_col.upper():
            cols_to_rename[old_col] = 'CIN'

    return df.rename(columns=cols_to_rename)


def load_data():
    """Loads the final enriched master dataset and one change log."""
    try:
        master_df = pd.read_csv(FINAL_MASTER_FILE, dtype=str, encoding='utf-8-sig')
        
        change_log_df = pd.read_csv(LOG_D2_FILE, dtype=str, encoding='utf-8')

        master_df = standardize_column_names(master_df)
        # Note: Change log already has standardized names (CIN, CHANGE_TYPE) from Core B.
        
       
        master_df['STATUS'] = master_df['STATUS'].str.strip().str.upper()
        change_log_df['CIN'] = change_log_df['CIN'].str.strip().str.upper()
        master_df['CIN'] = master_df['CIN'].str.strip().str.upper()
        
        return master_df, change_log_df
        
    except FileNotFoundError as e:
        print(f"\nCRITICAL ERROR: Required file not found. Check path: {e.filename}")
        return None, None
    except Exception as e:
        print(f"\nCRITICAL ERROR during data loading: {e}")
        return None, None


# --- ANALYSIS FUNCTIONS (No change needed here, they use the now-correct 'STATUS' and 'CIN') ---

def analyze_top_changing_states(master_df, change_log_df):
    """1. Finds the top 5 states based on the number of CINs recorded in the change log."""
    merged_df = change_log_df.merge(
        master_df[['CIN', 'STATE']], 
        on='CIN',
        how='left'
    ).dropna(subset=['STATE'])
    state_counts = merged_df['STATE'].value_counts()
    print("\n--- 1. Top 5 States by Total Changes (from Change Log) ---")
    print(state_counts.head(5).to_markdown(numalign="left", stralign="left"))


def analyze_top_enriched_sectors(master_df):
    """2. Finds the top 5 ENRICHED_SECTORS for changed companies."""
    enriched_companies = master_df.dropna(subset=['ENRICHED_SECTOR'])
    sector_counts = enriched_companies['ENRICHED_SECTOR'].value_counts()
    print("\n--- 2. Top 5 Enriched Sectors (for Companies with Recent Changes) ---")
    print(sector_counts.head(5).to_markdown(numalign="left", stralign="left"))


def analyze_company_status(master_df):
    """3. Calculates the ratio of Active vs. Deregistered companies."""
    status_counts = master_df['STATUS'].value_counts()
    active_count = status_counts.get('ACTIVE', 0)
    deregistered_count = status_counts.get('DEREGISTERED', 0) + status_counts.get('STRIKE OFF', 0)
    
    if deregistered_count == 0:
        ratio = "N/A (No Deregistered Companies)"
    else:
        ratio = f"{active_count / deregistered_count:.2f} : 1"
    
    print("\n--- 3. Active vs. Deregistered Company Ratio ---")
    print(f"Active Companies: {active_count}")
    print(f"Deregistered/Struck Off: {deregistered_count}")
    print(f"Ratio (Active : Deregistered): {ratio}")


def search_cin_utility(master_df, cin_to_find):
    """4. Retrieves all enriched data for a specific CIN."""
    cin_to_find = cin_to_find.strip().upper()
    print(f"\n--- 4. CIN Search Utility: {cin_to_find} ---")
    
    result = master_df[master_df['CIN'] == cin_to_find]
    
    if not result.empty:
        data = result[[
            'CIN', 
            'COMPANY_NAME', 
            'STATUS', 
            'AUTHORIZED_CAPITAL', 
            'ENRICHED_SECTOR', 
            'ENRICHED_DIRECTORS', 
            'ENRICHMENT_DATE'
        ]].iloc[0]
        print(data.to_markdown(numalign="left", stralign="left"))
    else:
        print("CIN not found in the final enriched dataset.")


def run_analytics_engine():
    """Runs the full analytics suite."""
    print("\n--- Running Core Task D: Query Layer and Analytics ---")
    master_df, change_log_df = load_data()
    
    if master_df is None:
        return

    analyze_top_changing_states(master_df, change_log_df)
    analyze_top_enriched_sectors(master_df)
    analyze_company_status(master_df)
    
    # Example search (Using a known CIN from Delhi region for demonstration)
    search_cin_utility(master_df, 'U72900DL2002PTC118174') 
    
    print("\n--- Core Task D Complete ---")


if __name__ == '__main__':
    run_analytics_engine()
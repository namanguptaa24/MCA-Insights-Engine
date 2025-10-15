import pandas as pd
import os
import csv 
from datetime import date 

# --- PATH DEFINITION (Assuming it is correct) ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR) 
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
# ------------------------------------------------------------------

def standardize_column_names(df):
    """
    Renames columns from the raw file format to the standardized format.
    CRITICAL FIX: Cleans headers before mapping.
    """
    # 1. Clean Headers: Convert to string, strip whitespace, and keep original case for comparison
    df.columns = [str(col).strip() for col in df.columns]

    # 2. Define Mapping (Using headers you confirmed)
    mapping = {
        'CIN': 'CIN', # Exact match is preferred after stripping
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
        # FINAL SAFEGUARD: If 'CIN' is in the columns but not exactly 'CIN', force-rename it
        elif 'CIN' in old_col.upper():
            cols_to_rename[old_col] = 'CIN'

    return df.rename(columns=cols_to_rename)
    
    cols_to_rename = {c: mapping[c] for c in df.columns if c in mapping}
    return df.rename(columns=cols_to_rename)


def normalize_capital(value):
    """Converts capital strings (like '100,000.0') to float for robust numeric comparison."""
    try:
        return float(str(value).replace(',', '').strip())
    except (ValueError, TypeError):
        return str(value)


def generate_change_log(old_file_name, new_file_name, log_date):
    """
    Compares two data snapshots and logs changes with robust cleaning and comparison.
    """
    
    old_file_path = os.path.join(OUTPUT_DIR, old_file_name)
    new_file_path = os.path.join(OUTPUT_DIR, new_file_name)

    if not os.path.exists(old_file_path) or not os.path.exists(new_file_path):
        print(f"Error: Required file(s) missing: {old_file_name} or {new_file_name}. Skipping log generation.")
        return pd.DataFrame() 

    
    # 1. File Loading and Column Standardization
    try:
        
        df_old = pd.read_csv(old_file_path, engine='python', encoding='latin-1', dtype=str, sep=',') 
        df_new = pd.read_csv(new_file_path, engine='python', encoding='latin-1', dtype=str, sep=',') 
        
      
        df_old = standardize_column_names(df_old)
        df_new = standardize_column_names(df_new)
        

        if 'CIN' in df_old.columns and 'CIN' in df_new.columns:
            df_old.set_index('CIN', inplace=True)
            df_new.set_index('CIN', inplace=True)
        else:
        
            raise ValueError("CIN column not found after standardization. Check file headers.")
        
    except Exception as e:
        print(f"CRITICAL PARSING/LOADING ERROR: Files could not be read. Error: {e}")
        return pd.DataFrame()
   
    # 2. CRITICAL DATA CLEANING
    for df in [df_old, df_new]:
        
        for col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].astype(str).str.strip().str.upper().replace('NAN', '')
       
        df.index = df.index.astype(str).str.strip().str.upper()
    
    changes = []
    
    # 3. New Incorporations
    new_cins = df_new.index.difference(df_old.index)
    for cin in new_cins:
        if cin in df_new.index:
            changes.append({
                'CIN': cin,
                'CHANGE_TYPE': 'NEW_INCORPORATION',
                'FIELD_CHANGED': 'N/A',
                'OLD_VALUE': 'N/A',
                'NEW_VALUE': df_new.loc[cin].get('COMPANY_NAME', 'UNKNOWN'),
                'DATE': log_date
            })

    # 4. Deregistered/Struck Off
    removed_cins = df_old.index.difference(df_new.index)
    for cin in removed_cins:
        if cin in df_old.index:
            changes.append({
                'CIN': cin,
                'CHANGE_TYPE': 'DEREGISTERED',
                'FIELD_CHANGED': 'N/A',
                'OLD_VALUE': df_old.loc[cin].get('COMPANY_NAME', 'UNKNOWN'),
                'NEW_VALUE': 'N/A',
                'DATE': log_date
            })

    # 5. Field Updates
    common_cins = df_old.index.intersection(df_new.index)
    compare_cols = ['AUTHORIZED_CAPITAL', 'PAIDUP_CAPITAL', 'STATUS', 'COMPANY_NAME'] 
    initial_changes_count = len(changes) 
    
    for cin in common_cins:
        for col in compare_cols:
            old_val = df_old.loc[cin].get(col, None)
            new_val = df_new.loc[cin].get(col, None)
            
            comparison_successful = False

            if col in ['AUTHORIZED_CAPITAL', 'PAIDUP_CAPITAL']:
                # Numeric comparison
                if normalize_capital(old_val) != normalize_capital(new_val):
                    comparison_successful = True
            elif old_val is not None and new_val is not None and old_val != new_val:
                # String comparison
                comparison_successful = True

            if comparison_successful:
                changes.append({
                    'CIN': cin,
                    'CHANGE_TYPE': 'FIELD_UPDATE',
                    'FIELD_CHANGED': col,
                    'OLD_VALUE': str(old_val).replace('NAN', '').strip(),
                    'NEW_VALUE': str(new_val).replace('NAN', '').strip(),
                    'DATE': log_date
                })

    # 6. Final Logging and Saving
    field_updates_count = len(changes) - initial_changes_count
    
    print(f"DEBUG: New Incorporations detected: {len(new_cins)}")
    print(f"DEBUG: Deregistered companies detected: {len(removed_cins)}")
    print(f"DEBUG: Total Field Updates found: {field_updates_count}")

    
    if changes:
        change_log_df = pd.DataFrame(changes)
        log_file_name = f'Change_Log_{log_date}.csv'
        log_file_path = os.path.join(OUTPUT_DIR, log_file_name)
        change_log_df.to_csv(log_file_path, index=False, encoding='utf-8')
        print(f"Change Log saved: {log_file_name} with {len(change_log_df)} detected changes.")
        return change_log_df
    else:
        print(f"No significant changes detected for {log_date}.")
        return pd.DataFrame()


if __name__ == '__main__':
    
    #  Running all three Change Logs 
    print("\n Running Change Log for Day 2 (Day 1: master_dataset.csv) ---")
    generate_change_log(old_file_name='master_dataset.csv', new_file_name='Day2_Master_Data.csv', log_date='2025-10-14')
    
    print("\n Running Change Log for Day 3 ---")
    generate_change_log(old_file_name='Day2_Master_Data.csv', new_file_name='Day3_Master_Data.csv', log_date='2025-10-15')
    
    print("\n Running Final Change Log for Day 4 ---")
    log_day4 = generate_change_log(old_file_name='Day3_Master_Data.csv', new_file_name='Day3_Master_Data.csv', log_date='2025-10-16')
    
    print("\n Core Task B Complete ---")
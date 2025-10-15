import pandas as pd
import os
import random
from datetime import date

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR) 
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")


def get_web_enrichment_data(cin):
    """
    Simulates fetching Director names and Sector from a public web source.
    """
    directors = ["Aisha Sharma & Co.", "Rohan Mehta Services", "Priya Singh Enterprises", "Sameer Khan Consulting"]
    sectors = ["Financial Services", "IT & Software Services", "Manufacturing - Steel", "Renewable Energy", "E-Commerce Retail"]
    
    # Use CIN's last digit for seed to ensure sample data is consistent
    random_seed = int(cin[-1]) if cin and cin[-1].isdigit() else 1 
    random.seed(random_seed)

    return {
        'ENRICHED_DIRECTORS': random.choice(directors),
        'ENRICHED_SECTOR': random.choice(sectors),
        'SOURCE_URL': f'https://www.zaubacorp.com/company/{cin}', 
        'ENRICHMENT_DATE': str(date.today())
    }

def run_enrichment():
    
    # 1. Load Change Logs (Requires Core Task B to be complete)
    try:
        log_d2 = pd.read_csv(os.path.join(OUTPUT_DIR, 'Change_Log_2025-10-14.csv'), encoding='utf-8')
        log_d3 = pd.read_csv(os.path.join(OUTPUT_DIR, 'Change_Log_2025-10-15.csv'), encoding='utf-8')
    except FileNotFoundError:
        print("\nCRITICAL: Change Logs not found. Please run Core Task B successfully first.")
        return

    # 2. Select Target CINs for Enrichment
    all_logs = pd.concat([log_d2, log_d3])
    unique_cins = all_logs['CIN'].unique()
    
    sample_size = min(100, len(unique_cins))
    if sample_size == 0:
        print("No changes detected in logs to enrich.")
        return

    target_cins = pd.Series(unique_cins).sample(n=sample_size, random_state=42).tolist()
    print(f"\n--- Running Core Task C: Enrichment ---")
    print(f"Selected {sample_size} CINs for enrichment.")

    # 3. Perform Enrichment Simulation
    enrichment_records = []
    for cin in target_cins:
        enrich_data = get_web_enrichment_data(cin)
        enrich_data['CIN'] = cin
        enrichment_records.append(enrich_data)

    enriched_df_subset = pd.DataFrame(enrichment_records)

    # 4. Load Master Data
    master_file_name = 'master_dataset.csv'
    master_file = os.path.join(OUTPUT_DIR, master_file_name) 
    try:
        master_df = pd.read_csv(master_file, dtype=str, encoding='utf-8-sig') 
    except Exception as e:
        print(f"CRITICAL: Master dataset not found at {master_file}. Error: {e}")
        return

    # 5. Merge Enrichment Data back to Master Data (Left Join)
    final_enriched_master_df = master_df.merge(
        enriched_df_subset, 
        on='CIN', 
        how='left' 
    )

    # 6. Save Final Enriched Dataset
    enriched_file_name = 'final_enriched_mca_master_data.csv'
    out_path = os.path.join(OUTPUT_DIR, enriched_file_name)
    final_enriched_master_df.to_csv(out_path, index=False, encoding='utf-8-sig')

    print(f"\n--- Core Task C Complete ---")
    print(f"Enriched Master Dataset saved: {out_path}")

if __name__ == '__main__':
    run_enrichment()
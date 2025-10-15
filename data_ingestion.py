import pandas as pd
import glob
import os
import csv

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def normalize_columns(df):
    mapping = {
        'CIN': 'CIN',
        'cin': 'CIN',
        'Company Name': 'COMPANY_NAME',
        'Name': 'COMPANY_NAME',
        'Date of Incorporation': 'DATE_OF_INCORPORATION',
        'Incorporation Date': 'DATE_OF_INCORPORATION',
        'Authorized Capital': 'AUTHORIZED_CAPITAL',
        'Paid-up Capital': 'PAIDUP_CAPITAL',
        'Company Status': 'STATUS',
        'Status': 'STATUS',
        'State': 'STATE',
        'ROC Code': 'ROC_CODE',
        'Principal Business Activity': 'NIC'
    }
    cols = {c: mapping[c] for c in df.columns if c in mapping}
    return df.rename(columns=cols)

def detect_delimiter(file_path):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        sample = f.read(2048)
        sniffer = csv.Sniffer()
        try:
            dialect = sniffer.sniff(sample, delimiters=[',',';'])
            return dialect.delimiter
        except csv.Error:
            return ','  

def load_and_merge():
    print("Looking for CSVs in:", DATA_DIR)
    files = glob.glob(os.path.join(DATA_DIR, "*.csv"))
    print("Files found:", files)

    if not files:
        print("No CSV files found. Place them in the 'data' folder.")
        return

    dfs = []
    for f in files:
        print(f"> Reading {os.path.basename(f)}")
        delimiter = detect_delimiter(f)
        try:
            df = pd.read_csv(f, dtype=str, encoding='utf-8', engine='python', sep=delimiter, on_bad_lines='skip', quoting=csv.QUOTE_ALL)
        except Exception as e:
            print(f"Failed to read {f} with utf-8: {e}. Trying fallback with latin-1.")
            df = pd.read_csv(f, dtype=str, encoding='latin-1', engine='python', sep=delimiter, on_bad_lines='skip', quoting=csv.QUOTE_ALL)
        
        df = normalize_columns(df)

        if 'STATE' not in df.columns:
            df['STATE'] = os.path.splitext(os.path.basename(f))[0]

        dfs.append(df)

    if not dfs:
        print("No data loaded from CSVs.")
        return

    master = pd.concat(dfs, ignore_index=True)
    if 'CIN' in master.columns:
        master['CIN'] = master['CIN'].str.strip().str.upper()
        master.drop_duplicates(subset=['CIN'], inplace=True)

    out_path = os.path.join(OUTPUT_DIR, "master_dataset.csv")
    master.to_csv(out_path, index=False, encoding='utf-8-sig')
    print(f"Saved merged master dataset: {out_path}")
    print("Total records:", len(master))

if __name__ == "__main__":
    load_and_merge()

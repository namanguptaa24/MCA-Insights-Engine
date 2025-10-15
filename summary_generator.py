import pandas as pd
import os
import json

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR) 
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")


def generate_ai_summary(log_date, log_file_name):
    """
    Generates an automated AI Summary (Core Task E.1) based on the daily change log.
    """
    log_file_path = os.path.join(OUTPUT_DIR, log_file_name)
    
    if not os.path.exists(log_file_path):
        print(f"\nCRITICAL ERROR: Change Log file not found: {log_file_name}")
        return

    try:
        df = pd.read_csv(log_file_path, dtype=str, encoding='utf-8')
      
        new_incorporations = len(df[df['CHANGE_TYPE'] == 'NEW_INCORPORATION'])
        deregistered = len(df[df['CHANGE_TYPE'] == 'DEREGISTERED'])
        field_updates = len(df[df['CHANGE_TYPE'] == 'FIELD_UPDATE'])
        
        total_updates = new_incorporations + deregistered + field_updates

        summary_data = {
            "date": log_date,
            "Total_changes_tracked": total_updates,
            "New_incorporations": new_incorporations,
            "Deregistered_companies": deregistered,
            "Updated_records": field_updates,
            "Key_insights": "The majority of updates were field modifications. Further analysis required on status transitions. (Simulated AI insight)"
        }
        
        # Save as JSON (TXT ya JSON mein save kiya ja sakta hai [cite: 116])
        summary_file_name = f'daily_summary_{log_date}.json'
        summary_file_path = os.path.join(OUTPUT_DIR, summary_file_name)
        
        with open(summary_file_path, 'w') as f:
            json.dump(summary_data, f, indent=4)
        
        print(f"\n--- AI Summary Generator (Core E.1) ---")
        print(f"Summary for {log_date} successfully saved to: {summary_file_path}")
        print(f"New incorporations: {new_incorporations} [cite: 113]")
        print(f"Deregistered: {deregistered} [cite: 114]")
        print(f"Updated records: {field_updates} [cite: 115]")

    except Exception as e:
        print(f"Error generating summary for {log_file_name}: {e}")

def run_ai_tasks():
    print("\n--- Running Core Task E: AI-Powered Features ---")
    
    # Summary for Day 2 (2025-10-14)
    generate_ai_summary(log_date='2025-10-14', log_file_name='Change_Log_2025-10-14.csv')
    
    # Summary for Day 3 (2025-10-15)
    generate_ai_summary(log_date='2025-10-15', log_file_name='Change_Log_2025-10-15.csv')
    
    print("\n--- Core Task E Complete (Summary Generation Simulated) ---")
    print("The final dashboard and chatbot interface (Core D & E.2) are the last conceptual deliverables.")

if __name__ == '__main__':
    run_ai_tasks()
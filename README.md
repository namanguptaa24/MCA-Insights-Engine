Raw Data Acess https://drive.google.com/drive/folders/1lbzFaZgpjM-Hp37SFQ1umLF9Dyt2wu5z?usp=sharing

1. Project Overview & Goal
Title: MCA Insights Engine: End-to-End Data Pipeline.


Goal: To build a reproducible, auditable Python application that consolidates MCA master data, tracks daily changes, enriches key records with web data, and provides AI-driven insights via a dashboard.

2. Setup and Installation
Is section mein zaroori dependencies aur setup steps hone chahiye:

Prerequisites: Python 3.8+ (Recommended).

Clone Repository:
git clone [https://github.com/namanguptaa24/MCA-Insights-Engine]
cd MCA_INSIGHTS_ENGINE

3. Architecture Overview
Yahaan aap apne system ke mukhya components ko describe karte hain (jaisa ki aapke file structure  mein dikhaya gaya hai):


/data: Contains the initial state-wise MCA CSV files (delhi.csv, maharashtra.csv, etc.).

/scripts: Contains the execution logic for the pipeline (Tasks A-E).


/outputs: Stores all generated datasets, change logs, and final summary reports.



app.py: The Streamlit application that provides the visual interface (Dashboard/Chatbot).

4. Data Workflow and Execution (The 5 Core Tasks)
Yeh sabse zaroori section hai. Yeh bataata hai ki scripts ko kis order mein chalaana hai:

Task	Script	Output	Description
A. Data Integration 

data_ingestion.py	master_dataset.csv	
Merges state data, standardizes column names, and cleans records.

B. Change Detection 

change_detection.py	Change_Log_...csv (x3)	
Compares daily snapshots to detect New Incorporations, Deregistrations, and Field Updates.


C. CIN Enrichment 

enrichment.py	final_enriched_mca_master_data.csv	
Fetches supplementary data (Sector, Directors) for recently changed CINs and merges it.


D. Query Layer 

analytics.py	Console Output	Runs BI queries (Top States, Ratios) on the final enriched dataset.
E. AI Summary 

summary_generator.py	daily_summary_...json	
Generates automated daily reports of key changes.

5. Enrichment Logic (Task C Detail)
Chunki aapne web-scraping ko simulate kiya hai, aapko is point ko clearly explain karna hoga:


Objective: To overcome the raw data's limitation by adding contextual data like Enriched Sector and Director Names.


Simulation Method: The enrichment.py script uses a function (e.g., get_web_enrichment_data) which internally maps a CIN to pre-defined sector and director labels.


Justification: This simulation serves as a proxy implementation for the actual process of hitting external sources (like ZaubaCorp or API Setu)  and merging that external data back into the MCA master record.

6. Dashboard Launch (Task 6)
Explain karein ki final product ko kaise dekha jaa sakta hai:

Ensure all scripts (A-E) have been run first.

Launch the Streamlit app from the root directory:


streamlit run app.py
This launches the web interface, featuring the Analytics Dashboard (Task D) and the Chat with MCA Data (Task E.2) chatbot interface.



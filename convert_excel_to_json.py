import pandas as pd
import json
import os
from pymongo import MongoClient

def process_excel(input_file):
    """Reads Excel and returns a list of dictionaries in the requested schema."""
    try:
        df = pd.read_excel(input_file)
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return []

    df.columns = [col.strip() for col in df.columns]
    records = []

    for _, row in df.iterrows():
        metrics = {}
        for year in ['2023', '2024', '2025']:
            metrics[year] = {
                "lcd_mnf": row.get(f"MAT Q2 {year}_LCD MNF", 0),
                "lc_mnf": row.get(f"MAT Q2 {year}_LC MNF", 0),
                "standard_units": row.get(f"MAT Q2 {year}_Standard Units", 0),
                "counting_units": row.get(f"MAT Q2 {year}_Counting Units", 0),
                "units": row.get(f"MAT Q2 {year}_Units", 0)
            }

        item = {
            "country": str(row.get("Country", "")).upper(),
            "sector": str(row.get("Sector", "")).upper(),
            "corporation": str(row.get("Corporation", "")),
            "manufacturer": str(row.get("Manufacturer", "")),
            "product": {
                "molecule_list": str(row.get("Molecule List", "")),
                "international_product": str(row.get("International Product", "")),
                "strength": str(row.get("International Strength", "")),
                "pack": str(row.get("International Pack", "")),
                "size": str(row.get("International Size", "")),
                "volume": str(row.get("International Volume", ""))
            },
            "classification": {
                "nfc123": str(row.get("NFC123", "")),
                "atc": {
                    "atc1": str(row.get("ATC1", "")),
                    "atc2": str(row.get("ATC2", "")),
                    "atc3": str(row.get("ATC3", "")),
                    "atc4": str(row.get("ATC4", ""))
                }
            },
            "innovation_insights": str(row.get("Innovation Insights", "")),
            "metrics": metrics
        }
        records.append(item)
    return records

def manage_mongodb(records):
    """Inserts records into MongoDB and exports them to JSON."""
    client = MongoClient("mongodb://localhost:27017/")
    db = client["IQVIA_DB"]
    collection = db["Products"]

    # Clear existing data to avoid duplicates for this task
    collection.delete_many({})
    
    # Insert data
    if records:
        print(f"Inserting {len(records)} records into MongoDB...")
        collection.insert_many(records)
        print("Insertion complete.")

    # Export from MongoDB to JSON
    print("Exporting data from MongoDB to 'output_from_mongo.json'...")
    cursor = collection.find({}, {"_id": 0})  # Exclude MongoDB ID for clean JSON
    exported_data = list(cursor)
    
    with open("output_from_mongo.json", 'w', encoding='utf-8') as f:
        json.dump(exported_data, f, indent=2, ensure_ascii=False)
    
    print("Export complete. File saved as 'output_from_mongo.json'")
    client.close()

if __name__ == "__main__":
    input_xlsx = "IQVIA 2025.xlsx"
    
    if os.path.exists(input_xlsx):
        data = process_excel(input_xlsx)
        if data:
            manage_mongodb(data)
    else:
        print(f"File {input_xlsx} not found.")


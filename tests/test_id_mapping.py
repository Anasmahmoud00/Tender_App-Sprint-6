"""
Test script to verify the ID mapping between user preferences and Qdrant
Uses environment-driven configuration via Config
"""
import pandas as pd
from qdrant_client import QdrantClient
from config.config import Config

QDRANT_URL = Config.QDRANT_URL
QDRANT_API_KEY = Config.QDRANT_API_KEY
collection_name = Config.COLLECTION_NAME

# Initialize Qdrant client
client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

# Test some IDs from user preferences
test_ids = [1, 5, 12]

print("=== Testing ID Mapping ===")
print("destinationId -> Qdrant Data -> Activities CSV Row")
print("-" * 60)

# Load activities CSV for reference
activities_df = pd.read_csv('Data/activities.csv')

for dest_id in test_ids:
    try:
        # Get from Qdrant
        result = client.retrieve(collection_name=collection_name, ids=[dest_id])
        
        if result:
            payload = result[0].payload
            qdrant_city = payload.get('City', 'Unknown')
            qdrant_country = payload.get('Country', 'Unknown')
            
            # Get from CSV (using dest_id as row index)
            if dest_id < len(activities_df):
                csv_row = activities_df.iloc[dest_id]
                csv_city = csv_row['city']
                csv_country = csv_row['country']
                
                match = (qdrant_city == csv_city and qdrant_country == csv_country)
                status = "✅ MATCH" if match else "❌ MISMATCH"
                
                print(f"ID {dest_id}: {qdrant_city}, {qdrant_country} -> {csv_city}, {csv_country} {status}")
            else:
                print(f"ID {dest_id}: Qdrant has data but CSV row {dest_id} doesn't exist")
        else:
            print(f"ID {dest_id}: Not found in Qdrant")
            
    except Exception as e:
        print(f"ID {dest_id}: Error - {e}")

print("\n=== Testing Random Retrieval ===")
try:
    # Get a few random results to see the structure
    random_results = client.search(
        collection_name=collection_name,
        query_vector=[0.1] * 768,  # Random vector
        limit=3
    )
    
    for i, result in enumerate(random_results):
        payload = result.payload
        print(f"Random {i+1}: ID={result.id}, City={payload.get('City', 'N/A')}, Country={payload.get('Country', 'N/A')}")
        
except Exception as e:
    print(f"Error getting random results: {e}")

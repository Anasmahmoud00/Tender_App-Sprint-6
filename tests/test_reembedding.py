"""
Quick test to re-embed a few destinations and verify vectors work
"""
from qdrant_client import QdrantClient
from qdrant_client.http.models import PointStruct
from sentence_transformers import SentenceTransformer
import pandas as pd
from config.config import Config

# Initialize client using environment configuration
client = QdrantClient(url=Config.QDRANT_URL, api_key=Config.QDRANT_API_KEY)

# Load model
print("Loading embedding model...")
model = SentenceTransformer('sentence-transformers/LaBSE')

def embed_text(text):
    return model.encode(text).tolist()

# Test embedding function
test_text = "City: Abu Dhabi. Country: United Arab Emirates. Activities: Ferrari World, Sheikh Zayed Mosque."
test_vector = embed_text(test_text)
print(f"Test embedding: {len(test_vector)} dimensions")
print(f"First 5 values: {test_vector[:5]}")

# Load a few rows from activities.csv
df = pd.read_csv('Data/activities.csv')
print(f"\nLoaded {len(df)} destinations from CSV")

# Test re-embedding just the first 3 destinations (IDs 0, 1, 2)
collection_name = Config.COLLECTION_NAME
test_points = []

for i in range(3):
    row = df.iloc[i]
    text = f"City: {row['city']}. Country: {row['country']}. Activities: {row['activities']}."
    vector = embed_text(text)
    
    point = PointStruct(
        id=1000 + i,  # Use different IDs to avoid conflicts
        vector=vector,
        payload={
            "Country": row["country"],
            "City": row["city"],
            "Activities": row["activities"],
            "test": True  # Mark as test data
        }
    )
    test_points.append(point)
    print(f"Created test point {1000 + i}: {row['city']}, {row['country']}")

# Upsert test points
print(f"\nUpserting {len(test_points)} test points...")
try:
    client.upsert(collection_name=collection_name, points=test_points)
    print("✅ Upsert successful!")
    
    # Verify the test points
    print("\n=== Verifying test points ===")
    for i in range(3):
        test_id = 1000 + i
        result = client.retrieve(collection_name=collection_name, ids=[test_id])
        if result:
            point = result[0]
            vector = point.vector
            payload = point.payload
            
            vector_status = f"✅ Vector: {len(vector)} dims" if vector else "❌ Vector: None"
            city = payload.get('City', 'Unknown')
            country = payload.get('Country', 'Unknown')
            
            print(f"Test ID {test_id}: {city}, {country} | {vector_status}")
        else:
            print(f"Test ID {test_id}: ❌ Not found")
            
except Exception as e:
    print(f"❌ Upsert failed: {e}")

print("\n=== Next Steps ===")
print("If the test points work (have valid vectors), then you need to:")
print("1. Re-run your original embedding script with the fixed embed_text function")
print("2. Or manually check why the original vectors are None")
print("3. The recommendation system will work once vectors are properly stored")

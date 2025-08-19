"""
Test specific user preferences to see why vectors are None
"""
from qdrant_client import QdrantClient
from config.config import Config

# Initialize Qdrant client using environment values
client = QdrantClient(url=Config.QDRANT_URL, api_key=Config.QDRANT_API_KEY)
collection_name = Config.COLLECTION_NAME

# Test user_1's liked destinations
user_1_likes = [1, 5, 12, 22]
user_1_dislikes = [8, 15]

print("=== Testing user_1's liked destinations ===")
for dest_id in user_1_likes:
    try:
        result = client.retrieve(collection_name=collection_name, ids=[dest_id])
        if result:
            point = result[0]
            vector = point.vector
            payload = point.payload
            
            vector_status = f"✅ Vector: {len(vector)} dims" if vector else "❌ Vector: None"
            city = payload.get('City', 'Unknown')
            country = payload.get('Country', 'Unknown')
            
            print(f"ID {dest_id}: {city}, {country} | {vector_status}")
        else:
            print(f"ID {dest_id}: ❌ Not found")
    except Exception as e:
        print(f"ID {dest_id}: ❌ Error: {e}")

print("\n=== Testing user_1's disliked destinations ===")
for dest_id in user_1_dislikes:
    try:
        result = client.retrieve(collection_name=collection_name, ids=[dest_id])
        if result:
            point = result[0]
            vector = point.vector
            payload = point.payload
            
            vector_status = f"✅ Vector: {len(vector)} dims" if vector else "❌ Vector: None"
            city = payload.get('City', 'Unknown')
            country = payload.get('Country', 'Unknown')
            
            print(f"ID {dest_id}: {city}, {country} | {vector_status}")
        else:
            print(f"ID {dest_id}: ❌ Not found")
    except Exception as e:
        print(f"ID {dest_id}: ❌ Error: {e}")

print("\n=== Testing collection info ===")
try:
    collection_info = client.get_collection(collection_name)
    print(f"Collection: {collection_name}")
    print(f"Points count: {collection_info.points_count}")
    print(f"Vector config: {collection_info.config.params.vectors}")
except Exception as e:
    print(f"Error getting collection info: {e}")

"""
Qdrant repository for collection management, insertion, and search operations.
This class provides a complete interface for interacting with Qdrant vector database
for storing and retrieving travel destination data with embeddings.
"""
from qdrant_client import QdrantClient
from qdrant_client.http.models import VectorParams, Distance, PointStruct
from typing import List, Dict, Any, Optional
import pandas as pd


class QdrantRepository:
    """
    A repository class for managing Qdrant vector database operations.
    
    This class handles:
    - Collection creation and management
    - Data insertion with embeddings
    - Vector similarity search
    - Point retrieval and updates
    
    Attributes:
        client (QdrantClient): The Qdrant client instance
        dimensions (int): Vector dimensions for embeddings
        default_collection (str): Default collection name to use
    """
    
    def __init__(self, url: str, api_key: str, dimensions: int, default_collection: str = "Experiences_v2"):
        """
        Initialize the Qdrant repository.
        
        Args:
            url (str): Qdrant server URL
            api_key (str): API key for authentication
            dimensions (int): Vector dimensions (e.g., 768 for LaBSE)
            default_collection (str): Default collection name
        """
        self.client = QdrantClient(url=url, api_key=api_key)
        self.dimensions = dimensions
        self.default_collection = default_collection

    def recreate_collection(self, collection_name: Optional[str] = None) -> None:
        """
        Recreate a collection with the specified vector configuration.
        
        Args:
            collection_name (str, optional): Name of the collection. 
                                           Uses default_collection if not provided.
        """
        collection_name = collection_name or self.default_collection
        self.client.recreate_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=self.dimensions, distance=Distance.DOT)
        )
        print(f"✅ Collection '{collection_name}' recreated successfully")

    def insert_experiences_to_qdrant(self, data: pd.DataFrame, embedder, 
                                   collection_name: Optional[str] = None, 
                                   batch_size: int = 50) -> None:
        """
        Insert travel experiences data into Qdrant with embeddings.
        
        Args:
            data (pd.DataFrame): DataFrame containing travel data with columns:
                               - city: City name
                               - country: Country name  
                               - activities: List or string of activities
            embedder: Embedding model/function with embed_text method
            collection_name (str, optional): Target collection name
            batch_size (int): Number of points to insert per batch
        
        Expected DataFrame structure:
            | city     | country | activities                    |
            |----------|---------|-------------------------------|
            | Dubai    | UAE     | shopping, beaches, skydiving  |
            | Paris    | France  | museums, cafes, art galleries |
        """
        collection_name = collection_name or self.default_collection
        points = []
        
        print(f"🔄 Starting insertion of {len(data)} destinations into '{collection_name}'...")
        
        for index, row in data.iterrows():
            try:
                # Construct descriptive text for embedding
                text = f"City: {row['city']}. Country: {row['country']}. Activities: {row['activities']}."
                
                # Generate embedding vector
                vector = embedder.embed_text(text) if hasattr(embedder, 'embed_text') else embedder.encode(text).tolist()
                
                # Validate vector
                if vector is None or len(vector) != self.dimensions:
                    print(f"⚠️  Invalid vector for {row['city']}, {row['country']} - skipping")
                    continue
                
                # Create point structure
                point = PointStruct(
                    id=index,  # Use DataFrame index as unique ID
                    vector=vector,
                    payload={
                        "City": str(row["city"]),
                        "Country": str(row["country"]),
                        "Activities": str(row["activities"])
                    }
                )
                points.append(point)
                
            except Exception as e:
                print(f"❌ Error processing row {index}: {e}")
                continue
        
        # Insert in batches
        total_inserted = 0
        for i in range(0, len(points), batch_size):
            batch = points[i:i + batch_size]
            try:
                self.client.upsert(collection_name=collection_name, points=batch)
                total_inserted += len(batch)
                print(f"✅ Inserted batch {i//batch_size + 1}: points {i} to {i + len(batch) - 1}")
            except Exception as e:
                print(f"❌ Failed to insert batch {i//batch_size + 1}: {e}")
        
        print(f"🎉 Successfully inserted {total_inserted}/{len(data)} destinations")

    def search_experiences(self, query_text: str, embedder, 
                          collection_name: Optional[str] = None, 
                          top_k: int = 10) -> List[Any]:
        """
        Search for similar experiences using vector similarity.
        
        Args:
            query_text (str): Search query text
            embedder: Embedding model/function
            collection_name (str, optional): Collection to search in
            top_k (int): Number of results to return
            
        Returns:
            List[ScoredPoint]: Search results with scores and payloads
        """
        collection_name = collection_name or self.default_collection
        
        try:
            # Generate query vector
            query_vector = embedder.embed_text(query_text) if hasattr(embedder, 'embed_text') else embedder.encode(query_text).tolist()
            
            # Perform search
            results = self.client.search(
                collection_name=collection_name,
                query_vector=query_vector,
                limit=top_k
            )
            
            return results
            
        except Exception as e:
            print(f"❌ Search error: {e}")
            return []

    def get_card_by_id(self, card_id: int, 
                            collection_name: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Retrieve a specific card by its ID.
        
        Args:
            card_id (int): The card ID to retrieve
            collection_name (str, optional): Collection to search in
            
        Returns:
            Dict containing card information or None if not found
        """
        collection_name = collection_name or self.default_collection
        
        try:
            results = self.client.retrieve(
                collection_name=collection_name,
                ids=[card_id]
            )
            
            if results:
                result = results[0]
                activities = result.payload.get('Activities', '')
                
                # Normalize activities to list format
                if isinstance(activities, str):
                    try:
                        import ast
                        activities = ast.literal_eval(activities)
                    except:
                        activities = [a.strip() for a in activities.split(',') if a.strip()]
                elif not isinstance(activities, list):
                    activities = []
                
                return {
                    'id': result.id,
                    'city': result.payload.get('City', 'Unknown'),
                    'country': result.payload.get('Country', 'Unknown'),
                    'activities': activities,
                }
            return None
            
        except Exception as e:
            print(f"❌ Retrieval error for ID {card_id}: {e}")
            return None
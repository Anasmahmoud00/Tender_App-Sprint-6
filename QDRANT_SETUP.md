# Setup Guide: Qdrant-Only Tabaani Recommendation System

## Overview
This simplified setup uses only Qdrant vector database for recommendations, removing the heavy CSV processing from your laptop.

## Prerequisites
1. **Qdrant Cloud Account**: Sign up at https://cloud.qdrant.io/
2. **API Credentials**: Get your Qdrant URL and API key

## Step 1: Setup Qdrant Cloud
1. Create account at https://cloud.qdrant.io/
2. Create a new cluster
3. Note your:
   - Cluster URL (e.g., `https://xyz.us-east-1-0.aws.cloud.qdrant.io:6333`)
   - API Key

## Step 2: Update Configuration
Edit `web_app.py` lines 17-19:
```python
QDRANT_URL = "your-actual-qdrant-url"
QDRANT_API_KEY = "your-actual-api-key"
COLLECTION_NAME = "destinations"
```

## Step 3: Embed Your Data
Run the embedding script to populate Qdrant:
```bash
# Update embed_activities_to_qdrant.py with your credentials first
python embed_activities_to_qdrant.py
```

This will:
- Load your `Data/activities.csv`
- Create embeddings for each destination
- Store everything in Qdrant cloud

## Step 4: Run the Application
```bash
python web_app.py
```

## What This Setup Does
✅ **Lightweight**: No CSV processing on your laptop  
✅ **Fast**: Pre-computed embeddings in Qdrant  
✅ **Scalable**: Can handle millions of destinations  
✅ **Smart**: Every 3rd card is exploration, others are personalized  

## Files Used
- `web_app.py`: Updated to use Qdrant-only service
- `app/services/recommendation_service_simple.py`: Lightweight Qdrant service
- `embed_activities_to_qdrant.py`: One-time data embedding script

## Testing the Logic
The system will:
1. Cards 1, 2: Personalized recommendations based on likes
2. Card 3: Random exploration or dislike-similar 
3. Cards 4, 5: Personalized again
4. Card 6: Exploration again
5. And so on...

## Verification
Check the console logs when running - they'll show:
```
Card 1: PREFERENCE-BASED CARD
Card 2: PREFERENCE-BASED CARD  
Card 3: EXPLORATION CARD
```

This confirms the "every 3rd card exploration" logic is working!

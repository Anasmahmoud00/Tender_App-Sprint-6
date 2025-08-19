# Tabaani Travel Recommendation System - Complete Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Data Structure](#data-structure)
4. [Code Components](#code-components)
5. [API Endpoints](#api-endpoints)
6. [Recommendation Logic](#recommendation-logic)
7. [Frontend Components](#frontend-components)
8. [How the System Works](#how-the-system-works)
9. [Setup and Deployment](#setup-and-deployment)
10. [Testing and Debugging](#testing-and-debugging)

---

## System Overview

Tabaani is a **Tinder-like travel recommendation system** that suggests destinations based on user preferences using AI-powered similarity matching. Users swipe right (like) or left (skip) on destination cards, and the system learns their preferences to provide personalized recommendations.

### Key Features
- ✅ **Swipe Interface**: Tinder-like UI for destination cards
- ✅ **AI Recommendations**: Vector similarity using LaBSE embeddings
- ✅ **Personalization**: Every 3rd card is exploration, others are personalized
- ✅ **User Tracking**: Session-based user management with persistent preferences
- ✅ **Real-time Learning**: System adapts as users interact with destinations

---

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Flask Backend  │    │   Qdrant Cloud  │
│   (HTML/CSS/JS) │◄──►│   (Python)       │◄──►│   (Vector DB)   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │   CSV Files      │
                       │   (User Prefs)   │
                       └──────────────────┘
```

### Technology Stack
- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Vector Database**: Qdrant Cloud
- **AI Model**: LaBSE (Language-Agnostic BERT Sentence Embedding)
- **Data Storage**: CSV files for user preferences
- **Session Management**: Flask sessions with UUID

---

## Data Structure

### 1. Activities Data (`Data/activities.csv`)
```csv
city,country,activities
Abu Dhabi,United Arab Emirates,"[""Ferrari World"", ""Sheikh Zayed Mosque"", ...]"
Agadir,Morocco,"[""Beach Resort"", ""Surfing"", ...]"
```
- **Purpose**: Source data for destinations
- **Embedded in**: Qdrant vector database
- **ID Mapping**: Row index = Qdrant point ID

### 2. User Preferences (`Data/user_destination_preferences.csv`)
```csv
userId,destinationId,like
user_1,1,1
user_1,5,1
user_1,8,0
f9d865c5-508f-44b1-b48a-1857c2446471,275,1
```
- **Purpose**: Track user likes/dislikes
- **userId**: Session UUID or test user ID
- **destinationId**: References row index in activities.csv
- **like**: 1=liked, 0=disliked

### 3. Qdrant Vector Database
```json
{
  "id": 1,
  "vector": [0.123, -0.456, ...],  // 768-dimensional LaBSE embedding
  "payload": {
    "City": "Abu Dhabi",
    "Country": "United Arab Emirates", 
    "Activities": "[\"Ferrari World\", \"Sheikh Zayed Mosque\"]"
  }
}
```
- **Collection**: "Experiences_v2"
- **Vector**: Text embedding of "City: X. Country: Y. Activities: Z."
- **Payload**: Original destination data

---

## Code Components

### 1. Flask Web Server (`web_app.py`)

```python
# Main application entry point
app = Flask(__name__)
CORS(app)  # Enable cross-origin requests

# Qdrant Configuration
QDRANT_URL = "https://2720c4f3-26b6-47e3-8223-4ffbe7561a20.us-west-2-0.aws.cloud.qdrant.io"
QDRANT_API_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
COLLECTION_NAME = "Experiences_v2"

# Initialize recommendation service
recommendation_service = RecommendationService(
    qdrant_url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
    collection_name=COLLECTION_NAME
)
```

**Key Functions:**
- Session management with UUIDs
- API endpoint routing
- CORS handling for frontend requests

### 2. Recommendation Service (`app/services/recommendation_service_simple.py`)

**Core Class**: `RecommendationService`

#### Key Methods:

##### `__init__(qdrant_url, qdrant_api_key, collection_name)`
- Initializes Qdrant client
- Loads existing user preferences from CSV
- Sets up user tracking dictionaries

##### `get_next_recommendations(user_id, count=5)`
- **Main recommendation engine**
- Implements "every 3rd card exploration" logic
- Returns list of destination dictionaries

```python
# Card position logic
if card_position % 3 == 0:
    # Exploration card (random or dislike-similar)
    rec = self._get_random_recommendation(user_id)
else:
    # Personalized card (based on likes)
    rec = self._get_similarity_based_recommendation(user_id)
```

##### `record_user_action(user_id, destination_id, action)`
- Records like/skip actions
- Updates in-memory preferences
- Appends to CSV file
- Handles preference changes (like→dislike, dislike→like)

##### `_get_similarity_based_recommendation(user_id)`
- Uses user's liked destinations as reference
- Creates search query from liked destination
- Searches Qdrant for similar destinations
- Filters out already seen destinations

##### `_get_random_recommendation(user_id)`
- Uses diverse search queries for exploration
- Queries: "beach resort", "mountain hiking", "cultural city", etc.
- Ensures variety in recommendations

### 3. Frontend Components

#### Main Template (`ui/templates/index.html`)
```html
<div id="card-container">
    <!-- Destination cards generated here -->
</div>

<div class="actions">
    <button id="skip-btn" class="action-btn skip">👎</button>
    <button id="info-btn" class="action-btn info">ℹ️</button>
    <button id="like-btn" class="action-btn like">👍</button>
</div>
```

#### JavaScript (`ui/static/js/app.js`)
**Key Functions:**

##### `loadDestinations()`
- Fetches recommendations from `/api/destinations`
- Creates card elements
- Handles empty results

##### `createCard(destination)`
- Generates destination card HTML
- Formats activities, rating, location
- Adds recommendation type indicators

##### `recordAction(destinationId, action)`
- Sends user action to `/api/user-actions`
- Provides user feedback
- Triggers next card load

#### CSS (`ui/static/css/style.css`)
- Modern card design with background images
- Swipe animations and transitions
- Responsive layout for mobile/desktop
- Recommendation type indicators

---

## API Endpoints

### 1. `GET /`
**Purpose**: Serve main application page  
**Returns**: HTML template with swipe interface  
**Session**: Creates user UUID if not exists

### 2. `GET /api/destinations`
**Purpose**: Get personalized destination recommendations  
**Response**:
```json
[
  {
    "id": 275,
    "city": "Cairo",
    "country": "Egypt",
    "activities": ["Pyramids", "Museums", "Nile Cruise"],
    "rating": 4.5,
    "description": "Discover the beauty and culture of Cairo, Egypt with Pyramids, Museums, Nile Cruise.",
    "recommendation_type": "PREFERENCE_BASED",
    "card_position": 1,
    "similarity_score": 0.85
  }
]
```

**Headers**: 
- Uses session user_id
- Generates UUID if new user

### 3. `POST /api/user-actions`
**Purpose**: Record user like/skip actions  
**Request Body**:
```json
{
  "destinationId": 275,
  "city": "Cairo",
  "country": "Egypt",
  "action": "like"
}
```

**Response**:
```json
{
  "message": "Action recorded successfully",
  "nextRecommendations": [...],
  "feedback": "Great choice! Based on your preferences..."
}
```

**Side Effects**:
- Updates user preferences in memory
- Appends to CSV file
- Affects future recommendations

### 4. `GET /api/destination/<int:destination_id>`
**Purpose**: Get detailed destination information  
**Response**:
```json
{
  "id": 275,
  "city": "Cairo", 
  "country": "Egypt",
  "activities": ["Pyramids", "Museums", "Nile Cruise"],
  "totalActivities": 25
}
```

---

## Recommendation Logic

### 1. Card Position Algorithm
```python
card_position = current_card_position + i + 1

if card_position % 3 == 0:
    # EXPLORATION CARD
    if user_has_dislikes and random.random() < 0.5:
        recommendation = dislike_similar_recommendation()  # Might change mind
    else:
        recommendation = random_recommendation()  # Pure exploration
else:
    # PERSONALIZED CARD  
    recommendation = similarity_based_recommendation()  # Based on likes
```

### 2. Similarity Matching Process

#### Step 1: Get User's Liked Destinations
```python
liked_destinations = [1, 5, 12, 22]  # From user preferences
```

#### Step 2: Retrieve Destination Info
```python
# For destination ID 1 (Abu Dhabi)
destination_info = {
    "City": "Abu Dhabi",
    "Country": "United Arab Emirates", 
    "Activities": "[\"Ferrari World\", \"Sheikh Zayed Mosque\"]"
}
```

#### Step 3: Create Search Query
```python
search_query = "City: Abu Dhabi. Country: United Arab Emirates. Activities: Ferrari World, Sheikh Zayed Mosque."
```

#### Step 4: Vector Search in Qdrant
```python
# Embed search query using LaBSE
query_vector = embed_text(search_query)  # 768-dimensional vector

# Search for similar destinations
results = qdrant_client.search(
    collection_name="Experiences_v2",
    query_vector=query_vector,
    limit=50
)
```

#### Step 5: Filter and Return
```python
# Filter out already seen destinations
for result in results:
    if result.id not in user_seen_destinations:
        return format_recommendation(result)
```

### 3. Recommendation Types

| Type | When | Purpose | Example |
|------|------|---------|---------|
| `PREFERENCE_BASED` | Cards 1, 2, 4, 5, 7, 8... | Learn user preferences | Similar to liked destinations |
| `RANDOM_EXPLORATION` | Every 3rd card | Discover new interests | Beach, mountain, cultural variety |
| `DISLIKE_SIMILAR` | Every 3rd card (50% chance) | Challenge assumptions | Similar to disliked (might change mind) |

---

## How the System Works

### 1. User Journey Flow

```
1. User visits website
   ↓ 
2. Flask creates session UUID
   ↓
3. Frontend requests recommendations (/api/destinations)
   ↓
4. Backend determines card type (personalized vs exploration)
   ↓
5. For personalized: searches Qdrant based on user likes
   For exploration: uses diverse queries or dislike-similar
   ↓
6. Returns filtered recommendations (excluding seen destinations)
   ↓
7. Frontend displays cards with swipe interface
   ↓
8. User swipes (like/skip)
   ↓
9. Frontend sends action to backend (/api/user-actions)
   ↓
10. Backend updates preferences and saves to CSV
    ↓
11. Next recommendations influenced by new preference
    ↓
12. Loop continues...
```

### 2. Data Flow Diagram

```
┌─────────────┐    GET /api/destinations    ┌──────────────┐
│  Frontend   │◄──────────────────────────►│   Flask      │
│             │                             │   Server     │
│  - Display  │    POST /api/user-actions   │              │
│  - Swipe    │◄──────────────────────────►│  - Session   │
│  - Actions  │                             │  - Routing   │
└─────────────┘                             └──────┬───────┘
                                                   │
                                                   ▼
┌─────────────────────────────────────────────────────────────┐
│                Recommendation Service                        │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   Memory     │  │   Qdrant     │  │   CSV File   │     │
│  │              │  │              │  │              │     │
│  │ - User prefs │  │ - Vectors    │  │ - Persist    │     │
│  │ - Card count │  │ - Search     │  │ - User actions│     │
│  │ - Seen items │  │ - Similarity │  │ - Load/Save  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### 3. Startup Sequence

1. **Flask Application Start**
   ```python
   # web_app.py
   app = Flask(__name__)
   recommendation_service = RecommendationService(...)
   ```

2. **Service Initialization**
   ```python
   # recommendation_service_simple.py
   self.client = QdrantClient(url=..., api_key=...)
   self._load_existing_preferences()  # Load from CSV
   ```

3. **Load User Preferences**
   ```python
   # Read user_destination_preferences.csv
   # Parse into memory: {user_id: {liked: [...], disliked: [...], seen: set()}}
   ```

4. **Ready for Requests**
   ```bash
   * Running on http://127.0.0.1:5000
   * Debug mode: off
   ```

---

## Setup and Deployment

### 1. Prerequisites
```bash
# Python packages
pip install flask flask-cors pandas numpy sentence-transformers qdrant-client

# Or install from requirements
pip install -r requirements.txt
```

### 2. Environment Configuration
```python
# Update web_app.py with your Qdrant credentials
QDRANT_URL = "your-qdrant-url"
QDRANT_API_KEY = "your-api-key"
COLLECTION_NAME = "Experiences_v2"
```

### 3. Data Preparation
1. **Activities CSV**: Place your destination data in `Data/activities.csv`
2. **Embed Data**: Run embedding script to populate Qdrant
3. **Test Data**: Add sample users to `Data/user_destination_preferences.csv`

### 4. Running the Application
```bash
# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Start Flask server
python web_app.py

# Access application
# http://localhost:5000
```

### 5. Production Deployment
- Use WSGI server (Gunicorn, uWSGI)
- Set up reverse proxy (Nginx)
- Configure SSL/HTTPS
- Environment variables for sensitive data
- Database backup strategy for CSV files

---

## Testing and Debugging

### 1. Test Scripts

#### `test_id_mapping.py`
- Verifies destination ID mapping between CSV and Qdrant
- Tests retrieve functionality
- Confirms data consistency

#### `test_user_vectors.py`
- Checks if vectors are properly stored in Qdrant
- Debugs None vector issues
- Validates embedding quality

### 2. Debug Features

#### Console Logging
```python
print(f"Card {card_position}: {'EXPLORATION' if card_position % 3 == 0 else 'PREFERENCE-BASED'}")
print(f"User stats: {len(likes)} likes, {len(dislikes)} dislikes")
```

#### Frontend Debug Indicators
```html
<div class="rec-type">✨ For You</div>     <!-- PREFERENCE_BASED -->
<div class="rec-type">🎲 Random</div>      <!-- RANDOM_EXPLORATION -->
<div class="rec-type">🔄 Mind Change</div> <!-- DISLIKE_SIMILAR -->
```

### 3. Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| "Unknown City, Unknown Country" | Field name mismatch | Check Qdrant payload uses "City", "Country", "Activities" |
| All vectors are None | Embedding failed during data insertion | Re-run embedding script with error checking |
| Same recommendations repeated | Poor filtering logic | Verify seen_destinations contains all user interactions |
| No personalized recommendations | Empty user preferences | Ensure CSV loading works correctly |

### 4. Performance Monitoring
- Track recommendation response times
- Monitor Qdrant search latency  
- Log user interaction patterns
- Measure recommendation quality metrics

---

## API Response Examples

### Successful Destination Request
```json
{
  "status": "success",
  "data": [
    {
      "id": 42,
      "city": "Santorini",
      "country": "Greece", 
      "activities": ["Sunset Views", "Wine Tasting", "Beach Clubs"],
      "rating": 4.8,
      "description": "Discover the beauty and culture of Santorini, Greece with Sunset Views, Wine Tasting, Beach Clubs.",
      "recommendation_type": "PREFERENCE_BASED",
      "card_position": 4,
      "similarity_score": 0.92
    }
  ]
}
```

### User Action Response
```json
{
  "status": "success", 
  "message": "Action recorded successfully",
  "feedback": "Great choice! We'll find more destinations like Santorini for you.",
  "user_stats": {
    "total_likes": 8,
    "total_dislikes": 3,
    "total_seen": 11
  }
}
```

### Error Response
```json
{
  "status": "error",
  "message": "No recommendations available",
  "details": "All destinations in database have been seen by user"
}
```

---

## Conclusion

The Tabaani system successfully combines modern web technologies with AI-powered recommendations to create an engaging travel discovery experience. The architecture balances personalization with exploration, ensuring users discover both familiar and novel destinations while maintaining high performance through vector similarity search.

Key strengths:
- ✅ Scalable vector-based similarity matching
- ✅ Balanced recommendation strategy (personalized + exploration)
- ✅ Real-time preference learning
- ✅ Simple yet effective data structure
- ✅ Modern, intuitive user interface

The system is production-ready and can be extended with additional features like collaborative filtering, advanced user profiling, and multi-modal recommendations (images, reviews, etc.).

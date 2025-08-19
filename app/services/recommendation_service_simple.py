"""
Recommendation service for personalized destination suggestions
Uses Qdrant vector database for fast similarity search
"""
import pandas as pd
import numpy as np
import random
import os
from typing import List, Dict
from app.repositories.qdrant_repository import QdrantRepository
from config.config import Config
from app.services.embedding_service import EmbeddingService


class RecommendationService:
    def __init__(self, qdrant_url=None, qdrant_api_key=None, collection_name=None):
        """Initialize the recommendation service and load existing preferences."""
        if qdrant_url is None or qdrant_api_key is None or collection_name is None:
            qdrant_url = qdrant_url or Config.QDRANT_URL
            qdrant_api_key = qdrant_api_key or Config.QDRANT_API_KEY
            collection_name = collection_name or Config.COLLECTION_NAME

        # Repository abstraction (wraps Qdrant client)
        self.repo = QdrantRepository(url=qdrant_url, api_key=qdrant_api_key, dimensions=768, default_collection=collection_name)
        self.collection_name = collection_name

        # In-memory user state
        self.user_preferences: Dict = {}
        self.user_card_counts: Dict = {}

        # Embedding service
        self._embedder = EmbeddingService()

        self._load_existing_preferences()
    
    def _load_existing_preferences(self):
        """Load existing user preferences from CSV file"""
        try:
            preferences_df = pd.read_csv('Data/user_destination_preferences.csv')
            print(f"Loading existing preferences for {len(preferences_df)} records")
            
            for _, row in preferences_df.iterrows():
                user_id = str(row['userId'])
                destination_id = int(row['destinationId'])  # Ensure it's an integer
                is_liked = bool(row['like'])
                # if the user doesn't exist, create a new entry
                if user_id not in self.user_preferences:
                    self.user_preferences[user_id] = {
                        'liked_destinations': [],
                        'disliked_destinations': [],
                        'seen_destinations': set()
                    }
                
                preferences = self.user_preferences[user_id]
                preferences['seen_destinations'].add(destination_id)  # Add as integer
                
                if is_liked:
                    if destination_id not in preferences['liked_destinations']:
                        preferences['liked_destinations'].append(destination_id)
                else:
                    if destination_id not in preferences['disliked_destinations']:
                        preferences['disliked_destinations'].append(destination_id)
            
            print(f"Loaded preferences for {len(self.user_preferences)} users")
            
        except FileNotFoundError:
            print("No existing preferences file found, starting fresh")
        except Exception as e:
            print(f"Error loading existing preferences: {e}")

    def _search_text(self, text: str, limit: int = 20):
        """Helper to perform a text-based search via repository (deduplicated)."""
        return self.repo.search_experiences(query_text=text, embedder=self._embedder, top_k=limit)

    def get_destination_details(self, destination_id: int):
        """Public method to retrieve destination details via repository."""
        return self.repo.get_card_by_id(destination_id, collection_name=self.collection_name)

    def get_user_preferences(self, user_id: str) -> Dict:
        """Get user's liked and disliked destinations"""
        if user_id not in self.user_preferences:
            self.user_preferences[user_id] = {
                'liked_destinations': [],
                'disliked_destinations': [],
                'seen_destinations': set()
            }
        prefs = self.user_preferences[user_id]
        if os.getenv("DEBUG_PREFERENCES") == "1":
            print(f"[DEBUG_PREFERENCES] User {user_id}: {len(prefs['liked_destinations'])} likes, {len(prefs['disliked_destinations'])} dislikes, {len(prefs['seen_destinations'])} seen")
        return prefs

    def record_user_action(self, user_id: str, destination_id: int, action: str):
        """Record user like/dislike action"""
        preferences = self.get_user_preferences(user_id)
        preferences['seen_destinations'].add(destination_id)
        
        if action == 'like':
            if destination_id not in preferences['liked_destinations']:
                preferences['liked_destinations'].append(destination_id)
            # Remove from dislikes if it was there
            if destination_id in preferences['disliked_destinations']:
                preferences['disliked_destinations'].remove(destination_id)
        elif action == 'skip':
            if destination_id not in preferences['disliked_destinations']:
                preferences['disliked_destinations'].append(destination_id)
            # Remove from likes if it was there
            if destination_id in preferences['liked_destinations']:
                preferences['liked_destinations'].remove(destination_id)
        
        # Save to CSV file (append mode)
        try:
            like_value = 1 if action == 'like' else 0
            new_row = pd.DataFrame({
                'userId': [user_id],
                'destinationId': [destination_id],
                'like': [like_value]
            })
            new_row.to_csv('Data/user_destination_preferences.csv', mode='a', header=False, index=False)
        except Exception as e:
            print(f"Error saving user action: {e}")

        
    def get_next_recommendations(self, user_id: str, count: int = 5) -> List[Dict]:
        """Get personalized recommendations using Qdrant with proper user profile"""
        
        # Initialize card count for user
        if user_id not in self.user_card_counts:
            self.user_card_counts[user_id] = 0
        
        preferences = self.get_user_preferences(user_id)
        current_card_position = self.user_card_counts[user_id]
        
        print(f"\n=== RECOMMENDATION REQUEST ===")
        print(f"User: {user_id}")
        print(f"Current card position: {current_card_position}")
        print(f"User stats: {len(preferences['liked_destinations'])} likes, {len(preferences['disliked_destinations'])} dislikes, {len(preferences['seen_destinations'])} seen")
        
        # Get user's preference profile (combine all likes and dislikes)
        user_profile_text = self._build_user_profile(preferences)
        
        # Get candidate destinations based on user profile
        if user_profile_text:
            print(f"  → Searching based on user profile")
            candidate_destinations = self._search_based_on_profile(user_profile_text, preferences['seen_destinations'])
        else:
            print(f"  → No user profile available, using random candidates")
            candidate_destinations = self._get_random_candidates(preferences['seen_destinations'])
        
        # Apply recommendation logic (every 3rd card = exploration)
        recommendations = []
        for i in range(count):
            card_position = current_card_position + i + 1
            
            if card_position % 3 == 0:
                # Every 3rd card: exploration (dislike-similar preferred, random fallback)
                print(f"Card {card_position}: EXPLORATION CARD")
                rec = self._get_exploration_recommendation(preferences['seen_destinations'], user_id)
                rec_type = "EXPLORATION"
            else:
                # Regular cards: personalized based on user profile
                print(f"Card {card_position}: PREFERENCE-BASED CARD")
                if candidate_destinations:
                    rec = candidate_destinations.pop(0)  # Take next from candidates
                    rec_type = "PREFERENCE_BASED"
                else:
                    # Fallback to exploration if no more candidates
                    rec = self._get_exploration_recommendation(preferences['seen_destinations'], user_id)
                    rec_type = "FALLBACK_EXPLORATION"
            
            if rec:
                rec['recommendation_type'] = rec_type
                rec['card_position'] = card_position
                recommendations.append(rec)
                print(f"  ✅ Added destination: {rec.get('city', 'Unknown')}, {rec.get('country', 'Unknown')}")
            else:
                print(f"  ❌ No recommendation found for position {card_position}")
        
        # Update user's card count
        self.user_card_counts[user_id] = current_card_position + len(recommendations)
        
        print(f"=== RETURNING {len(recommendations)} RECOMMENDATIONS ===\n")
        return recommendations
    def _build_user_profile(self, preferences: Dict) -> str:
        """Build user profile text from likes and dislikes"""
        try:
            profile_parts = []
            
            # Get info about liked destinations
            if preferences['liked_destinations']:
                print(f"  → Building profile from {len(preferences['liked_destinations'])} liked destinations")
                # We can use some of the liked  cards not all for better response
                for dest_id in preferences['liked_destinations']:  
                    card = self.repo.get_card_by_id(dest_id, collection_name=self.collection_name)
                    if card:
                        city = card.get('city', '')
                        country = card.get('country', '')
                        activities = card.get('activities', '')
                        profile_parts.append(f"City: {city}. Country: {country}. Activities: {activities}.")
            
            # Combine all liked destinations into one profile
            if profile_parts:
                user_profile = " ".join(profile_parts)
                print(f"  → User profile: {user_profile[:100]}...")
                return user_profile
            
            return ""
            
        except Exception as e:
            print(f"  → Error building user profile: {e}")
            return ""
    
    def _search_based_on_profile(self, profile_text: str, seen_destinations: set) -> List[Dict]:
        """Search for destinations similar to user profile"""
        try:
            print(f"  → Searching with profile text: {profile_text[:100]}...")
            print(f"  → Excluding {len(seen_destinations)} seen destinations: {list(seen_destinations)[:10]}...")
            
            # Search for destinations similar to user's liked destinations
            search_results = self._search_text(profile_text, limit=20)
            
            candidates = []
            for result in search_results:
                # Ensure consistent data types for comparison
                result_id = int(result.id) if result.id is not None else None
                if result_id is not None and result_id not in seen_destinations:
                    formatted_result = self._format_qdrant_result(result)
                    if formatted_result:
                        candidates.append(formatted_result)
                        print(f"    ✅ Added unseen destination {result_id}: {formatted_result.get('city', 'Unknown')}")
                else:
                    print(f"    🚫 Skipped seen destination {result_id}")

            print(f"  → Found {len(candidates)} personalized candidates out of {len(search_results)} total")
            return candidates
            
        except Exception as e:
            print(f"  → Error in profile-based search: {e}")
            return []
    
    def _get_random_candidates(self, seen_destinations: set) -> List[Dict]:
        """Get random destination candidates"""
        try:
            random_query = random.choice([
                "beach resort vacation",
                "mountain hiking adventure", 
                "cultural city exploration",
                "desert safari experience",
                "historical monuments tour"
            ])
            print(f"  → Random search with query: {random_query}")
            print(f"  → Excluding {len(seen_destinations)} seen destinations")
            
            search_results = self._search_text(random_query, limit=20)
            
            candidates = []
            for result in search_results:
                # Ensure consistent data types for comparison
                result_id = int(result.id) if result.id is not None else None
                if result_id is not None and result_id not in seen_destinations:
                    formatted_result = self._format_qdrant_result(result)
                    if formatted_result:
                        candidates.append(formatted_result)
                        print(f"    ✅ Added random candidate {result_id}: {formatted_result.get('city', 'Unknown')}")
                else:
                    print(f"    🚫 Skipped seen destination {result_id}")

            random.shuffle(candidates)
            print(f"  → Found {len(candidates)} random candidates out of {len(search_results)} total")
            return candidates
            
        except Exception as e:
            print(f"  → Error getting random candidates: {e}")
            return []
    
    def _get_exploration_recommendation(self, seen_destinations: set, user_id: str = None) -> Dict:
        """Get a single exploration recommendation - prefer dislike-similar over random"""
        try:
            # If user has dislikes, try dislike-similar first (more insightful exploration)
            if user_id and hasattr(self, 'user_preferences') and user_id in self.user_preferences:
                preferences = self.user_preferences[user_id]
                if preferences['disliked_destinations']:
                    print(f"  → Trying dislike-similar exploration (user has {len(preferences['disliked_destinations'])} dislikes)")
                    dislike_rec = self._get_dislike_similar_recommendation(user_id)
                    if dislike_rec:
                        return dislike_rec
                    print(f"  → Dislike-similar failed, falling back to random")
            
            # Fallback to random exploration
            candidates = self._get_random_candidates(seen_destinations)
            return candidates[0] if candidates else None
        except:
            return None

    def _get_similarity_based_recommendation(self, user_id: str) -> Dict:
        """Get recommendation based on user's liked destinations using Qdrant search"""
        preferences = self.get_user_preferences(user_id)
        
        if not preferences['liked_destinations']:
            # No likes yet, return random
            print(f"  → No likes found for user {user_id}, returning random recommendation")
            return self._get_random_recommendation(user_id)
        
        try:
            # Get info about a liked destination to use as search query
            reference_dest_id = preferences['liked_destinations'][-1]  # Use most recent like
            print(f"  → Using liked destination {reference_dest_id} as reference")
            
            card = self.repo.get_card_by_id(reference_dest_id, collection_name=self.collection_name)
            if not card:
                print(f"  → Reference destination {reference_dest_id} not found, using random")
                return self._get_random_recommendation(user_id)
            city = card.get('city', '')
            country = card.get('country', '')
            activities = card.get('activities', '')
            
            # Create search query based on the liked destination
            search_query = f"City: {city}. Country: {country}. Activities: {activities}."
            print(f"  → Searching for destinations similar to '{city}, {country}'")
            
            # Use your working search method to find similar destinations
            search_results = self._search_text(search_query, limit=50)
            
            # Filter out seen destinations and return first unseen
            for result in search_results:
                if result.id not in preferences['seen_destinations']:
                    formatted_result = self._format_qdrant_result(result)
                    if formatted_result:
                        print(f"  → Found similar destination: {formatted_result.get('city', 'Unknown')}")
                        return formatted_result
            
            # If all similar destinations are seen, return random
            print(f"  → All similar destinations already seen, returning random")
            return self._get_random_recommendation(user_id)
            
        except Exception as e:
            print(f"Error in similarity search: {e}")
            return self._get_random_recommendation(user_id)

    def _get_random_recommendation(self, user_id: str) -> Dict:
        """Get a random unseen destination using Qdrant search"""
        preferences = self.get_user_preferences(user_id)
        
        try:
            # Use a random search query to get diverse results
            random_queries = [
                "beach resort vacation",
                "mountain hiking adventure", 
                "cultural city exploration",
                "desert safari experience",
                "historical monuments tour"
            ]
            random_query = random.choice(random_queries)
            
            search_results = self._search_text(random_query, limit=50)
            
            # Shuffle and find first unseen
            random.shuffle(search_results)
            for result in search_results:
                if result.id not in preferences['seen_destinations']:
                    formatted_result = self._format_qdrant_result(result)
                    if formatted_result:
                        return formatted_result
            
            return None
            
        except Exception as e:
            print(f"Error in random search: {e}")
            return None

    def _get_dislike_similar_recommendation(self, user_id: str) -> Dict:
        """Get recommendation similar to disliked destinations (for exploration)"""
        preferences = self.get_user_preferences(user_id)
        
        if not preferences['disliked_destinations']:
            return self._get_random_recommendation(user_id)
        
        try:
            # Get the last disliked destination info
            last_disliked_id = preferences['disliked_destinations'][-1]
            print(f"  → Getting info for disliked destination {last_disliked_id}")
            
            card = self.repo.get_card_by_id(last_disliked_id, collection_name=self.collection_name)
            if not card:
                print(f"  → Disliked destination {last_disliked_id} not found in Qdrant")
                return self._get_random_recommendation(user_id)
            city = card.get('city', '')
            country = card.get('country', '')
            activities = card.get('activities', '')
            
            search_text = f"City: {city}. Country: {country}. Activities: {activities}."
            print(f"  → Using disliked destination '{city}, {country}' for similarity search")
            
            # Search for similar destinations using working search method
            search_results = self._search_text(search_text, limit=50)
            
            # Filter out seen destinations
            for result in search_results:
                if result.id not in preferences['seen_destinations']:
                    return self._format_qdrant_result(result)
            
            return self._get_random_recommendation(user_id)
            
        except Exception as e:
            print(f"Error in dislike-similar search: {e}")
            return self._get_random_recommendation(user_id)


    def _format_qdrant_result(self, result) -> Dict:
        """Format Qdrant search result into recommendation format"""
        try:
            payload = result.payload
            
            # Extract the three main fields we have
            city = payload.get('City', payload.get('city', 'Unknown City'))
            country = payload.get('Country', payload.get('country', 'Unknown Country'))
            activities = payload.get('Activities', payload.get('activities', []))
            
            # Handle activities - parse if string, ensure it's a list
            if isinstance(activities, str):
                try:
                    import ast
                    activities = ast.literal_eval(activities)
                except:
                    activities = [activities] if activities else []
            elif not isinstance(activities, list):
                activities = []
            
            # Create a description from available data
            if activities:
                activity_text = ', '.join(activities[:3])
                description = f"Discover the beauty and culture of {city}, {country}. Enjoy activities like {activity_text}."
            else:
                description = f"Discover the beauty and culture of {city}, {country}."
            
            return {
                'id': result.id,
                'city': city,
                'country': country,
                'activities': activities,
                'description': description,
                'similarity_score': getattr(result, 'score', 0)
            }
        except Exception as e:
            print(f"Error formatting Qdrant result: {e}")
            return None

    def get_recommendations(self, user_id: str, count: int = 5) -> List[Dict]:
        """Legacy method for backwards compatibility"""
        return self.get_next_recommendations(user_id, count)

    def get_random_cards_for_new_user(self, count: int = 5) -> List[Dict]:
        """Get random cards for new users who have no preferences yet"""
        print(f"\n=== GETTING {count} RANDOM CARDS FOR NEW USER ===")
        
        # Use existing random candidate logic instead of duplicating
        candidates = self._get_random_candidates(set())  # Empty seen set for new users
        
        recommendations = []
        for i, candidate in enumerate(candidates[:count]):
            candidate['recommendation_type'] = "NEW_USER_RANDOM"
            candidate['card_position'] = i + 1
            recommendations.append(candidate)
            print(f"  ✅ Added random card {i + 1}: {candidate.get('city', 'Unknown')}, {candidate.get('country', 'Unknown')}")
        
        print(f"=== RETURNING {len(recommendations)} RANDOM CARDS ===\n")
        return recommendations

import random
from typing import List, Dict, Set, Any
from app.repositories.qdrant_repository import QdrantRepository
from app.services.embedding_service import EmbeddingService
from qdrant_client import models

class DestinationSearcher:
    def __init__(self, qdrant_repo: QdrantRepository, embedder: EmbeddingService, collection_name: str):
        self.repo = qdrant_repo
        self._embedder = embedder
        self.collection_name = collection_name

    def _format_qdrant_result(self, result: models.ScoredPoint) -> Dict[str, Any] | None:
        """Helper to format Qdrant search results into a consistent dictionary."""
        try:
            payload = result.payload
            city = payload.get('City', payload.get('city', 'Unknown City'))
            country = payload.get('Country', payload.get('country', 'Unknown Country'))
            activities = payload.get('Activities', payload.get('activities', []))

            if isinstance(activities, str):
                try:
                    import ast
                    activities = ast.literal_eval(activities)
                except (ValueError, SyntaxError):
                    activities = [a.strip() for a in activities.split(',') if a.strip()]
            elif not isinstance(activities, list):
                activities = []

            description = f"Discover the beauty and culture of {city}, {country}."
            if activities:
                activity_text = ', '.join(activities[:3])
                description += f" Enjoy activities like {activity_text}."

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

    def search_based_on_profile(self, profile_text: str, seen_destinations: set) -> List[Dict]:
        """Search for destinations similar to user profile, fetching a large candidate pool."""
        try:
            # --- FIX: Fetch a large pool to avoid recommendation exhaustion ---
            candidate_pool_size = 100
            
            print(f"  → Searching with profile text: {profile_text[:100]}...")
            print(f"  → Fetching a candidate pool of {candidate_pool_size} from Qdrant...")
            
            search_results = self.repo.search_experiences(query_text=profile_text, embedder=self._embedder, top_k=candidate_pool_size)
            
            unseen_candidates = []
            for result in search_results:
                result_id = int(result.id) if result.id is not None else None
                if result_id is not None and result_id not in seen_destinations:
                    formatted_result = self._format_qdrant_result(result)
                    if formatted_result:
                        unseen_candidates.append(formatted_result)

            print(f"  → Found {len(unseen_candidates)} new, personalized candidates out of {len(search_results)} total fetched.")
            return unseen_candidates
            
        except Exception as e:
            print(f"  → Error in profile-based search: {e}")
            return []

    def get_random_candidates(self, seen_destinations: set, count: int) -> List[Dict]:
        """Get random destination candidates, excluding seen ones."""
        try:
            random_query = random.choice([
                "beach resort vacation", "mountain hiking adventure", "cultural city exploration",
                "desert safari experience", "historical monuments tour"
            ])
            print(f"  → Random search with query: '{random_query}'")
            
            # Fetch more than needed to account for filtering seen items
            search_results = self.repo.search_experiences(query_text=random_query, embedder=self._embedder, top_k=count * 5)
            
            unseen_candidates = []
            for result in search_results:
                result_id = int(result.id) if result.id is not None else None
                if result_id is not None and result_id not in seen_destinations:
                    formatted_result = self._format_qdrant_result(result)
                    if formatted_result:
                        unseen_candidates.append(formatted_result)
            
            random.shuffle(unseen_candidates)
            print(f"  → Found {len(unseen_candidates)} random candidates.")
            return unseen_candidates[:count]
            
        except Exception as e:
            print(f"  → Error getting random candidates: {e}")
            return []

from typing import List, Dict
from app.repositories.qdrant_repository import QdrantRepository
from config.config import Config
from app.services.embedding_service import EmbeddingService
from app.services.destination_searcher import DestinationSearcher
from app.services.profile_builder import ProfileBuilder
from app.services.user_preferences_manager import UserPreferencesManager
from app.services.recommendation_strategy import RecommendationStrategy

class RecommendationService:
    def __init__(self, qdrant_url=None, qdrant_api_key=None, collection_name=None):
        """Initialize the recommendation service and its components."""
        qdrant_url = qdrant_url or Config.QDRANT_URL
        qdrant_api_key = qdrant_api_key or Config.QDRANT_API_KEY
        self.collection_name = collection_name or Config.COLLECTION_NAME

        # 1. Initialize the Embedding Service
        self._embedder = EmbeddingService()

        # --- FIX: Set vector dimension based on the loaded model ---
        vector_dimension = self._embedder._model.get_sentence_embedding_dimension()
        print(f"Initializing Qdrant repository with vector dimension: {vector_dimension}")

        # 2. Initialize the Qdrant Repository with the correct dimension
        self.repo = QdrantRepository(
            url=qdrant_url,
            api_key=qdrant_api_key,
            dimensions=vector_dimension,
            default_collection=self.collection_name
        )

        # 3. Initialize all other services
        self.user_preferences_manager = UserPreferencesManager()
        self.destination_searcher = DestinationSearcher(self.repo, self._embedder, self.collection_name)
        self.profile_builder = ProfileBuilder(self.repo, self.collection_name)
        self.recommendation_strategy = RecommendationStrategy(self.destination_searcher, self.profile_builder)
        
        # In-memory state for user card counts
        self.user_card_counts: Dict[str, int] = {}

    def get_destination_details(self, destination_id: int):
        """Public method to retrieve destination details."""
        return self.repo.get_card_by_id(destination_id, collection_name=self.collection_name)

    def get_user_preferences(self, user_id: str) -> Dict:
        """Get user's liked, disliked, and seen destinations."""
        return self.user_preferences_manager.get_user_preferences(user_id)

    def record_user_action(self, user_id: str, destination_id: int, action: str):
        """Record a user's like or skip action."""
        self.user_preferences_manager.record_user_action(user_id, destination_id, action)

    def get_next_recommendations(self, user_id: str, count: int = 5) -> List[Dict]:
        """Get the next batch of personalized recommendations."""
        if user_id not in self.user_card_counts:
            self.user_card_counts[user_id] = 0
        
        preferences = self.get_user_preferences(user_id)
        current_card_position = self.user_card_counts[user_id]
        
        print(f"\n=== RECOMMENDATION REQUEST ===")
        print(f"User: {user_id}")
        print(f"Current card position: {current_card_position}")
        print(f"User stats: {len(preferences['liked_destinations'])} likes, {len(preferences['disliked_destinations'])} dislikes, {len(preferences['seen_destinations'])} seen")
        
        recommendations = self.recommendation_strategy.get_next_recommendations(
            user_id, preferences, current_card_position, count
        )
        
        # Update user's card count
        self.user_card_counts[user_id] += len(recommendations)
        
        print(f"=== RETURNING {len(recommendations)} RECOMMENDATIONS ===\n")
        return recommendations

    def get_random_cards_for_new_user(self, count: int = 5) -> List[Dict]:
        """Get random cards for new users."""
        return self.recommendation_strategy.get_random_cards_for_new_user(count)

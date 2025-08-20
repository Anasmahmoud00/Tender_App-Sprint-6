from typing import Dict
from app.repositories.qdrant_repository import QdrantRepository

class ProfileBuilder:
    def __init__(self, qdrant_repo: QdrantRepository, collection_name: str):
        self.repo = qdrant_repo
        self.collection_name = collection_name

    def build_user_profile_text(self, liked_destinations: list) -> str:
        """Build user profile text from liked destinations."""
        profile_parts = []
        if liked_destinations:
            print(f"  → Building profile from {len(liked_destinations)} liked destinations")
            # We can use some of the liked cards not all for better response
            for dest_id in liked_destinations:
                card = self.repo.get_card_by_id(dest_id, collection_name=self.collection_name)
                if card:
                    city = card.get("city", "")
                    country = card.get("country", "")
                    activities = card.get("activities", "")
                    profile_parts.append(f"City: {city}. Country: {country}. Activities: {activities}.")
        
        if profile_parts:
            user_profile = " ".join(profile_parts)
            print(f"  → User profile: {user_profile[:100]}...")
            return user_profile
        
        return ""


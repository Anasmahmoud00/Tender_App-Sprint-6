from typing import List, Dict, Set
from app.services.destination_searcher import DestinationSearcher
from app.services.profile_builder import ProfileBuilder

class RecommendationStrategy:
    def __init__(self, destination_searcher: DestinationSearcher, profile_builder: ProfileBuilder):
        self.destination_searcher = destination_searcher
        self.profile_builder = profile_builder

    def get_next_recommendations(self, user_id: str, preferences: Dict, current_card_position: int, count: int) -> List[Dict]:
        """
        Generates a list of recommendations by applying a mixed strategy
        of preference-based and exploration-based cards.
        """
        recommendations = []
        
        # First, get a large pool of candidates based on the user's profile
        user_profile_text = self.profile_builder.build_user_profile_text(preferences['liked_destinations'])
        if user_profile_text:
            print("  → Searching based on user profile")
            candidate_pool = self.destination_searcher.search_based_on_profile(user_profile_text, preferences['seen_destinations'])
        else:
            print("  → No user profile available, using random candidates for preference-based cards")
            candidate_pool = self.destination_searcher.get_random_candidates(preferences['seen_destinations'], count * 2)

        for i in range(count):
            card_position = current_card_position + i + 1
            rec = None
            rec_type = "UNKNOWN"

            if card_position % 3 == 0:
                # Every 3rd card: exploration (currently random)
                print(f"Card {card_position}: EXPLORATION CARD")
                # To avoid showing the same random cards, add already selected cards to the seen set
                current_seen_set = preferences['seen_destinations'].union({r['id'] for r in recommendations})
                exploration_candidates = self.destination_searcher.get_random_candidates(current_seen_set, 1)
                if exploration_candidates:
                    rec = exploration_candidates[0]
                    rec_type = "EXPLORATION"
            else:
                # Regular cards: personalized based on user profile
                print(f"Card {card_position}: PREFERENCE-BASED CARD")
                if candidate_pool:
                    rec = candidate_pool.pop(0)  # Take the next best candidate from the pool
                    rec_type = "PREFERENCE_BASED"
                else:
                    # Fallback to exploration if the preference-based pool is empty
                    print(f"  → Candidate pool empty, falling back to exploration for position {card_position}")
                    current_seen_set = preferences['seen_destinations'].union({r['id'] for r in recommendations})
                    fallback_candidates = self.destination_searcher.get_random_candidates(current_seen_set, 1)
                    if fallback_candidates:
                        rec = fallback_candidates[0]
                        rec_type = "FALLBACK_EXPLORATION"
            
            if rec:
                rec['recommendation_type'] = rec_type
                rec['card_position'] = card_position
                recommendations.append(rec)
                print(f"  ✅ Added destination: {rec.get('city', 'Unknown')}, {rec.get('country', 'Unknown')}")
            else:
                print(f"  ❌ No recommendation found for position {card_position}")
        
        return recommendations

    def get_random_cards_for_new_user(self, count: int = 5) -> List[Dict]:
        """Get random cards for new users with no preferences yet."""
        print(f"\n=== GETTING {count} RANDOM CARDS FOR NEW USER ===")
        candidates = self.destination_searcher.get_random_candidates(set(), count)
        
        for i, candidate in enumerate(candidates):
            candidate['recommendation_type'] = "NEW_USER_RANDOM"
            candidate['card_position'] = i + 1
        
        print(f"=== RETURNING {len(candidates)} RANDOM CARDS ===\n")
        return candidates

import pandas as pd
import os
from typing import Dict, Set

class UserPreferencesManager:
    def __init__(self):
        self.user_preferences: Dict[str, Dict] = {}
        self._load_existing_preferences()

    def _load_existing_preferences(self):
        """Load existing user preferences from CSV file"""
        preferences_file_path = "Data/user_destination_preferences.csv"
        try:
            if not os.path.exists(preferences_file_path):
                print("No existing preferences file found, starting fresh.")
                return

            preferences_df = pd.read_csv(preferences_file_path)
            print(f"Loading existing preferences for {len(preferences_df)} records")

            for _, row in preferences_df.iterrows():
                user_id = str(row["userId"])
                destination_id = int(row["destinationId"])
                is_liked = bool(row["like"])

                if user_id not in self.user_preferences:
                    self.user_preferences[user_id] = {
                        "liked_destinations": [],
                        "disliked_destinations": [],
                        "seen_destinations": set()
                    }

                preferences = self.user_preferences[user_id]
                preferences["seen_destinations"].add(destination_id)

                if is_liked:
                    if destination_id not in preferences["liked_destinations"]:
                        preferences["liked_destinations"].append(destination_id)
                else:
                    if destination_id not in preferences["disliked_destinations"]:
                        preferences["disliked_destinations"].append(destination_id)

            print(f"Loaded preferences for {len(self.user_preferences)} users")

        except FileNotFoundError:
            print("No existing preferences file found, starting fresh")
        except Exception as e:
            print(f"Error loading existing preferences: {e}")

    def get_user_preferences(self, user_id: str) -> Dict:
        """Get user's liked, disliked, and seen destinations."""
        if user_id not in self.user_preferences:
            self.user_preferences[user_id] = {
                "liked_destinations": [],
                "disliked_destinations": [],
                "seen_destinations": set()
            }
        return self.user_preferences[user_id]

    def record_user_action(self, user_id: str, destination_id: int, action: str):
        """Record user like/dislike action and save to CSV."""
        preferences = self.get_user_preferences(user_id)
        preferences["seen_destinations"].add(destination_id)

        if action == "like":
            if destination_id not in preferences["liked_destinations"]:
                preferences["liked_destinations"].append(destination_id)
            if destination_id in preferences["disliked_destinations"]:
                preferences["disliked_destinations"].remove(destination_id)
        elif action == "skip":
            if destination_id not in preferences["disliked_destinations"]:
                preferences["disliked_destinations"].append(destination_id)
            if destination_id in preferences["liked_destinations"]:
                preferences["liked_destinations"].remove(destination_id)

        try:
            like_value = 1 if action == "like" else 0
            new_row = pd.DataFrame({
                "userId": [user_id],
                "destinationId": [destination_id],
                "like": [like_value]
            })
            # Ensure the Data directory exists
            os.makedirs("Data", exist_ok=True)
            new_row.to_csv("Data/user_destination_preferences.csv", mode="a", header=not os.path.exists("Data/user_destination_preferences.csv"), index=False)
        except Exception as e:
            print(f"Error saving user action: {e}")


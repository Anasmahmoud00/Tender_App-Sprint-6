# app/config/config.py
import os
from dataclasses import dataclass

@dataclass
class Config:
    QDRANT_URL = os.getenv('QDRANT_URL', 'your-default-url')
    QDRANT_API_KEY = os.getenv('QDRANT_API_KEY', 'your-default-key')
    COLLECTION_NAME = os.getenv('NEXT_CARD_COLLECTION_NAME', 'Experiences_v2')

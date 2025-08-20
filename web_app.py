"""
Flask web server for Tabaani frontend
Serves the swipe interface and provides API endpoints for activities
"""
from flask import Flask, render_template, jsonify, request, session
from flask_cors import CORS
import os
import sys
import uuid

# Add the app directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# --- IMPORTANT CHANGE HERE ---
# Import RecommendationService from its new, leaner file
from app.services.recommendation_service import RecommendationService
from config.config import Config

app = Flask(__name__,
           template_folder='ui/templates',
           static_folder='ui/static')
app.secret_key = os.getenv('SECRET_KEY', 'tabaani_dev_secret')  # Needed for sessions
CORS(app) # Enable CORS for frontend interaction

# Qdrant Configuration - Your actual credentials
QDRANT_URL = Config.QDRANT_URL
QDRANT_API_KEY = Config.QDRANT_API_KEY
COLLECTION_NAME = Config.COLLECTION_NAME

# Initialize services
print("Initializing recommendation service with Qdrant...")
recommendation_service = RecommendationService(
    qdrant_url=QDRANT_URL,
    qdrant_api_key=QDRANT_API_KEY,
    collection_name=COLLECTION_NAME
)

@app.route('/')
def index():
    """Serve the main swipe interface"""
    # Generate or get user session ID
    if 'user_id' not in session:
        session['user_id'] = str(uuid.uuid4())
    return render_template('index.html')

@app.route('/api/destinations')
def get_destinations():
    """Get personalized destination recommendations"""
    try:
        # For testing, use a fixed user_id. In production, use session['user_id']
        user_id = "user_1" # session.get('user_id')
        if not user_id:
            user_id = str(uuid.uuid4())
        session['user_id'] = user_id # Ensure session is set for consistency

        # Get personalized recommendations
        recommendations = recommendation_service.get_next_recommendations(user_id, count=5)

        if not recommendations:
            # Fallback to random cards for new users or if no recommendations found
            print(f"No recommendations for user {user_id}, getting random cards...")
            recommendations = recommendation_service.get_random_cards_for_new_user(count=5)

        return jsonify(recommendations)

    except Exception as e:
        print(f"Error getting personalized destinations: {e}")
        # Fallback to empty list or handle error gracefully
        return jsonify([])

@app.route('/api/user-actions', methods=['POST'])
def record_user_action():
    """Record user swipe actions (like/skip) and update recommendations"""
    try:
        data = request.json
        user_id = session.get('user_id')
        if not user_id:
            # If user_id is somehow missing from session, generate one
            user_id = str(uuid.uuid4())
            session['user_id'] = user_id

        destination_id = data.get('destinationId')
        city = data.get('city')
        country = data.get('country')
        action = data.get('action')  # 'like' or 'skip'
        timestamp = data.get('timestamp')

        # Record action in recommendation service
        recommendation_service.record_user_action(user_id, destination_id, action)

        print(f"User {user_id} action: {action} on {city}, {country} (ID: {destination_id}) at {timestamp}")

        return jsonify({'status': 'success', 'userId': user_id})
    except Exception as e:
        print(f"Error recording action: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/user-preferences/<user_id>')
def get_user_preferences(user_id):
    """Get user's current preferences"""
    try:
        preferences = recommendation_service.get_user_preferences(user_id)
        return jsonify({
            'userId': user_id,
            'likedCount': len(preferences['liked_destinations']),
            'dislikedCount': len(preferences['disliked_destinations']),
            'seenCount': len(preferences['seen_destinations'])
        })
    except Exception as e:
        print(f"Error getting user preferences: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/more-destinations')
def get_more_destinations():
    """Get more personalized destinations for continuous browsing"""
    try:
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'error': 'No user session found. Please refresh.'}), 400

        # Get the next batch of recommendations
        recommendations = recommendation_service.get_next_recommendations(user_id, count=5)
        return jsonify(recommendations)

    except Exception as e:
        print(f"Error getting more destinations: {e}")
        return jsonify([])

@app.route('/api/destination/<int:destination_id>')
def get_destination_details(destination_id):
    """Get detailed information about a specific destination from Qdrant"""
    try:
        card = recommendation_service.get_destination_details(destination_id)
        if card:
            # Ensure activities is a list and add a count
            activities = card.get('activities', [])
            if isinstance(activities, str):
                activities = [a.strip() for a in activities.split(',') if a.strip()]
            card['activities'] = activities
            card['totalActivities'] = len(activities)
            return jsonify(card)
        return jsonify({'error': 'Destination not found'}), 404
    except Exception as e:
        print(f"Error getting destination details: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Runs the Flask development server
    # For production, use a WSGI server like Gunicorn or Waitress
    app.run(debug=True, host='0.0.0.0', port=5000)

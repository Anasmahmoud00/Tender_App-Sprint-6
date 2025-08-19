# Tabaani - Experience Discovery App

A Tinder-like swipe interface for discovering travel experiences, powered by Qdrant vector search.

## Project Structure

```
Tender_v2/
├── app/                    # Backend logic
│   ├── main.py            # Entry point
│   ├── services/          # Business logic
│   ├── repositories/      # Data access
│   └── utils/            # Helper utilities
├── ui/                    # Frontend interface
│   ├── templates/         # HTML templates
│   └── static/           # CSS, JS, images
├── Data/                  # CSV data files
├── Notebooks/            # Jupyter notebooks
├── web_app.py            # Flask web server
├── requirements.txt      # Python dependencies
└── .env                  # Environment variables
```

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the web application:
```bash
python web_app.py
```

3. Open your browser to `http://localhost:5000`

## Features

- 📱 **Tinder-like Interface**: Swipe right to like, left to skip
- 🔍 **Vector Search**: Powered by Qdrant for intelligent experience matching
- 🎨 **Modern UI**: Responsive design with smooth animations
- 🚀 **Production Ready**: Modular architecture following best practices
- 🔌 **API Ready**: RESTful endpoints for frontend/backend communication

## Usage

- **Swipe Right**: Like an experience
- **Swipe Left**: Skip an experience
- **Buttons**: Use the heart/X buttons instead of swiping
- **Navigation**: Bottom nav for different views (Discover, Liked, Map)

## API Endpoints

- `GET /`: Main swipe interface
- `GET /api/experiences`: Get experiences
- `POST /api/user-actions`: Record user actions
- `GET /api/search?q=query`: Search experiences

## Development

The project follows the Tabaani code structure guidelines with:
- Separation of concerns (services, repositories, utils)
- Environment-based configuration
- Scalable architecture
- Modern frontend with vanilla JavaScript

## Next Steps

- Add user authentication
- Implement personalized recommendations
- Add map view for experiences
- Store user preferences and history

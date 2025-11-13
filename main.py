import os
import sys

from project.website import create_app, db
from project.website.merchandise_data import add_clothing_items
from flask import Flask, render_template, request, jsonify
import requests
from datetime import datetime, timedelta
import threading
from project.website.automated_messaging import start_scheduler

# Set email credentials for testing (remove in production)
os.environ['EMAIL_USER'] = 'itihaasdairy@gmail.com'
# IMPORTANT: Gmail App Password must be 16 chars with NO spaces.
# If you copied an app password that had spaces for readability, remove them here.
os.environ['EMAIL_PASSWORD'] = 'opuoywpjizjyqnxf'  # Replace with your real 16-character App Password (no spaces)

# Add Google Maps configuration (TODO: move to .env for security)
GOOGLE_MAPS_API_KEY = "AIzaSyCBFCQNAcC3nh20qA_eX-NYqwMVoKPTvm0"
os.environ['GOOGLE_MAPS_API_KEY'] = GOOGLE_MAPS_API_KEY

app = create_app()

# Gnews API configuration
GNEWS_API_KEY = "4036a646f52401f9c151f4850ad306aa"  # Get your free API key from https://gnews.io/
GNEWS_API_URL = "https://gnews.io/api/v4/search"

@app.route("/news")
def news():
    # Default search query for Sikkim monastery-related news
    query = "(Sikkim OR monasteries OR Rumtek OR Pemayangtse OR Buddhist OR Gangtok OR Himalayan) AND (tourism OR travel OR heritage OR spiritual)"
    news_data = fetch_news(query)
    return render_template("news.html", news=news_data)

@app.route("/api/news")
def api_news():
    query = request.args.get("q", "(Sikkim OR monasteries OR Rumtek OR Pemayangtse OR Buddhist OR Gangtok OR Himalayan) AND (tourism OR travel OR heritage OR spiritual)")
    news_data = fetch_news(query)
    return jsonify({"articles": news_data})

def fetch_news(query):
    try:
        params = {
            "q": query,
            "lang": "en",
            "country": "in",
            "max": 12,  # Number of articles to fetch
            "apikey": GNEWS_API_KEY,
            "sortby": "publishedAt",  # Get the most recent news first
            "in": "title,description"  # Search in title and description
        }
        
        response = requests.get(GNEWS_API_URL, params=params)
        response.raise_for_status()
        
        data = response.json()
        articles = data.get("articles", [])
        
        # Transform the articles to match our template format
        transformed_articles = []
        for article in articles:
            # Only include articles that are relevant to our topics
            if any(keyword in article.get("title", "").lower() or 
                  keyword in article.get("description", "").lower() 
                  for keyword in ["sikkim", "monastery", "monasteries", "rumtek", "pemayangtse", 
                                "buddhist", "gangtok", "himalayan", "tourism", "travel", 
                                "heritage", "spiritual", "temple", "gompa", "stupa"]):
                transformed_article = {
                    "title": article.get("title", ""),
                    "description": article.get("description", ""),
                    "url": article.get("url", ""),
                    "urlToImage": article.get("image", ""),
                    "source": {
                        "name": article.get("source", {}).get("name", "Unknown Source")
                    },
                    "publishedAt": article.get("publishedAt", "")
                }
                transformed_articles.append(transformed_article)
        
        # If no articles found, try a broader search
        if not transformed_articles:
            params["q"] = "Sikkim tourism OR Himalayan monasteries"
            response = requests.get(GNEWS_API_URL, params=params)
            response.raise_for_status()
            data = response.json()
            articles = data.get("articles", [])
            
            for article in articles:
                transformed_article = {
                    "title": article.get("title", ""),
                    "description": article.get("description", ""),
                    "url": article.get("url", ""),
                    "urlToImage": article.get("image", ""),
                    "source": {
                        "name": article.get("source", {}).get("name", "Unknown Source")
                    },
                    "publishedAt": article.get("publishedAt", "")
                }
                transformed_articles.append(transformed_article)
        
        return transformed_articles
    except Exception as e:
        print(f"Error fetching news: {str(e)}")
        return []

def start_background_tasks():
    """
    Start all background tasks
    """
    # Start the WhatsApp message scheduler
    scheduler_thread = threading.Thread(target=start_scheduler, daemon=True)
    scheduler_thread.start()
    print("Background tasks started successfully")

if __name__ == '__main__':
    print("\nStarting Monastery360 - Sikkim Monasteries Explorer...")
    print("=" * 60)
    print("Access the website at: http://127.0.0.1:5000")
    print("Explore Sikkim's beautiful monasteries and spiritual heritage")
    print("=" * 60)
    print("\n")
    
    try:
        with app.app_context():
            print("Creating database tables...")
            # Drop all tables and recreate them
            #db.drop_all()
            db.create_all()
            print("Database tables created successfully!")
            
            # Add initial data
            print("Adding initial data...")
            add_clothing_items()
            print("Initial data added successfully!")
        
        # Start background tasks
        print("Starting background tasks...")
        start_background_tasks()
        
        print("Starting Monastery360 - Sikkim Monasteries Explorer...")
        app.run(debug=True, host='127.0.0.1', port=5000)
    except Exception as e:
        print(f"Error starting application: {str(e)}")
        import traceback
        traceback.print_exc() 
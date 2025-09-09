# recommender.py
import os, time, requests
from dotenv import load_dotenv

# Load .env file
load_dotenv()
API_KEY = os.getenv("TMDB_API_KEY")
if not API_KEY:
    raise RuntimeError("TMDB_API_KEY not set in .env")

BASE = "https://api.themoviedb.org/3"
LANG_MAP = {"Telugu":"te","Hindi":"hi","Kannada":"kn","Malayalam":"ml","English":"en"}

def get_genre_map():
    resp = requests.get(f"{BASE}/genre/movie/list", params={"api_key":API_KEY})
    resp.raise_for_status()
    return {g["name"]: g["id"] for g in resp.json().get("genres", [])}

def discover_movies(language_code=None, genre_id=None, page=1):
    params = {"api_key":API_KEY, "page":page, "sort_by":"popularity.desc"}
    if language_code: params["with_original_language"] = language_code
    if genre_id: params["with_genres"] = genre_id
    r = requests.get(f"{BASE}/discover/movie", params=params)
    r.raise_for_status()
    return r.json()

def fetch_movies(language=None, genre=None, top_n=10, sleep_between=0.25):
    genre_map = get_genre_map()
    lang_code = LANG_MAP.get(language)
    genre_id = genre_map.get(genre) if genre else None
    results = []
    page = 1
    while len(results) < top_n:
        data = discover_movies(language_code=lang_code, genre_id=genre_id, page=page)
        for m in data.get("results", []):
            results.append({
                "title": m.get("title"),
                "overview": m.get("overview"),
                "rating": m.get("vote_average"),
                "poster_path": m.get("poster_path"),
                "release_date": m.get("release_date")
            })
            if len(results) >= top_n: break
        page += 1
        if page > data.get("total_pages", 1): break
        time.sleep(sleep_between)
    return results

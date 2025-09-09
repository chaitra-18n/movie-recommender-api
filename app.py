# app.py
import os
import streamlit as st
from recommender import fetch_movies, get_genre_map, LANG_MAP

st.set_page_config(page_title="TMDb Movie Recommender", layout="wide")
st.title("🎬 TMDb Movie Recommender ")

if not os.environ.get("TMDB_API_KEY"):
    st.error("TMDB_API_KEY not set. Please check your .env file.")
    st.stop()

# Load genres
try:
    genre_map = get_genre_map()
    genre_names = ["Any"] + sorted(list(genre_map.keys()))
except Exception as e:
    st.error(f"Could not load genres: {e}")
    st.stop()

# UI controls
language = st.selectbox("Choose Language", ["Any"] + list(LANG_MAP.keys()))
genre = st.selectbox("Choose Genre", genre_names)
top_n = st.slider("Number of Recommendations", 1, 20, 5)

# Button
if st.button("Get Recommendations"):
    with st.spinner("Fetching movies..."):
        recs = fetch_movies(
            language if language != "Any" else None,
            genre if genre != "Any" else None,
            top_n=top_n
        )

    if not recs:
        st.warning("No results found.")
    else:
        for m in recs:
            cols = st.columns([1, 4])
            with cols[0]:
                if m["poster_path"]:
                    st.image(f"https://image.tmdb.org/t/p/w300{m['poster_path']}", width=150)
            with cols[1]:
                st.subheader(m["title"])
                st.write(f"⭐ Rating: {m['rating']}")
                st.write(f"📅 Release Date: {m['release_date']}")
                st.write(m["overview"])
            st.write("---")

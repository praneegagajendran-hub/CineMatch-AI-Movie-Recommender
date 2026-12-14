
import requests
import streamlit as st


@st.cache_data(ttl=86400, show_spinner=False)
def get_movie_poster(movie_title, api_key):

    if not api_key:
        return None

    url = "https://api.themoviedb.org/3/search/movie"

    params = {
        "api_key": api_key,
        "query": movie_title
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        results = data.get("results", [])

        if not results:
            return None

        poster_path = results[0].get("poster_path")

        if not poster_path:
            return None

        return (
            "https://image.tmdb.org/t/p/w500"
            + poster_path
        )

    except requests.RequestException as error:
        print("TMDB poster error:", error)
        return None

import html
import tomllib
from pathlib import Path

import streamlit as st

import recommendation as recommender

from ai_explanation import generate_explanations
from poster_service import get_movie_poster


# ----------------------------------
# 1. Page configuration
# ----------------------------------

st.set_page_config(
    page_title="CineMatch | AI Movie Discovery",
    page_icon="🎬",
    layout="wide"
)


# ----------------------------------
# 2. Custom CSS
# ----------------------------------

CINEMATCH_CSS = """
<style>

:root {
    --bg: #0b0b0d;
    --charcoal: #141418;
    --card: #18181d;
    --gold: #d4af37;
    --gold-soft: #f0d78c;
    --ivory: #f3eee4;
    --muted: #a39b90;
    --line: rgba(212, 175, 55, 0.28);
}

html, body, [class*="css"] {
    font-family: "Outfit", "Segoe UI", sans-serif;
}

.stApp {
    background:
        radial-gradient(900px 420px at 50% -10%, rgba(212, 175, 55, 0.16), transparent 60%),
        radial-gradient(700px 380px at 100% 20%, rgba(90, 62, 20, 0.18), transparent 55%),
        linear-gradient(180deg, #0b0b0d 0%, #101014 45%, #0b0b0d 100%);
    color: var(--ivory);
}

.block-container {
    max-width: 1180px;
    padding-top: 1.4rem;
    padding-bottom: 3.5rem;
}

h1, h2, h3, h4 {
    font-family: "Cormorant Garamond", Georgia, serif;
    color: var(--ivory);
    letter-spacing: 0.01em;
}

header[data-testid="stHeader"] {
    background: rgba(11, 11, 13, 0.55);
    backdrop-filter: blur(12px);
}

[data-testid="stDecoration"] {
    display: none;
}

footer {
    visibility: hidden;
}

hr {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(212, 175, 55, 0.55), transparent);
    margin: 1.6rem 0 1.2rem;
}

/* Hero */
.brand-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    margin-bottom: 18px;
}

.brand {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 13px;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: var(--gold-soft);
    font-weight: 600;
}

.brand-mark {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: var(--gold);
    box-shadow: 0 0 12px rgba(212, 175, 55, 0.8);
}

.brand-meta {
    color: var(--muted);
    font-size: 12px;
    letter-spacing: 0.16em;
    text-transform: uppercase;
}

.hero {
    position: relative;
    overflow: hidden;
    text-align: left;
    padding: 54px 56px 48px;
    border-radius: 28px;
    border: 1px solid var(--line);
    background:
        linear-gradient(115deg, rgba(20, 16, 10, 0.2), rgba(11, 11, 13, 0.15)),
        radial-gradient(600px 240px at 85% 20%, rgba(212, 175, 55, 0.2), transparent 70%),
        linear-gradient(160deg, #1a1712 0%, #101013 55%, #0c0c0f 100%);
    box-shadow: 0 30px 80px rgba(0, 0, 0, 0.45);
}

.hero::after {
    content: "";
    position: absolute;
    inset: 18px;
    border-radius: 18px;
    border: 1px solid rgba(243, 238, 228, 0.05);
    pointer-events: none;
}

.kicker {
    color: var(--gold);
    letter-spacing: 0.28em;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    margin-bottom: 14px;
}

.hero h1 {
    font-size: 92px;
    line-height: 0.88;
    margin: 0 0 16px;
    background: linear-gradient(180deg, #fff8e6 10%, #e7c766 55%, #a8842a 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}

.hero p {
    max-width: 560px;
    color: #d9d0c3;
    font-size: 18px;
    font-weight: 300;
    line-height: 1.6;
    margin: 0 0 26px;
}

.pill-row {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}

.pill {
    border: 1px solid var(--line);
    background: rgba(11, 11, 13, 0.45);
    color: var(--ivory);
    border-radius: 999px;
    padding: 8px 14px;
    font-size: 13px;
    letter-spacing: 0.02em;
}

/* Search + panels */
.section-kicker {
    color: var(--gold);
    letter-spacing: 0.22em;
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    margin-bottom: 6px;
}

.section-title {
    font-family: "Cormorant Garamond", Georgia, serif;
    font-size: 40px;
    line-height: 1;
    margin: 0 0 8px;
    color: var(--ivory);
}

.section-copy {
    color: var(--muted);
    font-size: 15px;
    margin: 0 0 8px;
}

div[data-testid="stVerticalBlock"]:has(> div .search-anchor),
div[data-testid="stVerticalBlock"]:has(> div .detail-anchor),
div[data-testid="stVerticalBlock"]:has(> div .ai-anchor) {
    background: linear-gradient(180deg, rgba(24, 24, 29, 0.96), rgba(14, 14, 17, 0.96));
    border: 1px solid var(--line);
    border-radius: 22px;
    padding: 22px 22px 18px;
    box-shadow: 0 18px 50px rgba(0, 0, 0, 0.28);
}

div[data-testid="stVerticalBlock"]:has(> div .detail-anchor) {
    background:
        radial-gradient(420px 180px at 0% 0%, rgba(212, 175, 55, 0.1), transparent 70%),
        linear-gradient(180deg, #17171c, #101014);
}

div[data-baseweb="select"] > div {
    background: #101014 !important;
    border: 1px solid rgba(212, 175, 55, 0.38) !important;
    border-radius: 14px !important;
    min-height: 54px;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

div[data-baseweb="select"] > div:hover,
div[data-baseweb="select"] > div:focus-within {
    border-color: var(--gold) !important;
    box-shadow: 0 0 0 3px rgba(212, 175, 55, 0.15);
}

div[data-baseweb="select"] span,
div[data-baseweb="select"] input {
    color: var(--ivory) !important;
    font-size: 16px !important;
}

[data-testid="stWidgetLabel"] p {
    color: #cfc6b8 !important;
    font-size: 13px !important;
    letter-spacing: 0.04em;
}

div[data-testid="stVerticalBlock"]:has(> div .primary-cta) .stButton > button,
div.stButton > button[kind="primary"],
div.stButton > button {
    background: linear-gradient(180deg, #f0d78c 0%, #d4af37 48%, #b8922a 100%);
    color: #1a1408;
    border-radius: 14px;
    border: none;
    font-weight: 700;
    letter-spacing: 0.04em;
    min-height: 52px;
    box-shadow: 0 10px 24px rgba(212, 175, 55, 0.18);
    transition: transform 0.18s ease, filter 0.18s ease, box-shadow 0.18s ease;
}

div.stButton > button:hover {
    color: #1a1408;
    filter: brightness(1.06);
    transform: translateY(-1px);
    box-shadow: 0 14px 28px rgba(212, 175, 55, 0.28);
    border: none;
}

div.stButton > button:focus {
    box-shadow: 0 0 0 3px rgba(212, 175, 55, 0.28);
    color: #1a1408;
}

div[data-testid="stVerticalBlock"]:has(> div .secondary-cta) .stButton > button {
    background: transparent;
    color: var(--gold-soft);
    border: 1px solid rgba(212, 175, 55, 0.55);
    box-shadow: none;
}

div[data-testid="stVerticalBlock"]:has(> div .secondary-cta) .stButton > button:hover {
    background: rgba(212, 175, 55, 0.1);
    color: #fff6dd;
    filter: none;
}

/* Selected film */
.film-title {
    font-family: "Cormorant Garamond", Georgia, serif;
    font-size: 46px;
    line-height: 0.95;
    margin: 4px 0 14px;
    color: var(--ivory);
}

.stat-row, .chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 14px;
}

.stat, .chip {
    border-radius: 999px;
    padding: 6px 12px;
    font-size: 13px;
    border: 1px solid rgba(243, 238, 228, 0.1);
    background: rgba(255, 255, 255, 0.03);
    color: #e7dfd2;
}

.stat strong {
    color: var(--gold-soft);
    font-weight: 600;
}

.overview {
    color: #d8d0c4;
    font-size: 16px;
    line-height: 1.7;
    font-weight: 300;
    margin-top: 4px;
}

div[data-testid="stVerticalBlock"]:has(> div .detail-anchor) [data-testid="stImage"] img {
    border-radius: 16px;
    box-shadow: 0 18px 40px rgba(0, 0, 0, 0.45);
    border: 1px solid rgba(212, 175, 55, 0.28);
}

/* Recommendation cards */
.rec-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 16px;
    margin-bottom: 6px;
}

div[data-testid="stVerticalBlock"]:has(> div .rec-anchor) [data-testid="column"] {
    background: linear-gradient(180deg, #1b1b21, #121216);
    border: 1px solid rgba(212, 175, 55, 0.16);
    border-radius: 18px;
    padding: 12px 12px 16px;
    transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
}

div[data-testid="stVerticalBlock"]:has(> div .rec-anchor) [data-testid="column"]:hover {
    transform: translateY(-8px);
    border-color: rgba(212, 175, 55, 0.55);
    box-shadow: 0 22px 40px rgba(0, 0, 0, 0.42);
}

div[data-testid="stVerticalBlock"]:has(> div .rec-anchor) [data-testid="stImage"] img {
    border-radius: 12px;
    aspect-ratio: 2 / 3;
    object-fit: cover;
    transition: transform 0.35s ease;
}

div[data-testid="stVerticalBlock"]:has(> div .rec-anchor) [data-testid="column"]:hover [data-testid="stImage"] img {
    transform: scale(1.025);
}

.movie-title {
    font-family: "Cormorant Garamond", Georgia, serif;
    font-weight: 600;
    font-size: 22px;
    line-height: 1.15;
    margin: 12px 0 4px;
    color: var(--ivory);
    min-height: 52px;
}

.movie-info {
    color: var(--gold-soft);
    font-size: 13px;
    letter-spacing: 0.04em;
    margin-bottom: 8px;
}

div[data-testid="stProgress"] > div {
    background: rgba(255, 255, 255, 0.06);
    border-radius: 999px;
    height: 6px;
}

div[data-testid="stProgress"] > div > div > div {
    background: linear-gradient(90deg, #8d6b22, #f0d78c);
    border-radius: 999px;
}

.poster-fallback {
    aspect-ratio: 2 / 3;
    border-radius: 12px;
    border: 1px dashed rgba(212, 175, 55, 0.35);
    background:
        linear-gradient(180deg, rgba(212, 175, 55, 0.08), transparent 40%),
        #121216;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    gap: 8px;
    padding: 16px;
    color: var(--muted);
    font-size: 13px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.poster-fallback strong {
    font-family: "Cormorant Garamond", Georgia, serif;
    font-size: 22px;
    letter-spacing: 0;
    text-transform: none;
    color: var(--ivory);
    font-weight: 600;
}

.ai-copy {
    color: #e6ded2;
    font-size: 16px;
    line-height: 1.75;
    font-weight: 300;
}

div[data-testid="stAlert"] {
    border-radius: 14px;
    border: 1px solid rgba(212, 175, 55, 0.2);
}

.site-footer {
    text-align: center;
    color: #8d867c;
    padding: 12px 12px 4px;
    letter-spacing: 0.04em;
}

.site-footer strong {
    display: block;
    color: var(--gold-soft);
    font-family: "Cormorant Garamond", Georgia, serif;
    font-size: 22px;
    font-weight: 600;
    letter-spacing: 0.08em;
    margin-bottom: 6px;
}

@media (max-width: 800px) {
    .hero {
        padding: 32px 22px 28px;
    }

    .hero h1 {
        font-size: 58px;
    }

    .film-title, .section-title {
        font-size: 34px;
    }

    .brand-row {
        flex-direction: column;
        align-items: flex-start;
    }

    .movie-title {
        min-height: 0;
    }
}

</style>
"""

st.markdown(
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Outfit:wght@300;400;500;600;700&display=swap">',
    unsafe_allow_html=True,
)
st.markdown(
    "\n".join(line for line in CINEMATCH_CSS.splitlines() if line.strip()),
    unsafe_allow_html=True,
)


def show_poster(title, api_key):
    poster = get_movie_poster(title, api_key)

    if poster:
        st.image(poster, use_container_width=True)
    else:
        st.markdown(
            f"""
            <div class="poster-fallback">
                <span>Poster unavailable</span>
                <strong>{html.escape(str(title))}</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )


def as_text(value, fallback):
    if not isinstance(value, str) or not value.strip():
        return fallback
    return value.strip()


def genre_chips(genres):
    text = as_text(genres, "")
    if not text:
        return '<span class="chip">Not available</span>'

    chips = []
    for genre in text.split(","):
        name = genre.strip()
        if name:
            chips.append(f'<span class="chip">{html.escape(name)}</span>')

    return "".join(chips) or '<span class="chip">Not available</span>'


def format_stat(value, digits=1):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None

    if number != number:
        return None

    return f"{number:.{digits}f}"


# ----------------------------------
# 3. Hero section
# ----------------------------------

st.markdown("""
<div class="brand-row">
    <div class="brand"><span class="brand-mark"></span> CineMatch</div>
    <div class="brand-meta">Machine Learning · Gemini AI · TMDB</div>
</div>
<div class="hero">
    <div class="kicker">A cinematic discovery room</div>
    <h1>CineMatch</h1>
    <p>
        Discover your next favourite movie.
        Powered by Machine Learning and Gemini AI.
    </p>
    <div class="pill-row">
        <span class="pill">Content similarity</span>
        <span class="pill">TMDB posters</span>
        <span class="pill">Gemini explanations</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ----------------------------------
# 4. Load dataset
# ----------------------------------

movies = recommender.movies

movie_titles = sorted(
    movies["title"].dropna().unique().tolist()
)

catalog_size = len(movie_titles)


# ----------------------------------
# 5. API keys
# ----------------------------------


import tomllib
from pathlib import Path

secrets_path = Path(__file__).parent / ".streamlit" / "secrets.toml"

if secrets_path.exists():
    with open(secrets_path, "rb") as file:
        secrets_data = tomllib.load(file)
else:
    secrets_data = dict(st.secrets)

gemini_api_key = secrets_data.get("GEMINI_API_KEY")
tmdb_api_key = secrets_data.get("TMDB_API_KEY")



# ----------------------------------
# 6. Movie selection
# ----------------------------------

st.write("")

search_panel = st.container()

with search_panel:
    st.markdown(
        f"""
        <div class="search-anchor"></div>
        <div class="section-kicker">Now showing</div>
        <div class="section-title">Choose a movie you love</div>
        <p class="section-copy">Search {catalog_size:,} titles and start from a film you already know.</p>
        """,
        unsafe_allow_html=True,
    )

    selected_movie = st.selectbox(
        "Search and select a movie",
        movie_titles,
        index=None,
        placeholder="Type a movie title..."
    )


# ----------------------------------
# 7. Selected movie preview
# ----------------------------------

if selected_movie:

    selected_details = movies[
        movies["title"] == selected_movie
    ].iloc[0]

    st.write("")

    detail_panel = st.container()

    with detail_panel:
        st.markdown(
            """
            <div class="detail-anchor"></div>
            <div class="section-kicker">Featured selection</div>
            <div class="section-title">Your selected movie</div>
            """,
            unsafe_allow_html=True,
        )

        col1, col2 = st.columns([1, 3], gap="large")

        with col1:
            show_poster(selected_movie, tmdb_api_key)

        with col2:
            overview = as_text(
                selected_details.get("overview", ""),
                "No description available."
            )

            rating = format_stat(selected_details.get("vote_average"))
            votes = format_stat(selected_details.get("vote_count"), digits=0)
            popularity = format_stat(selected_details.get("popularity"))

            stats = []
            if rating is not None:
                stats.append(f'<span class="stat"><strong>{rating}</strong> rating</span>')
            if votes is not None:
                stats.append(f'<span class="stat"><strong>{int(float(votes)):,}</strong> votes</span>')
            if popularity is not None:
                stats.append(f'<span class="stat"><strong>{popularity}</strong> popularity</span>')

            st.markdown(
                f"""
                <div class="film-title">{html.escape(selected_movie)}</div>
                <div class="chip-row">{genre_chips(selected_details.get("genres", ""))}</div>
                <div class="stat-row">{"".join(stats)}</div>
                <div class="overview">{html.escape(overview)}</div>
                """,
                unsafe_allow_html=True,
            )


# ----------------------------------
# 8. Recommendation button
# ----------------------------------

st.write("")

cta_row = st.container()

with cta_row:
    st.markdown('<div class="primary-cta"></div>', unsafe_allow_html=True)

    if st.button(
        "✨ Discover Similar Movies",
        use_container_width=True
    ):

        if not selected_movie:

            st.warning("Please select a movie first.")

        else:

            with st.spinner("Finding movies that match..."):

                recommendations = recommender.recommend(
                    selected_movie
                )

            if not recommendations:

                st.error("No recommendations found.")

            else:

                st.session_state["selected_movie"] = selected_movie
                st.session_state["recommendations"] = recommendations
                st.session_state.pop("explanations", None)

                st.success("Your movie recommendations are ready!")


# ----------------------------------
# 9. Display recommendations
# ----------------------------------

if "recommendations" in st.session_state:

    selected_movie = st.session_state["selected_movie"]

    recommendations = st.session_state["recommendations"]

    st.divider()

    st.markdown(
        f"""
        <div class="rec-head">
            <div>
                <div class="section-kicker">Because you chose</div>
                <div class="section-title">Movies similar to {html.escape(selected_movie)}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    rec_grid = st.container()

    with rec_grid:
        st.markdown('<div class="rec-anchor"></div>', unsafe_allow_html=True)

        columns = st.columns(5, gap="medium")

        for index, movie in enumerate(recommendations):

            with columns[index]:

                show_poster(movie["title"], tmdb_api_key)

                score = movie["similarity"]

                st.markdown(
                    f"""
                    <div class="movie-title">{html.escape(str(movie["title"]))}</div>
                    <div class="movie-info">Similarity {score:.2%}</div>
                    """,
                    unsafe_allow_html=True,
                )

                st.progress(
                    min(max(score, 0.0), 1.0)
                )


    # ----------------------------------
    # 10. Gemini explanations
    # ----------------------------------

    st.write("")

    ai_panel = st.container()

    with ai_panel:
        st.markdown(
            """
            <div class="ai-anchor"></div>
            <div class="section-kicker">Gemini</div>
            <div class="section-title">AI-powered movie insights</div>
            <p class="section-copy">A short note on why each recommendation belongs beside the film you picked.</p>
            """,
            unsafe_allow_html=True,
        )

        if not gemini_api_key:

            st.warning(
                "Gemini API key is missing. "
                "Add it to .streamlit/secrets.toml."
            )

        else:

            explain_cta = st.container()

            with explain_cta:
                st.markdown('<div class="secondary-cta"></div>', unsafe_allow_html=True)

                if st.button(
                    "✨ Explain These Recommendations",
                    use_container_width=True
                ):

                    try:

                        with st.spinner(
                            "Gemini AI is preparing your explanations..."
                        ):

                            explanations = generate_explanations(
                                selected_movie,
                                recommendations,
                                movies,
                                gemini_api_key
                            )

                        if explanations:

                            st.session_state["explanations"] = explanations

                        else:

                            st.session_state.pop("explanations", None)

                            st.warning(
                                "Gemini did not generate an explanation."
                            )

                    except Exception as error:

                        st.error(
                            f"Gemini error: {error}"
                        )

            if st.session_state.get("explanations"):

                st.markdown(
                    st.session_state["explanations"]
                )


# ----------------------------------
# 11. Footer
# ----------------------------------

st.divider()

st.markdown("""
<div class="site-footer">
    <strong>CINEMATCH</strong>
    CineMatch | Hybrid AI Movie Recommendation System<br>
    Machine Learning + Gemini AI + TMDB
</div>
""", unsafe_allow_html=True)

import streamlit as st
import pickle
import requests
import os


def get_secret_with_env_fallback(secret_name, default_value=""):
    """Read from st.secrets when available, else fall back to environment variable."""
    env_value = os.getenv(secret_name, default_value)
    try:
        return str(st.secrets.get(secret_name, env_value))
    except Exception:
        return env_value

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title=" Movie Recommender",
    page_icon="🎬",
    layout="wide",
)

# ─────────────────────────────────────────────
# OMDB API
# ─────────────────────────────────────────────
OMDB_API_KEY = get_secret_with_env_fallback("OMDB_API_KEY", "")

def fetch_poster(movie_id, title):
    """Fetch poster via OMDb using the movie title (TMDB id not usable in OMDb)."""
    if not OMDB_API_KEY:
        return "https://via.placeholder.com/300x450?text=No+API+Key"
    try:
        url = f"http://www.omdbapi.com/?t={requests.utils.quote(title)}&apikey={OMDB_API_KEY}"
        response = requests.get(url, timeout=5)
        data = response.json()
        poster = data.get("Poster", "")
        if poster and poster != "N/A":
            return poster
    except Exception:
        pass
    return "https://via.placeholder.com/300x450?text=No+Poster"

def fetch_movie_details(title):
    """Fetch additional movie details from OMDb."""
    if not OMDB_API_KEY:
        return {}
    try:
        url = f"http://www.omdbapi.com/?t={requests.utils.quote(title)}&apikey={OMDB_API_KEY}&plot=short"
        response = requests.get(url, timeout=5)
        data = response.json()
        if data.get("Response") == "True":
            return {
                "year": data.get("Year", "N/A"),
                "rating": data.get("imdbRating", "N/A"),
                "genre": data.get("Genre", "N/A"),
                "runtime": data.get("Runtime", "N/A"),
            }
    except Exception:
        pass
    return {}

def recommend(movie, movies_df, similarity):
    """Return top-5 similar movies."""
    index = movies_df[movies_df['title'] == movie].index[0]
    distances = sorted(
        list(enumerate(similarity[index])),
        reverse=True, key=lambda x: x[1]
    )
    results = []
    for i in distances[1:6]:
        row = movies_df.iloc[i[0]]
        results.append({"id": row['id'], "title": row['title']})
    return results

# ─────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_prebuilt():
    movies     = pickle.load(open('movie_list.pkl', 'rb'))
    similarity = pickle.load(open('similarity.pkl', 'rb'))
    return movies, similarity

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
/* General */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0d0d0d 0%, #1a1a2e 50%, #16213e 100%);
    min-height: 100vh;
}
[data-testid="stHeader"] { background: transparent; }

/* Title */
.hero-title {
    text-align: center;
    font-size: clamp(3.2rem, 8vw, 5rem);
    font-weight: 900;
    background: linear-gradient(90deg, #e50914, #ff6b6b, #ffd700);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: 2px;
    margin-bottom: 0.2rem;
}
.hero-sub {
    text-align: center;
    color: #aaa;
    font-size: 1rem;
    margin-bottom: 2rem;
}

/* Movie card */
.movie-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 14px;
    padding: 12px;
    text-align: center;
    transition: transform 0.2s, box-shadow 0.2s;
    backdrop-filter: blur(6px);
    height: 100%;
}
.movie-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 32px rgba(229,9,20,0.35);
    border-color: #e50914;
}
.movie-card img {
    width: 100%;
    border-radius: 10px;
    object-fit: cover;
    height: 280px;
}
.movie-title {
    color: #fff;
    font-weight: 700;
    font-size: 0.88rem;
    margin-top: 8px;
    min-height: 36px;
    display: flex; align-items: center; justify-content: center;
}
.movie-meta {
    color: #ffd700;
    font-size: 0.75rem;
    margin-top: 4px;
}

/* Pipeline badge */
.badge {
    display: inline-block;
    background: linear-gradient(90deg,#e50914,#c0392b);
    color: #fff;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-bottom: 8px;
}

/* Selectbox label */
label { color: #ddd !important; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: rgba(13,13,13,0.9) !important;
    border-right: 1px solid rgba(255,255,255,0.08);
}
[data-testid="stSidebar"] * { color: #ddd !important; }

/* Divider */
.divider { border-top: 1px solid rgba(255,255,255,0.1); margin: 24px 0; }

/* Button */
div[data-testid="stButton"] > button {
    background: linear-gradient(90deg, #e50914, #c0392b) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    padding: 0.5rem 2rem !important;
    letter-spacing: 1px;
}
div[data-testid="stButton"] > button:hover {
    background: linear-gradient(90deg, #ff2020, #e50914) !important;
    box-shadow: 0 4px 16px rgba(229,9,20,0.5) !important;
}

/* Spinner */
.stSpinner > div { border-color: #e50914 transparent transparent transparent !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("##  Data Source")
    st.caption("Using pre-built model files from this project.")

    if not OMDB_API_KEY:
        st.markdown("---")
        st.markdown("###  OMDb API Key")
        user_key = st.text_input("Enter your OMDb API key", type="password",
                                  placeholder="e.g. abc12345")
        if user_key:
            OMDB_API_KEY = user_key

    st.markdown("---")
    st.markdown("### >> About")
    st.markdown("""
    This app uses **Content-Based Filtering** to recommend movies similar to your selection.

    **Tags used:**
    - Overview / Plot
    - Genres
    - Keywords
    - Top 3 Cast
    - Director

    **Similarity:** Cosine similarity on a 5000-feature bag-of-words vector.
    """)

# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
st.markdown('<p class="hero-title"> 🎬 CINE MATCH </p>', unsafe_allow_html=True)
st.markdown('<p class="hero-sub"> · Powered by content-based filtering</p>', unsafe_allow_html=True)

# ── Load pre-built model data ──
movies_df   = None
similarity  = None
pipeline_label = ""

try:
    with st.spinner("Loading pre-built model…"):
        movies_df, similarity = load_prebuilt()
    pipeline_label = "Pre-built model loaded"
except FileNotFoundError:
    st.error("`movie_list.pkl` or `similarity.pkl` not found in the project folder.")
    st.stop()

# ── Pipeline status badge ──
if pipeline_label:
    st.markdown(f'<span class="badge"> {pipeline_label}</span>', unsafe_allow_html=True)

st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

# ── Movie selector ──
st.markdown("### || Select a Movie ||")
movie_list = sorted(movies_df['title'].values)
selected_movie = st.selectbox("", movie_list, label_visibility="collapsed")

if st.button(" >> Get Recommendations"):
    with st.spinner(">> Finding similar movies…"):
        recs = recommend(selected_movie, movies_df, similarity)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown("### >> Recommended For You")

    cols = st.columns(5)
    for col, rec in zip(cols, recs):
        poster = fetch_poster(rec["id"], rec["title"])
        details = fetch_movie_details(rec["title"])
        year    = details.get("year", "")
        rating  = details.get("rating", "")
        genre   = details.get("genre", "")

        with col:
            meta_html = ""
            if rating and rating != "N/A":
                meta_html += f"⭐ {rating}"
            if year and year != "N/A":
                meta_html += f" &nbsp;·&nbsp; {year}"

            st.markdown(f"""
            <div class="movie-card">
                <img src="{poster}" alt="{rec['title']}" onerror="this.src='https://via.placeholder.com/300x450?text=No+Poster'"/>
                <div class="movie-title">{rec['title']}</div>
                <div class="movie-meta">{meta_html}</div>
                <div class="movie-meta" style="color:#aaa;font-size:0.7rem;margin-top:2px;">{genre}</div>
            </div>
            """, unsafe_allow_html=True)

# ── Selected movie hero card ──
st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
st.markdown("### 🎥 Currently Viewing")

sel_row = movies_df[movies_df['title'] == selected_movie].iloc[0]
sel_poster  = fetch_poster(sel_row['id'], selected_movie)
sel_details = fetch_movie_details(selected_movie)

c1, c2 = st.columns([1, 3])
with c1:
    st.image(sel_poster, width=200)
with c2:
    st.markdown(f"## {selected_movie}")
    if sel_details:
        st.markdown(f"**Year:** {sel_details.get('year','N/A')}  &nbsp;|&nbsp;  **Rating:** ⭐ {sel_details.get('rating','N/A')}  &nbsp;|&nbsp;  **Runtime:** {sel_details.get('runtime','N/A')}")
        st.markdown(f"**Genre:** {sel_details.get('genre','N/A')}")
    tags_preview = ' '.join(sel_row['tags'].split()[:40]) + "…"
    st.markdown(f"<small style='color:#aaa'>{tags_preview}</small>", unsafe_allow_html=True)

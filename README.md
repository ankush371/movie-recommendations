# CineMatch - Movie Recommendation System

CineMatch is a Streamlit app that recommends similar movies using content-based filtering with a precomputed cosine-similarity matrix.

## Highlights

- Fast recommendations from prebuilt artifacts (`movie_list.pkl` and `similarity.pkl`)
- Clean, visual Streamlit UI with movie cards
- OMDb integration for posters and metadata (rating, year, runtime, genre)
- Graceful fallback when API key is missing

## Tech Stack

- Python
- Streamlit
- scikit-learn (offline model artifacts)
- requests

## Project Structure

```text
.
|- app.py
|- requirements.txt
|- movie_list.pkl
|- similarity.pkl
|- tmdb_5000_movies.csv
|- tmdb_5000_credits.csv
|- movie_recommendation_system.ipynb
`- .streamlit/
    `- secrets.toml
```

## Quick Start

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Add OMDb API key in `.streamlit/secrets.toml`:

```toml
OMDB_API_KEY = "your_key_here"
```

3. Run app:

```bash
streamlit run app.py
```

## How Recommendations Work

1. Load precomputed movie metadata and similarity matrix.
2. Find selected movie index in the dataframe.
3. Rank cosine similarity scores in descending order.
4. Return top 5 nearest neighbors (excluding the selected movie).
5. Enrich output with OMDb poster and details.

## Deployment (Streamlit Community Cloud)

1. Push this folder to GitHub.
2. Create a new app at https://share.streamlit.io.
3. Select `app.py` as entry file.
4. Add secret:

```toml
OMDB_API_KEY = "your_key_here"
```

5. Ensure `movie_list.pkl` and `similarity.pkl` are present in the repository.

## Notes

- CSV files and notebook are kept for training/experimentation.
- Runtime app currently uses prebuilt pickle artifacts only.

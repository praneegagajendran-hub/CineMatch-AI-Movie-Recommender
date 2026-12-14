
import pandas as pd
import ast
import os

# ----------------------------------
# 1. Load the datasets
# ----------------------------------

movies = pd.read_csv("dataset/tmdb_5000_movies.csv")
credits = pd.read_csv("dataset/tmdb_5000_credits.csv")

print("Datasets loaded successfully!")

# ----------------------------------
# 2. Merge movies and credits
# ----------------------------------

movies = movies.merge(
    credits,
    left_on="id",
    right_on="movie_id",
    suffixes=("_movie", "_credits")
)

print("Datasets merged successfully!")

# ----------------------------------
# 3. Select required columns
# ----------------------------------

required_columns = [
    "id",
    "title_movie",
    "overview",
    "genres",
    "keywords",
    "cast",
    "crew",
    "popularity",
    "vote_average",
    "vote_count"
]

movies = movies[required_columns].copy()

# Add poster_path if it is not available
movies["poster_path"] = ""

movies = movies.rename(columns={
    "id": "movie_id",
    "title_movie": "title"
})

# ----------------------------------
# 4. Handle missing values
# ----------------------------------

movies["overview"] = movies["overview"].fillna("")
movies["title"] = movies["title"].fillna("")

movies["popularity"] = pd.to_numeric(
    movies["popularity"], errors="coerce"
).fillna(0)

movies["vote_average"] = pd.to_numeric(
    movies["vote_average"], errors="coerce"
).fillna(0)

movies["vote_count"] = pd.to_numeric(
    movies["vote_count"], errors="coerce"
).fillna(0)

movies["poster_path"] = movies["poster_path"].fillna("")

movies = movies[movies["title"].str.strip() != ""]

# ----------------------------------
# 5. Extract genre names
# ----------------------------------

def extract_names(text):
    try:
        data = ast.literal_eval(text)

        if isinstance(data, list):
            return [
                item["name"]
                for item in data
                if isinstance(item, dict) and "name" in item
            ]

        return []

    except (ValueError, SyntaxError, TypeError):
        return []


movies["genres"] = movies["genres"].apply(extract_names)

# ----------------------------------
# 6. Extract keywords
# ----------------------------------

movies["keywords"] = movies["keywords"].apply(extract_names)

# ----------------------------------
# 7. Extract top 3 actors
# ----------------------------------

def extract_cast(text):
    try:
        data = ast.literal_eval(text)

        if isinstance(data, list):
            return [
                item["name"]
                for item in data[:3]
                if isinstance(item, dict) and "name" in item
            ]

        return []

    except (ValueError, SyntaxError, TypeError):
        return []


movies["cast"] = movies["cast"].apply(extract_cast)

# ----------------------------------
# 8. Extract director
# ----------------------------------

def extract_director(text):
    try:
        data = ast.literal_eval(text)

        if isinstance(data, list):
            for item in data:
                if (
                    isinstance(item, dict)
                    and item.get("job") == "Director"
                ):
                    return [item["name"]]

        return []

    except (ValueError, SyntaxError, TypeError):
        return []


movies["crew"] = movies["crew"].apply(extract_director)

# ----------------------------------
# 9. Create combined movie tags
# ----------------------------------

movies["tags"] = (
    movies["overview"] + " " +
    movies["genres"].apply(lambda x: " ".join(x)) + " " +
    movies["keywords"].apply(lambda x: " ".join(x)) + " " +
    movies["cast"].apply(lambda x: " ".join(x)) + " " +
    movies["crew"].apply(lambda x: " ".join(x))
)

movies["tags"] = (
    movies["tags"]
    .str.lower()
    .str.replace(r"\s+", " ", regex=True)
    .str.strip()
)

# ----------------------------------
# 10. Select final columns
# ----------------------------------

processed_movies = movies[
    [
        "movie_id",
        "title",
        "overview",
        "genres",
        "popularity",
        "vote_average",
        "vote_count",
        "poster_path",
        "tags"
    ]
].copy()

# Convert genres from Python lists into readable text
processed_movies["genres"] = processed_movies["genres"].apply(
    lambda x: ", ".join(x)
)

# Remove duplicate movies
processed_movies = processed_movies.drop_duplicates(
    subset=["movie_id"]
)

# ----------------------------------
# 11. Save processed dataset
# ----------------------------------

os.makedirs("dataset", exist_ok=True)

processed_movies.to_csv(
    "dataset/processed_movies.csv",
    index=False
)

# ----------------------------------
# 12. Display completion details
# ----------------------------------

print("\nPreprocessing completed successfully!")

print("Final dataset shape:", processed_movies.shape)

print("\nFirst 5 processed movies:")
print(
    processed_movies[
        ["movie_id", "title", "genres", "tags"]
    ].head()
)

print("\nProcessed dataset saved at:")
print("dataset/processed_movies.csv")

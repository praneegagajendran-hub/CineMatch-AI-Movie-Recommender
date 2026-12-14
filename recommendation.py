
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ----------------------------------
# 1. Load processed movie dataset
# ----------------------------------

movies = pd.read_csv("dataset/processed_movies.csv")

print("Movie dataset loaded successfully!")

# ----------------------------------
# 2. Convert movie tags into vectors
# ----------------------------------

tfidf = TfidfVectorizer(
    max_features=5000,
    stop_words="english"
)

vectors = tfidf.fit_transform(
    movies["tags"].fillna("")
)

print("Movie features converted successfully!")

# ----------------------------------
# 3. Calculate similarity
# ----------------------------------

similarity = cosine_similarity(vectors)

print("Similarity calculation completed!")

# ----------------------------------
# 4. Movie recommendation function
# ----------------------------------

def recommend(movie_name):

    movie_name = movie_name.strip().lower()

    matches = movies[
        movies["title"].str.lower() == movie_name
    ]

    if matches.empty:
        return []

    movie_index = matches.index[0]

    distances = list(
        enumerate(similarity[movie_index])
    )

    # Sort by similarity score
    distances = sorted(
        distances,
        key=lambda x: x[1],
        reverse=True
    )

    recommendations = []

    for index, score in distances:

        # Skip the selected movie itself
        if index == movie_index:
            continue

        recommendations.append({
            "title": movies.iloc[index]["title"],
            "similarity": round(float(score), 4)
        })

        if len(recommendations) == 5:
            break

    return recommendations


# ----------------------------------
# 5. Test the recommendation system
# ----------------------------------

if __name__ == "__main__":

    movie = input("Enter a movie name: ")

    results = recommend(movie)

    if results:
        print("\nRecommended Movies:")

        for number, result in enumerate(results, start=1):

            print(
                f"{number}. {result['title']} "
                f"- Similarity: {result['similarity']}"
            )

    else:
        print("Movie not found in the dataset.")


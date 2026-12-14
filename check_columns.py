import pandas as pd

movies = pd.read_csv("dataset/tmdb_5000_movies.csv")

print("Available columns:")
print(movies.columns.tolist())

print("\nFirst 5 poster paths:")
if "poster_path" in movies.columns:
    print(movies["poster_path"].head())
else:
    print("poster_path column not found")
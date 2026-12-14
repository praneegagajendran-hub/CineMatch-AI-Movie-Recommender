

from google import genai


def generate_explanations(
    selected_movie,
    recommendations,
    movies,
    api_key
):

    client = genai.Client(api_key=api_key)

    selected = movies[
        movies["title"].str.lower() == selected_movie.lower()
    ]

    if selected.empty:
        return "Selected movie not found."

    selected = selected.iloc[0]

    recommended_details = []

    for movie in recommendations:

        title = movie["title"]

        details = movies[
            movies["title"].str.lower() == title.lower()
        ]

        if details.empty:
            continue

        details = details.iloc[0]

        recommended_details.append({
            "title": title,
            "overview": str(details.get("overview", "")),
            "genres": str(details.get("genres", ""))
        })

    prompt = f"""
    You are a professional movie recommendation assistant.

    Selected movie:
    {selected_movie}

    Overview:
    {selected.get('overview', '')}

    Genres:
    {selected.get('genres', '')}

    Recommended movies:
    {recommended_details}

    For each recommended movie, explain why someone
    who likes the selected movie might enjoy it.

    Use only the provided information.
    Give two short sentences for each movie.
    Mention each movie title clearly.
    """

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )

    # Check the generated response
    if response.text:
        print("Gemini generated successfully!")
        print(response.text)
        return response.text

    # Check why the response is empty
    print("Gemini returned no text.")
    print("Prompt feedback:", response.prompt_feedback)
    print("Candidates:", response.candidates)

    return (
        "Gemini returned no text. "
        "Please check the Streamlit terminal for diagnostic details."
    )

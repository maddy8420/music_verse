import random

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

from services.song_loader import songs_df

# --- Build the TF-IDF based recommendation model once, at import time ---

# 1. Initialize the TF-IDF Vectorizer
tfidf = TfidfVectorizer(stop_words='english')

# 2. Fit and transform the hashtag data
tfidf_matrix = tfidf.fit_transform(songs_df['hashtag'])

# 3. Map "song name::singer" -> dataframe index, for quick lookups
indices = pd.Series(
    songs_df.index,
    index=(songs_df['song name'] + "::" + songs_df['singer'])
).drop_duplicates()


def get_personalized_recommendations(liked_rows, liked_song_tuples, limit=10):
    """
    Build a 'taste profile' by averaging the TF-IDF vectors of every song
    the user liked, then return the most similar songs they haven't
    already liked.
    """
    if not liked_rows:
        return []

    liked_indices = []
    for row in liked_rows:
        key = f"{row['song_title']}::{row['song_artist']}"
        if key in indices:
            liked_indices.append(indices[key])

    if not liked_indices:
        return []

    # Average the TF-IDF vectors of all liked songs into a single profile vector
    user_profile = np.asarray(tfidf_matrix[liked_indices].mean(axis=0))

    # Cosine similarity of every song against the user's profile
    cosine_similarities = linear_kernel(user_profile, tfidf_matrix)
    sim_scores = list(enumerate(cosine_similarities[0]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

    rec_indices_to_add = []
    for idx, score in sim_scores:
        if len(rec_indices_to_add) >= limit:
            break

        song_details = songs_df.iloc[idx]
        song_title = song_details['song name']
        song_artist = song_details['singer']

        if (song_title, song_artist) not in liked_song_tuples:
            rec_indices_to_add.append(idx)

    return songs_df.iloc[rec_indices_to_add].to_dict('records')


def filter_songs_by_tags(tags, limit=None, randomize=False):
    """
    Return every song whose hashtag list intersects with `tags`.
    Used for both 'trending' (global hot hashtags) and 'time of day' recommendations.
    """
    matched = []
    for _, song in songs_df.iterrows():
        song_tags = [t.strip().lower().replace('"', '') for t in song['hashtag'].split(',')]
        if any(tag in tags for tag in song_tags):
            matched.append(song.to_dict())

    if randomize and limit is not None:
        matched = random.sample(matched, min(len(matched), limit))

    return matched
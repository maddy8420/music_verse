import re
import pandas as pd

CSV_PATH = "songs1.csv"


def get_youtube_id(url):
    patterns = [r"v=([^&]+)", r"youtu\.be/([^?&]+)"]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def load_songs():
    try:
        df = pd.read_csv(CSV_PATH, encoding='latin1')
    except FileNotFoundError:
        raise RuntimeError(f"{CSV_PATH} not found.")

    df['yt_link'] = df['yt_link'].fillna('')
    df['video_id'] = df['yt_link'].apply(get_youtube_id)
    df['hashtag'] = df['hashtag'].fillna('')

    # Ensure string columns for search
    str_cols = ['song name', 'singer', 'hero', 'movie', 'genre', 'mood', 'language', 'music director']
    for col in str_cols:
        if col in df.columns:
            df[col] = df[col].fillna('').astype(str)

    # --- NEW: precomputed lowercase mirror columns for fast search ---
    # These are purely additive (new columns), used only by the search
    # endpoints in app.py. Nothing about the existing columns/behavior
    # changes, so this is safe for any code that reads songs_df elsewhere
    # (e.g. services/recommender.py, the /like route's hashtag lookup).
    for col in str_cols:
        if col in df.columns:
            df[f'_{col}_lc'] = df[col].str.lower()

    # Stable row id used by the frontend for DOM diffing / FLIP animations.
    # Falls back to the dataframe index if no natural id-like column exists.
    if 'id' not in df.columns:
        df['id'] = df.index.astype(str)
    else:
        df['id'] = df['id'].astype(str)

    return df


songs_df = load_songs()

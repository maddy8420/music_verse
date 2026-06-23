from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import pandas as pd
import mysql.connector
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from rapidfuzz import fuzz, process
import re
from datetime import datetime

from config.database import get_connection, init_db
from services.song_loader import songs_df
from services.recommender import get_personalized_recommendations, filter_songs_by_tags

app = Flask(__name__)
app.config['SECRET_KEY'] = 'be51dd25d3d2d69e943d37980e92d706'

# --- Initialize Extensions ---
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

# --- Create tables on startup ---
init_db()


class User(UserMixin):
    def __init__(self, id, email):
        self.id = id
        self.email = email


@login_manager.user_loader
def load_user(user_id):
    db_conn = None
    load_cursor = None
    try:
        db_conn = get_connection()
        load_cursor = db_conn.cursor(dictionary=True, buffered=True)
        load_cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        user_data = load_cursor.fetchone()
        if user_data:
            return User(id=user_data['id'], email=user_data['email'])
    except Exception as e:
        print(f"Error in load_user: {e}")
    finally:
        if load_cursor:
            load_cursor.close()
        if db_conn and db_conn.is_connected():
            db_conn.close()
    return None


# ---------- ROUTES ----------
@app.route('/')
def landing_page():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard_page'))
    return render_template('landingpage.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard_page'))
    # ... (unchanged login logic)
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        db_conn = None
        login_cursor = None
        try:
            db_conn = get_connection()
            login_cursor = db_conn.cursor(dictionary=True, buffered=True)
            login_cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            user_data = login_cursor.fetchone()
            if user_data and bcrypt.check_password_hash(user_data['password_hash'], password):
                user_obj = User(id=user_data['id'], email=user_data['email'])
                login_user(user_obj, remember=True)
                return redirect(url_for('dashboard_page'))
            else:
                flash('Login Unsuccessful. Please check email and password.', 'danger')
                return render_template('login.html', error='Invalid credentials')
        except Exception as e:
            print(f"Error during login: {e}")
            flash('An error occurred during login.', 'danger')
        finally:
            if login_cursor:
                login_cursor.close()
            if db_conn and db_conn.is_connected():
                db_conn.close()
    return render_template('login.html')


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard_page'))
    # ... (unchanged signup logic - abbreviated for brevity)
    db_conn = None
    signup_cursor = None
    try:
        db_conn = get_connection()
        signup_cursor = db_conn.cursor(dictionary=True, buffered=True)
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            signup_cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            existing_user = signup_cursor.fetchone()
            if existing_user:
                flash('An account with this email already exists.', 'warning')
                return render_template('signup.html', error='Email already in use')
            hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
            signup_cursor.execute("INSERT INTO users (email, password_hash) VALUES (%s, %s)", (email, hashed_password))
            db_conn.commit()
            signup_cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            new_user_data = signup_cursor.fetchone()
            user_obj = User(id=new_user_data['id'], email=new_user_data['email'])
            login_user(user_obj)
            return redirect(url_for('dashboard_page'))
    except Exception as e:
        if db_conn:
            db_conn.rollback()
        print(f"Error during signup: {e}")
        flash('An error occurred during signup.', 'danger')
    finally:
        if signup_cursor:
            signup_cursor.close()
        if db_conn and db_conn.is_connected():
            db_conn.close()
    return render_template('signup.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('landing_page'))


@app.route('/dashboard.html')
@login_required
def dashboard_page():
    return render_template('dashboard.html')


# ==================== INTELLIGENT SEARCH ====================
# Field weights — unchanged from the original, you can retune these freely.
SEARCH_WEIGHTS = {
    'song name': 7.0,
    'singer': 5.0,
    'hero': 10.0,
    'movie': 8.0,
    'genre': 4.0,
    'mood': 3.0,
    'language': 3.0,
    'hashtag': 2.0,
    'music director': 4.5,
}


def calculate_relevance_score(query_lc, song_row):
    """
    Weighted fuzzy relevance scoring across fields.

    NOTE: this now expects the already-lowercased query (query_lc) and reads
    from the precomputed `_<field>_lc` columns added in song_loader.py, so we
    avoid re-lowercasing every cell on every keystroke. Scoring math itself
    (WRatio/token_sort_ratio/partial_ratio blend + exact-phrase bonus) is
    identical to the original implementation.
    """
    if not query_lc:
        return 0.0

    score = 0.0
    for field, weight in SEARCH_WEIGHTS.items():
        lc_col = f'_{field}_lc'
        if lc_col in song_row and song_row[lc_col]:
            text = song_row[lc_col]
            wratio = fuzz.WRatio(query_lc, text)
            token_sort = fuzz.token_sort_ratio(query_lc, text)
            partial = fuzz.partial_ratio(query_lc, text)
            combined = (wratio * 0.5 + token_sort * 0.3 + partial * 0.2)
            score += (combined / 100.0) * weight

    # Bonus for exact phrase matches (same as original)
    if query_lc in song_row.get('_song name_lc', ''):
        score += 15
    if query_lc in song_row.get('_hero_lc', ''):
        score += 12

    return round(score, 4)


# Columns sent to the frontend for each song card. Keeping this explicit
# (rather than dumping the whole dataframe row) avoids leaking the internal
# `_<field>_lc` helper columns into the JSON payload.
RESPONSE_COLUMNS = [
    'id', 'song name', 'singer', 'hero', 'movie', 'genre', 'mood',
    'language', 'music director', 'hashtag', 'video_id', 'relevance',
]


def _to_response_records(df):
    cols = [c for c in RESPONSE_COLUMNS if c in df.columns]
    return df[cols].to_dict('records')


@app.route('/api/search')
@login_required
def api_search():
    """Live fuzzy search endpoint - returns ranked JSON. Never returns empty."""
    query = request.args.get('q', '').strip()

    if not query:
        # Return top songs when empty (same behavior as before)
        top_songs = songs_df.copy()
        top_songs['relevance'] = 100.0
        return jsonify(_to_response_records(top_songs.head(50)))

    query_lc = query.lower()

    # Compute relevance for all songs (fast enough for ~1k-10k songs since
    # we're operating on precomputed lowercase strings, not re-lowercasing
    # on every call)
    df = songs_df.copy()
    df['relevance'] = df.apply(lambda row: calculate_relevance_score(query_lc, row), axis=1)

    # Sort by relevance descending
    df_sorted = df.sort_values(by='relevance', ascending=False)

    # Always return results (no blank page) — top 60 for perf + UX
    return jsonify(_to_response_records(df_sorted.head(60)))


@app.route('/get_suggestions')
@login_required
def get_suggestions():
    """Fuzzy-ranked search-as-you-type suggestions."""
    query = request.args.get('q', '').lower().strip()
    if len(query) < 2:
        return jsonify([])

    candidates = []
    fields = ['song name', 'singer', 'hero', 'movie']

    for field in fields:
        lc_col = f'_{field}_lc'
        if lc_col in songs_df.columns:
            unique_vals = songs_df[[field, lc_col]].drop_duplicates(subset=lc_col)
            for _, row in unique_vals.iterrows():
                s = row[lc_col]
                if not s:
                    continue
                score = max(
                    fuzz.WRatio(query, s),
                    fuzz.token_sort_ratio(query, s)
                )
                if score > 60:
                    candidates.append((row[field], score, field))

    # Dedupe and sort
    seen = {}
    for val, score, field in candidates:
        if val not in seen or score > seen[val][0]:
            seen[val] = (score, field)

    suggestions = sorted(seen.items(), key=lambda x: x[1][0], reverse=True)[:8]
    return jsonify([
        {'text': item[0], 'field': item[1][1]}
        for item in suggestions
    ])


# Keep original routes for backward compatibility
@app.route('/home')
@login_required
def home():
    """
    Legacy SSR route — still works exactly as before for direct navigation,
    bookmarks, or JS-disabled clients. The live search experience now runs
    client-side via /api/search, but this route is untouched as a fallback
    and as the page that bootstraps the initial song list.
    """
    initial_songs = songs_df.copy()
    initial_songs['relevance'] = 100.0
    songs = _to_response_records(initial_songs.head(30))

    # Liked songs
    db_conn = None
    like_cursor = None
    liked_songs = {}
    try:
        db_conn = get_connection()
        like_cursor = db_conn.cursor(dictionary=True, buffered=True)
        like_cursor.execute("SELECT song_title, song_artist FROM user_likes WHERE user_id = %s", (current_user.id,))
        liked_rows = like_cursor.fetchall()
        liked_songs = {f"{r['song_title']}-{r['song_artist']}": True for r in liked_rows}
    except Exception as e:
        print(f"Error fetching likes: {e}")
    finally:
        if like_cursor:
            like_cursor.close()
        if db_conn and db_conn.is_connected():
            db_conn.close()

    return render_template('home2.html',
                           songs=songs,
                           query='',
                           liked_songs=liked_songs)


# Keep all other routes unchanged: /like, /recommend, etc.
@app.route('/like', methods=['POST'])
@login_required
def like_song():
    # ... (unchanged - full logic from original)
    db_conn = None
    like_cursor = None
    return_message = 'An error occurred.'
    try:
        db_conn = get_connection()
        like_cursor = db_conn.cursor(dictionary=True, buffered=True)
        data = request.get_json()
        title = data.get('title')
        artist = data.get('artist')
        user_id = current_user.id

        like_cursor.execute(
            "INSERT INTO user_likes (user_id, song_title, song_artist) VALUES (%s, %s, %s)",
            (user_id, title, artist)
        )

        song_row = songs_df[(songs_df['song name'] == title) & (songs_df['singer'] == artist)]
        if not song_row.empty:
            hashtags = [t.strip().lower().replace('"', '') for t in song_row.iloc[0]['hashtag'].split(',')]
            for tag in hashtags:
                if not tag:
                    continue
                like_cursor.execute("""
                    INSERT INTO hashtag_counts_global (hashtag, count, last_liked) 
                    VALUES (%s, 1, NOW()) 
                    ON DUPLICATE KEY UPDATE count = count + 1, last_liked = NOW()
                """, (tag,))
                like_cursor.execute("""
                    INSERT INTO user_hashtag_counts (user_id, hashtag, count) 
                    VALUES (%s, %s, 1) 
                    ON DUPLICATE KEY UPDATE count = count + 1
                """, (user_id, tag))

        db_conn.commit()
        return_message = 'Liked!'
    except mysql.connector.Error as err:
        if db_conn:
            db_conn.rollback()
        if err.errno == 1062:
            return_message = 'You already liked this song.'
        else:
            return_message = f'An error occurred: {err}'
    except Exception as e:
        if db_conn:
            db_conn.rollback()
        return_message = f'A general error occurred: {e}'
    finally:
        if like_cursor:
            like_cursor.close()
        if db_conn and db_conn.is_connected():
            db_conn.close()

    return jsonify({'message': return_message})


@app.route('/recommend')
@login_required
def recommend():
    # ... (unchanged recommendation logic)
    db_conn = None
    rec_cursor = None
    personalized_songs, trending_songs, time_songs = [], [], []
    liked_songs_dict = {}
    try:
        db_conn = get_connection()
        rec_cursor = db_conn.cursor(dictionary=True, buffered=True)
        user_id = current_user.id
        rec_cursor.execute("SELECT song_title, song_artist FROM user_likes WHERE user_id = %s", (user_id,))
        liked_rows = rec_cursor.fetchall()
        liked_song_tuples = set((r['song_title'], r['song_artist']) for r in liked_rows)
        personalized_songs = get_personalized_recommendations(liked_rows, liked_song_tuples, limit=10)

        rec_cursor.execute("""
            SELECT hashtag, (count / (TIMESTAMPDIFF(HOUR, last_liked, NOW()) + 2)) AS hotness_score
            FROM hashtag_counts_global
            WHERE last_liked IS NOT NULL
            ORDER BY hotness_score DESC LIMIT 10
        """)
        global_top_tags = [row['hashtag'] for row in rec_cursor.fetchall()]
        if global_top_tags:
            trending_songs = filter_songs_by_tags(global_top_tags, limit=10, randomize=True)

        current_hour = datetime.now().hour
        if 7 <= current_hour < 10:
            time_tags = ['#bhakthi', '#devotional', '#joosh']
        elif 10 <= current_hour < 19:
            time_tags = ['#joyful', '#party', '#peace', '#phonk']
        elif 19 <= current_hour < 22:
            time_tags = ['#love', '#romantic']
        else:
            time_tags = ['#feeling', '#sad']
        time_songs = filter_songs_by_tags(time_tags, limit=10, randomize=True)

        liked_songs_dict = {f"{r['song_title']}-{r['song_artist']}": True for r in liked_rows}
    except Exception as e:
        print(f"Error in /recommend: {e}")
    finally:
        if rec_cursor:
            rec_cursor.close()
        if db_conn and db_conn.is_connected():
            db_conn.close()

    return render_template('recommend.html',
                           personalized_songs=personalized_songs,
                           trending_songs=trending_songs,
                           time_songs=time_songs,
                           liked_songs=liked_songs_dict)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

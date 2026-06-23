import mysql.connector
from mysql.connector import pooling

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "rootadmin",
    "database": "musicdb2",
}

# --- Connection Pool ---
try:
    db_pool = pooling.MySQLConnectionPool(
        pool_name="my_pool",
        pool_size=5,  # Pool of 5 connections
        autocommit=False,
        **DB_CONFIG
    )
except Exception as e:
    print("ERROR: could not create MySQL connection pool:", e)
    raise


def get_connection():
    """Borrow a connection from the pool. Caller must close it when done
    (closing returns it to the pool)."""
    return db_pool.get_connection()


def init_db():
    """Create all required tables if they don't already exist (idempotent)."""
    db_conn = None
    cursor = None
    try:
        db_conn = get_connection()
        cursor = db_conn.cursor(dictionary=True)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            email VARCHAR(255) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_likes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            song_title VARCHAR(255) NOT NULL,
            song_artist VARCHAR(255) NOT NULL,
            liked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE KEY (user_id, song_title, song_artist)
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS hashtag_counts_global (
            id INT AUTO_INCREMENT PRIMARY KEY,
            hashtag VARCHAR(255) UNIQUE NOT NULL,
            count INT DEFAULT 1,
            last_liked TIMESTAMP NULL DEFAULT NULL
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_hashtag_counts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id INT NOT NULL,
            hashtag VARCHAR(255) NOT NULL,
            count INT DEFAULT 1,
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE KEY (user_id, hashtag)
        )
        """)

        # --- Spaces Feature Tables ---
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS spaces (
            id          INT AUTO_INCREMENT PRIMARY KEY,
            user_id     INT NOT NULL,
            name        VARCHAR(255) NOT NULL,
            emoji       VARCHAR(10) DEFAULT '🎵',
            color       VARCHAR(20) DEFAULT '#818cf8',
            is_hidden   BOOLEAN DEFAULT FALSE,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE KEY  uq_user_space_name (user_id, name)
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS space_tags (
            id          INT AUTO_INCREMENT PRIMARY KEY,
            space_id    INT NOT NULL,
            tag_value   VARCHAR(255) NOT NULL,
            tag_type    VARCHAR(50) NOT NULL DEFAULT 'auto',
            FOREIGN KEY (space_id) REFERENCES spaces(id) ON DELETE CASCADE,
            UNIQUE KEY  uq_space_tag (space_id, tag_value)
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS space_songs (
            id          INT AUTO_INCREMENT PRIMARY KEY,
            space_id    INT NOT NULL,
            song_title  VARCHAR(255) NOT NULL,
            song_artist VARCHAR(255) NOT NULL,
            source      VARCHAR(20) DEFAULT 'auto',
            added_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (space_id) REFERENCES spaces(id) ON DELETE CASCADE,
            UNIQUE KEY  uq_space_song (space_id, song_title, song_artist)
        )
        """)

        db_conn.commit()
    except Exception as e:
        print(f"Error creating tables: {e}")
    finally:
        if cursor:
            cursor.close()
        if db_conn and db_conn.is_connected():
            db_conn.close()
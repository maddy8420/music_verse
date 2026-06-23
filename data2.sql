-- Create database
CREATE DATABASE IF NOT EXISTS musicdb2;
USE musicdb2;

-- Drop tables in reverse order to avoid foreign key errors
DROP TABLE IF EXISTS user_hashtag_counts;
DROP TABLE IF EXISTS user_likes;
DROP TABLE IF EXISTS hashtag_counts_global;
DROP TABLE IF EXISTS users;

-- ---------------------------------
-- 1. Users Table
-- Stores user login information
-- ---------------------------------
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL
);

-- ---------------------------------
-- 2. User Likes Table
-- Logs every single like event per user
-- ---------------------------------
CREATE TABLE user_likes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    song_title VARCHAR(255) NOT NULL,
    song_artist VARCHAR(255) NOT NULL,
    liked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    -- A user can only like a specific song once
    UNIQUE KEY (user_id, song_title, song_artist)
);

-- ---------------------------------
-- 3. Global Hashtag Counts Table
-- Tracks counts for ALL users (for "Trending" row)
-- ---------------------------------
CREATE TABLE hashtag_counts_global (
    id INT AUTO_INCREMENT PRIMARY KEY,
    hashtag VARCHAR(255) UNIQUE NOT NULL,
    -- Default to 0 so we can pre-populate them
    count INT DEFAULT 0,
    last_liked TIMESTAMP NULL DEFAULT NULL
);

-- ---------------------------------
-- 4. User-Specific Hashtag Counts Table
-- Tracks counts PER user (for "Specially For You" row)
-- ---------------------------------
CREATE TABLE user_hashtag_counts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    hashtag VARCHAR(255) NOT NULL,
    -- When a hashtag is first added, its count is 1
    count INT DEFAULT 1,
    FOREIGN KEY (user_id) REFERENCES users(id),
    -- Each user has only one row per hashtag
    UNIQUE KEY (user_id, hashtag)
);

-- ---------------------------------
-- 5. Pre-populate Global Hashtags
-- This adds all your hashtags to the global table with a 0 count.
-- ---------------------------------
INSERT INTO hashtag_counts_global (hashtag, count) VALUES
('#bhakthi', 0),
('#deviotional', 0),
('#madappa', 0),
('#ganeshachatruti', 0),
('#love', 0),
('#joyful', 0),
('#celebratory', 0),
('#romantic', 0),
('#retro', 0),
('#feeling', 0),
('#calm', 0),
('#energy', 0),
('#power', 0),
('#joosh', 0),
('#party', 0),
('#friends', 0),
('#friendship', 0),
('#pop', 0),
('#phonk', 0);
INSERT INTO hashtag_counts_global (hashtag, count) VALUES
("#shiva", 0);
INSERT INTO hashtag_counts_global (hashtag, count) VALUES
("#kalabhirava", 0);
-- ---
COMMIT;
SHOW DATABASES;
select * from users;
select * from user_likes;
select * from  hashtag_counts_global;
select * from user_hashtag_counts;


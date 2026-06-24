# 🎵 MusicVerse

> Personalized Music Recommendation and Discovery Platform

[![Python](https://img.shields.io/badge/Python-3.10.11-blue?logo=python)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-Web%20Framework-black?logo=flask)](https://flask.palletsprojects.com/)
[![MySQL](https://img.shields.io/badge/MySQL-Database-blue?logo=mysql)](https://www.mysql.com/)
[![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-purple?logo=pandas)](https://pandas.pydata.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Recommendation-orange?logo=scikitlearn)](https://scikit-learn.org/)

---

## 📖 Overview

MusicVerse is a full-stack music discovery platform that provides personalized song recommendations using content-based filtering techniques and user interaction data.

The platform combines recommendation systems, trending analytics, search functionality, and personalized user profiles to create an engaging music exploration experience.

Unlike traditional music players, MusicVerse focuses on helping users discover relevant songs using user preferences, interaction history, and metadata-based recommendation techniques.

---

## 🏗️ Architecture

### Recommendation Workflow

```text
User Likes
     │
     ▼
Song Metadata
(Genre, Mood, Hashtags,
Singer, Movie)
     │
     ▼
TF-IDF Vectorization
     │
     ▼
Cosine Similarity
     │
     ▼
Personalized Recommendations
```

---

## ✨ Features

* 🔐 Secure User Authentication
* ❤️ Like & Preference Tracking
* 🎯 Personalized Recommendations
* 📈 Trending Song Recommendations
* ⏰ Time-Based Song Suggestions
* 🔍 Intelligent Song Search
* ▶️ YouTube Playback Integration
* 🎨 Modern Responsive User Interface
* 📊 User Preference Analytics
* 🗂️ Metadata-Based Recommendation Engine

---

## 🛠️ Tech Stack

| Layer                 | Technology                |
| --------------------- | ------------------------- |
| Language              | Python 3.10.11            |
| Backend               | Flask                     |
| Authentication        | Flask-Login, Flask-Bcrypt |
| Database              | MySQL                     |
| Data Processing       | Pandas, NumPy             |
| Recommendation System | Scikit-Learn              |
| Similarity Measure    | Cosine Similarity         |
| Feature Extraction    | TF-IDF Vectorizer         |
| Search Ranking        | RapidFuzz                 |
| Frontend              | HTML, CSS, JavaScript     |
| UI Enhancements       | Tailwind CSS, Vanta.js    |

---

## 📂 Project Structure

```text
MusicVerse/

│
├── app.py
│
├── config/
│   └── database.py
│
├── services/
│   ├── song_loader.py
│   └── recommender.py
│
├── templates/
│
├── static/
│
├── requirements.txt
│
└── songs1.csv
```

---

## 🎯 Recommendation Strategy

MusicVerse uses a Content-Based Recommendation System.

Recommendations are generated using:

* User liked songs
* Song hashtags
* Genre similarity
* Mood similarity
* Artist similarity
* Metadata matching

The recommendation engine applies TF-IDF vectorization on song metadata and calculates similarity scores using cosine similarity.

---

## 🔍 Search System

MusicVerse includes an intelligent search system that supports:

* Live Search
* Fuzzy Matching
* Search Suggestions
* Metadata-Based Ranking
* Relevance Scoring

Search results are ranked using song metadata such as:

* Song Name
* Singer
* Movie
* Genre
* Hashtags

to improve discovery and user experience.

---

## 📊 Database Design

### Users

Stores:

* User accounts
* Login credentials

### User Likes

Stores:

* Liked songs
* User preference history

### Hashtag Analytics

Stores:

* Global hashtag popularity
* User-specific hashtag interactions

Used for personalized recommendations and trending analysis.

---

## ⚙️ Setup & Installation

### Prerequisites

* Python 3.10.11
* MySQL Server

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/musicverse.git

cd musicverse
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate Environment

Windows:

```bash
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Create Database

```sql
CREATE DATABASE musicdb2;
```

Update database credentials inside:

```text
config/database.py
```

### 6. Run Application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

---

## 🎶 Adding New Songs

Want to add your favorite song to MusicVerse?

It's surprisingly simple:

1. Open `songs1.csv`
2. Add a new row with song metadata
3. Paste the YouTube link into the `yt_link` column
4. Save the file
5. Restart the application

🎉 That's it!

If the metadata is filled correctly, MusicVerse will automatically include the song in:

* Search Results
* Recommendations
* Trending Analysis
* Personalized Suggestions

In short:

> "If you have a YouTube link, MusicVerse has room for the song." 😄

---

## 📈 Key Learning Outcomes

Through this project, I explored:

* Recommendation Systems
* Content-Based Filtering
* Search & Ranking
* User Personalization
* Database Design
* Data Processing with Pandas
* Full-Stack Web Development
* User Behavior Analytics

---

## ⚠️ Limitations

* Recommendations depend on metadata quality.
* Content-based filtering may limit recommendation diversity.
* Recommendation quality improves with increased user interaction data.
* Search quality depends on the completeness of song metadata.

### Media Availability

MusicVerse relies on publicly accessible YouTube videos for playback.

Some songs may not play correctly due to:

* Regional restrictions
* Copyright limitations
* Disabled embedding by the content owner
* Video removal from YouTube
* Changes to the original YouTube URL

These limitations are outside the control of the application.

---

## 🔮 Future Enhancements

* Hybrid Recommendation Systems
* Collaborative Filtering
* Playlist Generation
* Advanced Analytics Dashboard
* Real-Time Trending Insights
* User Listening Statistics
* Smart Music Spaces
* Enhanced Recommendation Explainability

---

## 👨‍💻 Author

**Madhu Sudhan C**

Computer Science Undergraduate

Interested in:

* Recommendation Systems
* Machine Learning
* Data Science
* LLM Security
* Product Development

---

## 📝 Conclusion

MusicVerse demonstrates the practical application of recommendation systems in music discovery. By combining user preference analysis, metadata-based similarity, intelligent search, and full-stack web development, the project delivers a personalized and interactive music exploration experience.

The project serves as a practical implementation of recommendation system concepts while showcasing database design, user personalization, search ranking, and modern web application development.

⭐ If you found this project interesting, consider starring the repository.

## Snapshots
<img width="1912" height="907" alt="image" src="https://github.com/user-attachments/assets/71d7068c-442d-478f-999e-9b2d4194a223" />

<img width="1918" height="920" alt="image" src="https://github.com/user-attachments/assets/711c5fbd-1d76-41b6-bb0f-527b4f5f91d7" />

<img width="1918" height="905" alt="image" src="https://github.com/user-attachments/assets/222f82f0-c0ab-416e-9591-b9e3ea20bba2" />

<img width="1912" height="913" alt="image" src="https://github.com/user-attachments/assets/2af5aa42-6593-4b93-bab0-845fe0ccb700" />

<img width="1890" height="917" alt="image" src="https://github.com/user-attachments/assets/3d08e573-821c-47a1-8bf2-96145f903d52" />

<img width="1917" height="910" alt="image" src="https://github.com/user-attachments/assets/66ceb300-2958-4ca4-b7e9-140cc411fa22" />




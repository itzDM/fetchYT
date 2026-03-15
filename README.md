# FetchYT API

A lightweight API built with FastAPI that fetches video and playlist data from YouTube using pytubefix.

This API is designed for websites that want to display YouTube video information without using the official YouTube Data API.

Features

- Fetch single video details
- Fetch playlist video details
- Formatted duration (mm:ss)
- In-memory caching
- Automatic cache refresh every 24 hours
- Fast playlist fetching using parallel threads

---

## Remote Deployment URL

- https://fetchyt-9x0l.onrender.com

## Installation

Clone the repository

git clone https://github.com/yourusername/pytubeflix-api.git

cd pytubeflix-api

Install dependencies

pip install -r requirements.txt

---

## Run Locally

Start the server

uvicorn main:app --reload

API will run at

http://127.0.0.1:8000

Swagger API docs

http://127.0.0.1:8000/docs

---

## API Endpoints

### Get Video Details

GET /video

Example

/video?url=https://www.youtube.com/watch?v=VIDEO_ID

Response Example

{
"title": "Example Video",
"thumbnail": "...jpg",
"duration": "5:30",
"duration_seconds": 330,
"views": 12000,
"author": "Channel Name",
"video_url": "https://youtube.com/watch?v=..."
}

---

### Get Playlist Videos

GET /playlist

Example

/playlist?url=https://www.youtube.com/playlist?list=PLAYLIST_ID

Response Example

{
"playlist_title": "Example Playlist",
"total_videos": 10,
"videos": [
{
"title": "Video 1",
"thumbnail": "...jpg",
"duration": "4:22",
"video_url": "https://youtube.com/watch?v=..."
}
]
}

---

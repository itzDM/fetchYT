from fastapi import FastAPI, HTTPException
from pytubefix import YouTube, Playlist
from cachetools import TTLCache
from concurrent.futures import ThreadPoolExecutor
from apscheduler.schedulers.background import BackgroundScheduler

app = FastAPI(title="fetchYT API", description="A lightweight API built with FastAPI that fetches video and playlist data from YouTube using pytubefix.", version="1.0.0")

cache = TTLCache(maxsize=100, ttl=86400)  # 24h cache
tracked_playlists = set()
tracked_videos = set()

scheduler = BackgroundScheduler()


# -------------------
# duration formatter
# -------------------
def format_duration(seconds):
    m = seconds // 60
    s = seconds % 60
    return f"{m}:{s:02d}"


# -------------------
# extract video data
# -------------------
def get_video_data(video):
    try:
        return {
            "title": video.title,
            "thumbnail": video.thumbnail_url,
            "duration": format_duration(video.length),
            "duration_seconds": video.length,
            "author": video.author,
            "views": video.views,
            "video_url": video.watch_url
        }
    except:
        return None


# -------------------
# refresh cached data
# -------------------
def refresh_cache():

    for url in tracked_videos:
        try:
            yt = YouTube(url,use_oauth=False,allow_oauth_cache=True,client="ANDROID")
            cache[url] = {
                "title": yt.title,
                "thumbnail": yt.thumbnail_url,
                "duration": format_duration(yt.length),
                "duration_seconds": yt.length,
                "views": yt.views,
                "author": yt.author,
                "video_url": yt.watch_url
            }
        except:
            pass

    for url in tracked_playlists:
        try:
            playlist = Playlist(url)

            with ThreadPoolExecutor(max_workers=10) as executor:
                videos = list(executor.map(get_video_data, playlist.videos))

            cache[url] = {
                "playlist_title": playlist.title,
                "total_videos": len(videos),
                "videos": [v for v in videos if v]
            }

        except:
            pass


# run every 24 hours
scheduler.add_job(refresh_cache, "interval", hours=24)
scheduler.start()


# -------------------
# video endpoint
# -------------------
@app.get("/video")
def get_video(url: str):

    tracked_videos.add(url)

    if url in cache:
        return cache[url]

    try:
        yt = YouTube(url)

        data = {
            "title": yt.title,
            "thumbnail": yt.thumbnail_url,
            "duration": format_duration(yt.length),
            "duration_seconds": yt.length,
            "author": yt.author,
            "video_url": yt.watch_url,
            "description": yt.description
        }

        cache[url] = data
        return data

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# -------------------
# playlist endpoint
# -------------------
@app.get("/playlist")
def get_playlist(url: str):

    tracked_playlists.add(url)

    if url in cache:
        return cache[url]

    try:
        playlist = Playlist(url)

        with ThreadPoolExecutor(max_workers=10) as executor:
            videos = list(executor.map(get_video_data, playlist.videos))

        data = {
            "playlist_title": playlist.title,
            "total_videos": len(videos),
            "playlist_thumbnail": playlist.thumbnail_url,
            "playlist_description": playlist.description,
            "videos": [v for v in videos if v]
        }

        cache[url] = data
        return data

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))



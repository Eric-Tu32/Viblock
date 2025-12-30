import os
import yt_dlp
import time

from VLCPlayer import VLCPlayer

def clean_youtube_url(url):
    if "watch?v=" in url:
        base = url.split("watch?v=")[1]
        video_id = base.split("&")[0]
        return "https://www.youtube.com/watch?v=" + video_id
    return url

def get_stream_data(url):
    url = clean_youtube_url(url)
    ydl_opts = {
        "format": "bestaudio",
        "quiet": True,
        "no_warnings": True,
        "skip_download": True
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return info["url"], info["duration"], info["title"]

# youtube_url = "https://www.youtube.com/watch?v=BNhiW3r6zy4&list=RDBNhiW3r6zy4&start_radio=1"
youtube_url = "https://www.youtube.com/watch?v=lsR7x3trYD4&list=RDlsR7x3trYD4&start_radio=1&pp=oAcB"

stream_url, stream_duration, stream_title = get_stream_data(youtube_url)

player = VLCPlayer()
player.set_media(stream_url, stream_title, stream_duration)

player.play()
print("Playing:", stream_title)
print(player.get_state())
time.sleep(stream_duration + 3)

# print("State:", player.get_state())
# print("VLC log saved to vlc_log.txt")
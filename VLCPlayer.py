import os
import vlc
import math

import yt_dlp

from textual.message import Message

VLC_PATH = r"C:\Program Files\VideoLAN\VLC"
os.add_dll_directory(VLC_PATH)

class VLCPlayer():
    def __init__(self, update_playback_callback):
        self.instance = vlc.Instance([
            '--no-video',
            '--file-logging',
            '--logfile=vlc_log.txt',
            '-vvv'   # verbose
        ])

        self.update_playback_callback = update_playback_callback

        self.player = self.instance.media_player_new()
        self.media = None
        self.stream_title = ""
        self.stream_duration = 0
        self.last_second = -1

        self.repeat = False
        self.playlist = [
            {
                "url": "https://www.youtube.com/watch?v=FAyKDaXEAgc",
                "title": "here's a 10 second joke because you're busy",
                "duration": 10.0
            }
        ]

        self.set_volume(50)

        # Attach events
        em = self.player.event_manager()
        em.event_attach(vlc.EventType.MediaPlayerEndReached, self.on_end)
        em.event_attach(vlc.EventType.MediaPlayerTimeChanged, self.on_time_changed)
    
    def set_media(self, stream_url, stream_title, stream_duration):
        url = self.resolve_yt_url(stream_url)
        self.media = self.instance.media_new(url)
        self.media.parse_with_options(vlc.MediaParseFlag.local, timeout=5)
        self.player.set_media(self.media)
        self.stream_title = stream_title
        self.stream_duration = stream_duration
        self.last_second = -1
        print(stream_url, stream_title, stream_duration)
    
    def add_media_to_playlist(self, item):
        self.playlist.append(item)
    
    def get_state(self):
        return self.player.get_state()

    def get_timestamp(self):
        return self.last_second

    def resolve_yt_url(self, url: str):
        def clean_youtube_url(url):
            if "watch?v=" in url:
                base = url.split("watch?v=")[1]
                video_id = base.split("&")[0]
                return "https://www.youtube.com/watch?v=" + video_id
            return url
        url = clean_youtube_url(url)
        ydl_opts = {
            "format": "bestaudio",
            "quiet": True,
            "no_warnings": True,
            "skip_download": True
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return info["url"] # , info["duration"], info["title"]

    # ---------------------------
    # Event handlers
    # ---------------------------
    def on_end(self, event):
        self.last_second = math.floor(self.player.get_time() / 1000)
        print("Playback ended!")
        
        if len(self.playlist) > 0:
            media = self.playlist.pop(0)
            try:
                pass
                # print(media)
                # self.set_media(url, title, duration)
                # self.update_playback_callback(media["url"], media["title"], media["duration"])
                # print(len(self.playlist))
            except Exception as e:
                print(e)

    def on_time_changed(self, event):
        cur_sec = math.floor(self.player.get_time() / 1000)
        if abs(self.last_second - cur_sec) >= 1:
            self.last_second = cur_sec

    # ---------------------------
    # Basic Controls
    # ---------------------------
    def play(self):
        if not self.media:
            raise Exception("no media found")
        try:
            self.player.play()
        except Exception as e:
            print(e)
            raise Exception(e)

    def stop(self):
        self.player.stop()

    def pause_resume(self):
        """Pauses or resume playback."""
        if self.player.is_playing() == 0:  # 0 = paused or stopped
            self.player.play()
        else:
            self.player.pause()
    # ---------------------------
    # Seeking
    # ---------------------------
    def seek_absolute(self, seconds):
        """
        Seek to an exact position (in seconds).
        """
        if seconds < 0:
            seconds = 0
        if self.stream_duration and seconds > self.stream_duration:
            seconds = self.stream_duration

        self.player.set_time(int(seconds * 1000))

    def seek_relative(self, delta_seconds):
        """
        Seek forward/backward by delta seconds.
        Negative values will rewind.
        """
        current_sec = self.player.get_time() / 1000
        self.seek_absolute(current_sec + delta_seconds)

    # ---------------------------
    # Volume Control
    # ---------------------------
    def set_volume(self, vol):
        """
        Set volume 0–100.
        """
        vol = max(0, min(100, vol))
        self.player.audio_set_volume(vol)

    def get_volume(self):
        return self.player.audio_get_volume()

    def volume_up(self, step=5):
        new_vol = self.get_volume() + step
        self.set_volume(new_vol)

    def volume_down(self, step=5):
        new_vol = self.get_volume() - step
        self.set_volume(new_vol)
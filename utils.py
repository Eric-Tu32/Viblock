import yt_dlp
import unicodedata

def normalize_text(s: str) -> str:
    return unicodedata.normalize("NFKC", s)

def escape_string(s: str) -> str:
    # Escape quotes and backslashes for safe markup
    return s.replace("\\", "\\\\").replace('"', '\\"')

def clear_container(container):
    container.remove_children()
    for child in container.children:
        child.remove()

def search_youtube(query: str) -> list[dict]:
        """Use yt_dlp to search YouTube and return clean video entries."""
        search_query = f"ytsearch20:{query}"  # <-- correct search format

        ydl_opts = {
            "quiet": True,
            "skip_download": True,
            "extract_flat": True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            try:
                info = ydl.extract_info(search_query, download=False)
            except Exception:
                return []

        entries = info.get("entries", [])
        results = []

        for item in entries:
            # Accept these result types (modern yt_dlp uses them)
            if item.get("_type") not in (None, "video", "url", "url_transparent"):
                continue
            if not item.get("duration") or not item.get("view_count"):
                continue

            video_id = item.get("id")
            title = item.get("title")
            # view = item.get("view_count")
            # channel = item.get("channel")
            # duration = item.get("duration")
            # upload_date = item.get("upload_date")


            if not video_id or not title:
                continue

            # results.append({"id": video_id, "title": title, "view": view, "channel": channel, "duration": duration, "upload_date": upload_date})
            results.append(item)

        return results

def get_entry_of_title(title: str):
    print(title)
    search_query = f"ytsearch1:{title}"  # top 1 match

    ydl_opts = {
        "quiet": True,
        "extract_flat": True,  # fast, minimal parsing
        "skip_download": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(search_query, download=False)
        entry = info["entries"][0] 
        return entry



def format_count(n):
    if n is None:
        return "-"
    if n < 1000:
        return str(n)
    elif n < 1_000_000:
        return f"{n/1000:.1f}K".rstrip('0').rstrip('.')
    elif n < 1_000_000_000:
        return f"{n/1_000_000:.1f}M".rstrip('0').rstrip('.')
    else:
        return f"{n/1_000_000_000:.1f}B".rstrip('0').rstrip('.')

def format_seconds(seconds: int) -> str:
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"
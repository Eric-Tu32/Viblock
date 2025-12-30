from datetime import datetime
import threading
import time
from textual.app import App, ComposeResult, Binding
from textual.containers import VerticalScroll, Vertical, Horizontal, Container
from textual.widgets import Input, Static, Button
from textual.reactive import reactive

import asyncio
from MarqueeButton import MarqueeButton
from utils import escape_string, format_seconds, search_youtube, clear_container, format_count, normalize_text
from VLCPlayer import VLCPlayer
from PlaybackControl import PlaybackControl
from Marquee import Marquee
from Sidebar import Sidebar


class YTSearchApp(App):
    CSS_PATH = "app.tcss"

    BINDINGS = [
        ("space", "pause_resume", "Pause or resume the playback"),
        Binding("up", "volume_up", "Increase volume by 5", priority=True),
        Binding("down", "volume_down", "Decrease volume by 5", priority=True),
        Binding("left", "rewind_10s", "Rewind 10 seconds", priority=True),
        Binding("right", "skip_10s", "Skip 10 seconds", priority=True),
        Binding("ctrl+s", "toggle_sidebar", "Toggle sidebar", priority=True)
    ]

    theme = "nord"
    search_query = reactive("")

    def compose(self) -> ComposeResult:
        yield Sidebar(classes="-hidden")
        yield Input(placeholder="Search YouTube…", id="search")
        yield VerticalScroll(id="results")
        yield Horizontal(id="media-control")
    
    def on_mount(self) -> None:

        self.player = VLCPlayer(self.update_playback_control)

        self.MediaControl = self.query_one("#media-control", Horizontal)
        self.MediaControl.mount(Container(
            Static(f"No song is playing"),
            id="left_section"
        ))
        self.MediaControl.mount(Container(
            Static(f"Search for songs to play"),
            id="center_section"
        ))
        self.MediaControl.mount(Container(
            Static(f"Volume: {self.player.get_volume()}"),
            id="right_section"
        ))
    
    def on_ready(self):
        self.set_interval(0.35, self.global_scroll)
    
    def global_scroll(self):
        for widget in self.query(Marquee):
            widget.scroll()

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        button = event.button
        data = getattr(button, "data", None)

        if not data:
            return
        
        url = data["url"]
        title = data["title"]
        duration = data["duration"]
        channel = data["channel"]

        self.player.set_media(url, title, duration)
        await asyncio.sleep(0.05)
        self.update_playback_control(title, channel, duration)
    
    def update_playback_control(self, title, channel, duration):
        try:
            self.notify(f"Playing: {title}")
            threading.Thread(target=self.player.play, daemon=True).start()
            
            for container in self.MediaControl.children[:2]:
                clear_container(container)
            self.MediaControl.children[0].mount(
                Marquee(f"{title} - by {channel}", speed=0.3)
            )
            self.MediaControl.children[1].mount(
                PlaybackControl(self.player, duration)
            )
        except Exception as e:
            self.notify(e)


    async def on_input_submitted(self, event: Input.Submitted) -> None:
        self.search_query = event.value.strip()

        results_container = self.query_one("#results", VerticalScroll)
        clear_container(results_container)

        if not self.search_query:
            results_container.mount(Static("Please enter a search term."))
            return

        # Display "loading"
        loading_widget = Static("Searching YouTube…")
        results_container.mount(loading_widget)

        # Run yt_dlp search on a separate thread
        entries = await asyncio.to_thread(
            search_youtube,
            self.search_query
        )

        # Clear "Searching…" message
        clear_container(results_container)

        if not entries:
            results_container.mount(Static("No results found."))
            return

        # Display each result
        for item in entries:
            title = item["title"]
            url = f"https://www.youtube.com/watch?v={item['id']}"
            idx = item["id"]
            view = item["view_count"]
            channel = item["channel"]
            duration = item["duration"]

            if len(title.strip()) < 20:
                title = title.strip() + ' '*(20-len(title.strip()))

            btn = MarqueeButton(
                label=normalize_text(title),
                name=normalize_text(title.strip()),
                id=f"vid_{idx}",
                classes="links"
            )
            btn.data = {
                "url": url,
                "title": title,
                "duration": duration,
                "view": view,
                "channel": channel,
            }

            results_container.mount(btn)

            results_container.mount(
                Static(
                    f"[grey]{format_seconds(round(duration))} - {format_count(view)} views by {channel}[/grey]",
                    classes="descs",
                    expand=False
                )
            )
    
    def action_pause_resume(self):
        try:
            self.player.pause_resume()
        except Exception as e:
            self.notify(e)
    
    def action_skip_10s(self):
        try:
            self.player.seek_relative(10)
        except Exception as e:
            print(e)
    
    def action_rewind_10s(self):
        try:
            self.player.seek_relative(-10)
        except Exception as e:
            print(e)
    
    async def action_volume_up(self):
        try:
            self.player.volume_up(5)
            await asyncio.sleep(0.1)
            clear_container(self.MediaControl.children[2])
            self.MediaControl.children[2].mount(
                Static(f"Volume: {self.player.get_volume()}"),
            )
        except Exception as e:
            print(e)

    async def action_volume_down(self):
        try:
            self.player.volume_down()
            await asyncio.sleep(0.1)
            clear_container(self.MediaControl.children[2])
            self.MediaControl.children[2].mount(
                Static(f"Volume: {self.player.get_volume()}"),
            )
        except Exception as e:
            print(e)
    
    def action_toggle_sidebar(self) -> None:
        self.query_one(Sidebar).toggle_class("-hidden")


if __name__ == "__main__":
    app = YTSearchApp()
    app.run()

from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Static, Button
from textual.app import ComposeResult
from textual.reactive import reactive


class PlaybackControl(Container):
    """A container that displays timing and playback speed controls."""

    CSS = """
        Button.inline-btn {
            width: 0.5;
            height: 0.5;
        }
        #left_pc_section {
            width:1fr;
            margin: 0;
            padding: 0;
        }
        #right_pc_section {
            width:3fr;
            margin: 0;
            padding: 0;
        }
    """

    current_time = reactive(0.0)
    total_duration = reactive(0.0)

    def __init__(self, vlc_player, total_duration=0, **kwargs):
        super().__init__(**kwargs)
        self.vlc = vlc_player
        self.total_duration = total_duration

    # -------------------------------------------------------------
    # Compose UI
    # -------------------------------------------------------------
    def compose(self) -> ComposeResult:
        with Horizontal():
            with Vertical(id="left_pc_section"):
                yield Static("00:00 / 00:00", id="timestamp_label")
    # -------------------------------------------------------------
    # On mount: start a timer like the Marquee widget
    # -------------------------------------------------------------
    def on_mount(self) -> None:
        # 0.1 sec interval to sync with VLC time
        self.set_interval(0.05, self.update_timestamp)

        for btn in self.query(Button):
            btn.styles.margin = (0, 1)

    # -------------------------------------------------------------
    # Interval callback – update timestamp from VLCPlayer
    # -------------------------------------------------------------
    def update_timestamp(self) -> None:
        """
        Called automatically every 0.1 second.
        Reads the VLCPlayer timestamp and updates the UI.
        """
        if hasattr(self.vlc, "last_second"):
            # current time from VLCPlayer
            self.current_time = self.vlc.last_second

            # update the visual label
            label = self.query_one("#timestamp_label", Static)
            label.update(
                f"{self.format_time(self.current_time)} / {self.format_time(self.total_duration)}"
            )

    # -------------------------------------------------------------
    # Utility for formatting
    # -------------------------------------------------------------
    @staticmethod
    def format_time(seconds: float) -> str:
        if seconds <= 0:
            return f"--:--:--"
        seconds = int(seconds)
        h = seconds // 3600
        m = (seconds % 3600) // 60
        s = seconds % 60
        return f"{h:02d}:{m:02d}:{s:02d}"

    # -------------------------------------------------------------
    # Button handlers
    # -------------------------------------------------------------
    def on_button_pressed(self, event: Button.Pressed) -> None:
        # match event.button.id:
        #     case "speed_050":
        #         self.vlc.player.set_rate(0.5)
        #     case "speed_100":
        #         self.vlc.player.set_rate(1.0)
        #     case "speed_200":
        #         self.vlc.player.set_rate(2.0)
        pass
from textual.widgets import Button
from textual.containers import Container
from Marquee import Marquee

class MarqueeButton(Button):

    def __init__(self, label: str, **kwargs):
        super().__init__("", **kwargs)
        self.marquee = Marquee(label, 0.5)
    
    def compose(self):
        yield self.marquee

from textual.widgets import Static
from textual.reactive import reactive

class Marquee(Static):

    offset = reactive(0)

    def __init__(self, text: str, speed: float = 0.03):
        super().__init__(text, expand=True)
        self.full_text = text
        self.speed = speed

    def on_mount(self):
        # Update every N seconds
        self.full_text = self.full_text[0:self.size.width] if self.size.width else self.full_text

    def scroll(self):
        # If too wide, scroll it
        width = self.size.width or 0
        text = self.full_text

        if len(text) <= width:
            self.update(text)
            return
        
        # Create wrap-around scrolling effect
        gap_size = 8
        start = self.offset % (len(text)+gap_size)
        visible = (text + " "*(gap_size) + text)[start:start+width-2] # -2 is for button's padding
        self.update(visible)

        self.offset += 1
from textual.containers import Container
from textual.widgets import Button

from utils import get_entry_of_title, normalize_text
from MarqueeButton import MarqueeButton

import asyncio


class Sidebar(Container):

    def compose(self):
        self.playlist_container = Container()
        yield self.playlist_container

    async def on_mount(self):
        self.titles = [
            "【黙想用】湖畔のピアノ｜さざなみと鳥の声に包まれて｜環境音BGM（3時間）",
            "異世界ケルト音楽/Celtic Music】「ヘルメスの音楽会-God Hermes‘s classical concert」-ギリシャの神の演奏を子猫と聞きながら黄昏れる美しい夜の時間",
        ]
        asyncio.create_task(self.load_urls(self.titles))
    
    async def get_entry_async(self, url: str):
        return await asyncio.to_thread(get_entry_of_title, url)

    async def get_all_entries(self, urls: list[str]):
        tasks = [asyncio.create_task(self.get_entry_async(url)) for url in urls]
        return await asyncio.gather(*tasks)

    async def load_urls(self, links:list[str]):
        entries = await self.get_all_entries(links)
        for entry in entries:

            print("got it")

            title = entry["title"]
            idx = entry["id"]
            url = url = f"https://www.youtube.com/watch?v={entry['id']}"
            duration = entry["duration"]
            channel = entry["channel"]

            btn = MarqueeButton(
                label=normalize_text(title),
                name=normalize_text(title.strip()),
                id=f"vid_{idx}",
                classes="playlist_links"
            )
            btn.data = {
                "url": url,
                "title": title,
                "duration": duration,
                "channel": channel,
            }

            self.playlist_container.mount(btn)
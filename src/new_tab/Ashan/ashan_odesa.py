# Одеса Auchan (Одеса) Одеса  


import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from .AshanParser import AshanAddrParser

class AshanOdesaParser(AshanAddrParser):
    async def parsing_one(self, page, url):
        return await self.ashan_parsing_one(page, url, "Одеса", "Одеса", "Одеса. Старомиколаївська дорога 101А")

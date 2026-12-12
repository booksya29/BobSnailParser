# Львів Auchan (Львів) https://auchan.zakaz.ua/uk/ Львів  


import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from .AshanParser import AshanAddrParser

class AshanLvivParser(AshanAddrParser):
    async def parsing_one(self, page, url):
        a = await self.ashan_parsing_one(page, url, "Львів", "Львів")
        print(a)
        return a
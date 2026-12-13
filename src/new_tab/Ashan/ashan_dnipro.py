#Дніпро Auchan (Дніпро) Дніпро  

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from .AshanParser import AshanAddrParser

class AshanDniproParser(AshanAddrParser):
    async def parsing_one(self, page, url):
        return await self.ashan_parsing_one(page, url, "Дніпро", "Дніпро", "Дніпро. Нижньодніпровська, 17")


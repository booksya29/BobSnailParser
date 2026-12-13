#Київ Auchan (Бандери) Почайна

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from .AshanParser import AshanAddrParser


class AshanBenderuParser(AshanAddrParser):
    async def parsing_one(self, page, url):
        a = await self.ashan_parsing_one(page, url, "Київ", "Почайна", "Київ. Степана Бандери 15А")
        return a


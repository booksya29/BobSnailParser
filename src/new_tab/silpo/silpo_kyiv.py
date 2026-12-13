import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from .SilpoParser import SilpoAddrParser


class SilpoKyivParser(SilpoAddrParser):
    async def parsing_one(self, page, url):
        return await self.parsing_template_one(page, url, "Київ", "Берестейський, 94", "Київ, Берестейский 94/1")

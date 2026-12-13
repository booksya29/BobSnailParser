import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from .AtbParser import AtbAddrParser


class AtbKyivParser(AtbAddrParser):
    async def parsing_one(self, page, url):
        return await self.parsing_template_one(page, url, "Київ", "Рудницького, 14", "Київ. Рудницького, 14")


import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from .AtbParser import AtbAddrParser



class AtbDniproZoryanaParser(AtbAddrParser):
    async def parsing_one(self, page, url):
        return await self.parsing_template_one(page, url, "Дніпро", "Зоряний", "Дніпро. Зоряний 3")

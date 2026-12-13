 
from .MetroParser import MetroAddrParser

class MetroKharkivParser(MetroAddrParser):
    async def parsing_one(self, page, url):
        return await self.parsing_template_one(page, url, "Харків", "Харків. Гагаріна 187/1")


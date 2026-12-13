from .MetroParser import MetroAddrParser

class MetroDniproParser(MetroAddrParser):
    async def parsing_one(self, page, url):
        return await self.parsing_template_one(page, url, "Дніпро", "Дніпро. Запорізьке шосе 63")
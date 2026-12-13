from .MetroParser import MetroAddrParser

class MetroOdesaParser(MetroAddrParser):
    async def parsing_one(self, page, url):
        return await self.parsing_template_one(page, url, "Одеса", "Одеса. Аеропортівська, 29")
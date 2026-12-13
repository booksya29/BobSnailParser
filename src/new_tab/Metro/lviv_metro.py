from .MetroParser import MetroAddrParser

class MetroLvivParser(MetroAddrParser):
    async def parsing_one(self, page, url):
        return await self.parsing_template_one(page, url, "Львів", "Львів. Дж. Вашингтона 8")

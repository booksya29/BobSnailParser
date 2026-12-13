from .SilpoParser import SilpoAddrParser


class SilpoLvivParser(SilpoAddrParser):
    async def parsing_one(self, page, url):
        return await self.parsing_template_one(page, url, 'Львів', "Кульпарківська, 226", "Львів. Кульпарівська 226а")

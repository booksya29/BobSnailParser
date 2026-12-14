from .FozzyParser import FozzyAddrPaser

class FozzyDniproParser(FozzyAddrPaser):
    async def parsing_one(self, page, url):
        return await self.parsing_template_one(page, url, "Дніпро", "Дніпро. Маршала Малиновського 2")       

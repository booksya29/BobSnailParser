from .VarusParser import VarusAddrParser

class VarusDniproParser(VarusAddrParser):
    async def parsing_one(self, page, url):
        return await self.parsing_template_one(page, url, "Дніпро", "Панікахи, 15", "Дніпро. Панікахі 15")

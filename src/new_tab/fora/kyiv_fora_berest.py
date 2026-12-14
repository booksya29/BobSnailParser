from .ForaParser import ForaAddrParser

class ForaKyivParser(ForaAddrParser):
    async def parsing_one(self, page, url):
        return await self.parsing_template_one(page, url, "Берестейський", "Київ. Берестейський 60")

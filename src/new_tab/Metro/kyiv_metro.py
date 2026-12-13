from .MetroParser import MetroAddrParser

class MetroKyivParser(MetroAddrParser):
    async def parsing_one(self, page, url):
        return await self.parsing_template_one(page, url, "Київ", "Київ. Григоренка 43")

from .VarusParser import VarusAddrParser

class VarusKyivParser(VarusAddrParser):
    async def parsing_one(self, page, url):
        return await self.parsing_template_one(page, url, "Київ", "Малишка, 3", "Київ. Малишка 3")

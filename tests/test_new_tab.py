from patchright.async_api import async_playwright
import pytest
from src import AshanBenderuParser, AshanDniproParser, AshanLvivParser, AshanOdesaParser, AtbDniproZoryanaParser, AtbKyivParser, SilpoDniproParser, SilpoKyivParser, SilpoLvivParser
from src import MetroDniproParser, MetroKharkivParser, MetroOdesaParser, MetroLvivParser, MetroKyivParser, FozzyDniproParser, FozzyKyivParser, VarusDniproParser, VarusKyivParser
from src import ForaKyivParser, NovusKyivParser
from src import OneRow

from pathlib import Path

context_path = Path(__file__).parent.absolute() / "context_for_test.json"

addr_dict = {
    '1':'вул. Григоровича-Барського, 1',
    '2':"вул. Лук'яненка Левка, буд. 21/2-прим.(гр.пр.)102,1",
    '3':"просп. Оболонський, 52 а"
    }

async def parser_template(parser_cls, url, is_id:bool = True):
    async with async_playwright() as pw:
        try:
            bw = await pw.chromium.launch(headless=False)        
            storage = context_path if context_path.exists() else None
            context = await bw.new_context(storage_state=storage)
            page = await context.new_page()
            parser = parser_cls()
            received_data = await parser.parsing_one(page, url)
            result:OneRow = OneRow.model_validate(received_data)
            assert result.name != '-' and result.price != "-"
            if is_id:
                assert result.id
        finally:
            await context.storage_state(path = context_path)


class TestAshan():
    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (AshanBenderuParser, "https://auchan.zakaz.ua/uk/products/tsukerka-bob-sneil-60g-ukrayina--04820219345411/")
    ])
    async def test_ashan_bendere(parser_cls, url):
        await parser_template(parser_cls, url)


    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (AshanDniproParser, "https://auchan.zakaz.ua/uk/products/tsukerka-bob-sneil-60g-ukrayina--04820219345411/")
    ])
    async def test_ashan_dnipro(parser_cls, url):
        await parser_template(parser_cls, url)
    
    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (AshanLvivParser, "https://auchan.zakaz.ua/uk/products/ukrayina--04820219344254/")
    ])
    async def test_ashan_lviv(parser_cls, url):
        await parser_template(parser_cls, url)


    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (AshanOdesaParser, "https://auchan.zakaz.ua/uk/products/ukrayina--04820219344254/")
    ])
    async def test_ashan_odesa(parser_cls, url):
        await parser_template(parser_cls, url)



class TestAtb():
    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (AtbDniproZoryanaParser, "https://www.atbmarket.com/product/krabovi-palicki-05-kg-svoa-linia-oholodzeni-petilen-akvafrost")
    ])
    async def test_atb_dnipro(parser_cls, url):
        await parser_template(parser_cls, url)

    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (AtbKyivParser, "https://www.atbmarket.com/product/krabovi-palicki-05-kg-svoa-linia-oholodzeni-petilen-akvafrost")
    ])
    async def test_atb_kyiv(parser_cls, url):
        await parser_template(parser_cls, url)



class TestSilpo():
    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (SilpoDniproParser, "https://silpo.ua/product/piure-gerber-iabluko-morkva-garbuz-931700")
    ])
    async def test_silpo_dnipro(parser_cls, url):
        await parser_template(parser_cls, url)
    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (SilpoKyivParser, "https://silpo.ua/product/piure-gerber-iabluko-morkva-garbuz-931700")
    ])
    async def test_silpo_kyiv(parser_cls, url):
        await parser_template(parser_cls, url)
    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (SilpoLvivParser, "https://silpo.ua/product/piure-gerber-iabluko-morkva-garbuz-931700")
    ])
    async def test_silpo_lviv(parser_cls, url):
        await parser_template(parser_cls, url)

class TestMetro():
    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (MetroDniproParser, "https://metro.zakaz.ua/uk/products/m-iaso-nasha-riaba--metro28968100000000/")
    ])
    async def test_metro_dnipro(parser_cls, url):
        await parser_template(parser_cls, url)

    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (MetroKharkivParser, "https://metro.zakaz.ua/uk/products/m-iaso-nasha-riaba--metro28968100000000/")
    ])
    async def test_metro_kharkiv(parser_cls, url):
        await parser_template(parser_cls, url)

    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (MetroKyivParser, "https://metro.zakaz.ua/uk/products/m-iaso-nasha-riaba--metro28968100000000/")
    ])
    async def test_metro_kyiv(parser_cls, url):
        await parser_template(parser_cls, url)

    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (MetroLvivParser, "https://metro.zakaz.ua/uk/products/file-nasha-riaba--metro28967500000000/")
    ])
    async def test_metro_lviv(parser_cls, url):
        await parser_template(parser_cls, url)

    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (MetroOdesaParser, "https://metro.zakaz.ua/uk/products/m-iaso-nasha-riaba--metro28968100000000/")
    ])
    async def test_metro_odesa(parser_cls, url):
        await parser_template(parser_cls, url)


class TestFozzy():
    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (FozzyDniproParser, "https://fozzyshop.ua/kvas/923493-kvas-kvas-taras-khlibnyi-z-b.html")
    ])
    async def test_fozzy_dnipro(parser_cls, url):
        await parser_template(parser_cls, url)


    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (FozzyKyivParser, "https://fozzyshop.ua/kvas/923493-kvas-kvas-taras-khlibnyi-z-b.html")
    ])
    async def test_fozzy_kyiv(parser_cls, url):
        await parser_template(parser_cls, url)




class TestVarus():
    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (VarusDniproParser, "https://varus.ua/morozivo-holdi-mango-3d-65-g")
    ])
    async def test_varus_dnipro(parser_cls, url):
        await parser_template(parser_cls, url)



    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (VarusKyivParser, "https://varus.ua/morozivo-holdi-mango-3d-65-g")
    ])
    async def test_varus_kyiv(parser_cls, url):
        await parser_template(parser_cls, url)


class TestFora():
    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (ForaKyivParser, "https://fora.ua/product/voda-mineralna-borjomi-sylnogazovana-sklo-1008")
    ])
    async def test_fora_kyiv(parser_cls, url):
        await parser_template(parser_cls, url)


class TestNovus():
    @staticmethod
    @pytest.mark.asyncio
    @pytest.mark.parametrize("parser_cls, url", [
        (NovusKyivParser, "https://novus.zakaz.ua/uk/products/maslo-bilotserkivske-180g-ukrayina--04820019493565/")
    ])
    async def test_novus_kyiv(parser_cls, url):
        await parser_template(parser_cls, url)
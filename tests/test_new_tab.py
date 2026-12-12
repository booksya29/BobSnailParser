from patchright.async_api import async_playwright
import pytest
from src import AshanBenderuParser, AshanDniproParser, AshanLvivParser, AshanOdesaParser
from src import OneRow

async def parser_template(parser_cls, url, is_id:bool = True):
    async with async_playwright() as pw:
        bw = await pw.chromium.launch(headless=False)        
        page = await bw.new_page()
        parser = parser_cls()
        received_data = await parser.parsing_one(page, url)
        result:OneRow = OneRow.model_validate(received_data)
        assert result.name != '-' and result.price != "-"
        if is_id:
            assert result.id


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

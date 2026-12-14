import pytest

from patchright.async_api import async_playwright
from src import OneRow, AshanParser, ProductParser, AtbParser, ForaParser, FozzyParser, MetroParser, NovusParser, SilpoParser, TavriaParser, VarusParser


async def parsing_product_template(template_class, correct_data:OneRow, *args, is_id:bool = 1):
    async with async_playwright() as pw:
            bw = await pw.chromium.launch(headless=False)
            page = await bw.new_page()
            parser:ProductParser = template_class()
            data = await parser.parsing_one(page, correct_data.url)
            data:OneRow = OneRow.model_validate(data)
            assert data.name != "-" and data.price != "-" 
            if is_id:
                assert data.id != "-"



@pytest.mark.parametrize("correct_data",[
    OneRow(url="https://auchan.ua/ua/smuzi-pasterizovannye-bob-snail-ananas-grusha-jabloko-120-g-1152885/"),
    ])
@pytest.mark.asyncio
async def test_ashan_one(correct_data):
      await parsing_product_template(AshanParser, correct_data)


@pytest.mark.parametrize("correct_data",[
    OneRow(url="https://www.atbmarket.com/product/cukerki-v-sokoladi-30-g-bob-snail-naturalni-ablucno-polunicni-ablucno-malinovi-kup&&&1"),
    ])
@pytest.mark.asyncio
async def test_atb_one(correct_data):
      await parsing_product_template(AtbParser, correct_data)


@pytest.mark.parametrize("correct_data",[
    OneRow(url="https://fora.ua/product/voda-mineralna-borjomi-sylnogazovana-sklo-1008"),
    ])
@pytest.mark.asyncio
async def test_fora_one(correct_data):
      await parsing_product_template(ForaParser, correct_data)


@pytest.mark.parametrize("correct_data",[
    OneRow(url="https://fozzyshop.ua/avtokhimiya/879248-polirol-d-paneli-pryl-turtlewax-freshshine-novavt.html"),
    ])
@pytest.mark.asyncio
async def test_fozzy_one(correct_data):
      await parsing_product_template(FozzyParser, correct_data)


@pytest.mark.parametrize("correct_data",[
    OneRow(url="https://shop.metro.ua/shop/pv/BTY-X382554/0032/0021/Bob-Snail-%D0%9F%D1%8E%D1%80%D0%B5-%D0%91%D0%B0%D0%BD%D0%B0%D0%BD-%D1%87%D0%BE%D1%80%D0%BD%D0%B0-%D1%81%D0%BC%D0%BE%D1%80%D0%BE%D0%B4%D0%B8%D0%BD%D0%B0-%D1%84%D1%80%D1%83%D0%BA%D1%82%D0%BE%D0%B2%D0%BE-%D1%8F%D0%B3%D1%96%D0%B4%D0%BD%D0%B5-120%D0%B3"),
    ])
@pytest.mark.asyncio
async def test_metro_one(correct_data):
      await parsing_product_template(MetroParser, correct_data)



@pytest.mark.parametrize("correct_data",[
    OneRow(url="https://novus.zakaz.ua/uk/products/tsukerka-bob-sneil-60g--04820219340584/"),
    ])
@pytest.mark.asyncio
async def test_novus_one(correct_data):
      await parsing_product_template(NovusParser, correct_data)


@pytest.mark.parametrize("correct_data",[
    OneRow(url="https://silpo.ua/product/piure-gerber-iabluko-morkva-garbuz-931700"),
    ])
@pytest.mark.asyncio
async def test_silpo_one(correct_data):
      await parsing_product_template(SilpoParser, correct_data, is_id=False)



@pytest.mark.parametrize("correct_data",[
    OneRow(url="https://www.tavriav.ua/p/%D1%86%D1%83%D0%BA%D0%B5%D1%80%D0%BA%D0%B8-%D1%80%D0%B0%D0%B2%D0%BB%D0%B8%D0%BA-%D0%B1%D0%BE%D0%B1-%D1%8F%D0%B1%D0%BB%D1%83%D0%BA%D0%BE-30-%D0%B3-1574881"),
    ])
@pytest.mark.asyncio
async def test_tavria_one(correct_data):
      await parsing_product_template(TavriaParser, correct_data, is_id=False)




@pytest.mark.parametrize("correct_data",[
    OneRow(url="https://varus.ua/morozivo-holdi-mango-3d-65-g"),
    ])
@pytest.mark.asyncio
async def test_varus_one(correct_data):
      await parsing_product_template(VarusParser, correct_data, is_id=False)

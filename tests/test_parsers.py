import pytest

from patchright.async_api import async_playwright
from src import OneRow, AshanParser, ProductParser, AtbParser, ForaParser, FozzyParser


async def parsing_product_template(template_class, correct_data:OneRow):
    async with async_playwright() as pw:
            bw = await pw.chromium.launch(headless=False)
            page = await bw.new_page()
            parser:ProductParser = template_class()
            data = await parser.parsing_one(page, correct_data.url)
            data:OneRow = OneRow.model_validate(data)
            assert data.id != "-" and data.price != "-" and data.name != "-"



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


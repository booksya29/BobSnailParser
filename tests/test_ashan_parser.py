import pytest

from patchright.async_api import async_playwright
from src import AshanParser, OneRow


@pytest.mark.asyncio
async def test_parsing_one():

    async with async_playwright() as pw:
        bw = await pw.chromium.launch(headless=False)
        page = await bw.new_page()
        parser = AshanParser()
        data = await parser.parsing_one(page, url = "https://auchan.ua/ua/smuzi-pasterizovannye-bob-snail-ananas-grusha-jabloko-120-g-1152885/")
        data = OneRow.model_validate(data)
        correct_data = OneRow(name="Смузі Bob Snail Ананас-Груша-Яблуко пастеризовані 120 г (4820219343653)",
                              price = "50.90",
                              id = "849199")
        assert data == correct_data
        
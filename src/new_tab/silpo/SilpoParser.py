import asyncio
import re

from patchright.async_api import Page, TimeoutError
from src.MainParser import ProductParser
from src.excel_add import add_to_excel_new
from src.json_manager import read_json


class SilpoAddrParser(ProductParser):
    async def check_in_stock(self, page: Page) -> bool:
        soldout_count = await page.locator('div[class="container"]').locator('output[data-autotestid="page-add-to-basket-soldout"]').count()
        if soldout_count != 0:
            return False
        return True

    async def select_addr(self, page:Page, city:str, addr:str):
        await page.wait_for_load_state("load")
        if await self.check_addr(page, city, addr):
            return True
        try:
            await asyncio.sleep(1.5)
            await page.locator('silpo-shell-delivery-button[class*="header__delivery"]').click(timeout=2000)
            await page.wait_for_selector('shop-silpo-basket-select-address-desktop[data-autotestid="new-select-address-modal"]')
            await page.locator('shop-silpo-basket-select-address-desktop[data-autotestid="new-select-address-modal"]').get_by_label(text="Самовивіз").click(timeout=2000)
            await page.get_by_label("Очистити").first.click(timeout=2000)
            if await page.locator('div[class="search-suggestions-scroll"]').count() != 1:
                try:
                    await page.locator('div[data-autotestid="search-city"]').click(timeout=2000)
                except TimeoutError as e:
                    print(e)
                    pass
            await page.get_by_text(city).click()
            if await page.locator('div[class="search-suggestions-scroll"]').count() != 0:
                print(f"Помилка при натисканні міста з назвою {city}")
                return False
            await page.locator('div[data-autotestid="search-branch"]').click(timeout=2000)
            if await page.locator('div[class="search-suggestions-scroll"]').count() != 1:
                print("Помилка при натисканні блока вибору супермаркета")
                return False
            await page.get_by_text(addr).click()
            await page.get_by_text("Підтвердити").click(timeout=2000)
        except Exception as e:
            print(e)

    async def check_addr(self, page:Page, city, addr):
        try:
            await asyncio.sleep(2)
            selector_text_content = 0
            selector_text_content = await page.locator('silpo-shell-delivery-button[class*="header__delivery"]').text_content(timeout=2999)
            print(f"Current addr: {selector_text_content}")
        except:
            print(f"Current addr: {selector_text_content}")
            return False
        if city in selector_text_content and addr in selector_text_content:
            return True
        else:
            return False

    
    async def parsing_template_one(self, page, url, city, addr, fulladr):
        for _ in range(3):
            try:
                await page.goto(url, wait_until='domcontentloaded', timeout=30000)
                await page.wait_for_selector('h1', timeout=15000)
                break
            except TimeoutError:
                print(f"Can't load {url}")
            except Exception as e:
                print(f"Error navigating to {url}: {e}")
            await asyncio.sleep(3)
        else:
            return
        await self.select_addr(page, city, addr)
        # 1. Hydrate Title (up to 6s)
        product_name = '-'
        for _ in range(30):
            try:
                h1 = await page.locator('h1').first.text_content(timeout=500)
                if h1 and h1.strip() and len(h1.strip()) > 3:
                    product_name = h1.strip()
                    break
            except Exception:
                pass
            await asyncio.sleep(0.2)

        in_stock = await self.check_in_stock(page)
        if not in_stock:
            print(f"[Сільпо] Товар відсутній в наявності: {url} - пропуск.")
            return

        if product_name == '-':
            try:
                t = await page.title()
                if t:
                    product_name = re.split(r' - | \| | купити', t)[0].strip()
            except Exception:
                product_name = '-'

        container = page.locator('div[class*="product-page__content"], div.product-page, main').first
        price_wrap = container.locator('div.prices-row, div[class*="product-page__price"], div.product-price').first

        actual_price = '-'
        old_price = '-'
        block_price = page.locator('div[class="prices-row"]')
        await page.wait_for_selector('div[class="prices-row"]', state='attached')
        try:
            actual_price = await block_price.locator('span[data-autotestid="product-main-price"]').text_content(timeout=2500)
        except TimeoutError:
            actual_price = '-'

        try: 
            old_price = await block_price.locator('del[data-autotestid="product-price-old"]').text_content(timeout=2500)
        except TimeoutError:
            old_price = '-'

        if old_price == '-':
            price = actual_price
            sale_price = '-'
        else:
            price = old_price
            sale_price = actual_price

        producer = '-'
        try:
            producer_block = page.locator('div[class="mat-expansion-panel-body"]')
            producer = await producer_block.locator('div[class="attributes-list_block"]', has_text='Торгова марка').locator('a').text_content(timeout=2500)
        except TimeoutError:
            producer = '-'


        data = {
            'shop': 'Сільпо',
            'name': product_name,
            'price': self.clean_p(price),
            'sale_price': self.clean_p(sale_price),
            'producer': self.clean_prod(producer),
            'url': page.url,
            'Адреса': fulladr
        }
        await add_to_excel_new(data)
        return (data)

    async def silpo_parsing_all(self, page: Page, on_progress=None):
        data = await read_json('dnipro_silpo_novokrumskiy.json')
        if not data:
            if on_progress:
                on_progress(100)
            return
        total = len(data)
        for i, item in enumerate(data, start=1):
            try:
                await self.parsing_template_one(page, item)
            except Exception as e:
                print(f"Error parsing Silpo item {item}: {e}")
            if on_progress:
                on_progress(int((i / total) * 100))
            await asyncio.sleep(1)

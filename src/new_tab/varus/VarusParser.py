import asyncio
import re

from patchright.async_api import Page

from src.MainParser import ProductParser
from src.excel_add import add_to_excel_new
from src.json_manager import read_json
from patchright.async_api import TimeoutError


class SelectAddrException(Exception):
    pass
class VarusAddrParser(ProductParser):
    async def select_addr(self, page:Page, city, addr):
        try:
            await page.locator('div[class*="swl__wrap"]').first.click(timeout=3000)

            await page.locator('button[class*="shipping-mode-selector-v2__item shipping-mode-selector-v2__item--pickup"]', has_text='Самовивіз').click()
            await page.locator('div[class="shipping-autocomplete-v2 shipping-pickup-v2__city"]').click()
            await asyncio.sleep(1)
            await page.locator('li[class="m-input-autocomplete__autocomplete-item"]', has_text=city).click()
            # await page.get_by_role("button", name=city).click()
            await page.locator('div[class="shipping-pickup-v2"]').locator('div[class="shipping-autocomplete-v2 shipping-pickup-v2__shop"]').nth(0).click()
            await asyncio.sleep(1)
            await page.get_by_role("button", name=addr).click()
            await page.locator('button[data-transaction-name="Shipping - Save"]').click()
        except TimeoutError as e:
            print(e)
            raise SelectAddrException(f"Не вдалося вибрати потрібну адресу в методі select_addr, {e}") 

    async def parsing_template_one(self, page: Page, url: str, city, addr, fulladr):
        for _ in range(3):
            try:
                await page.goto(url, wait_until='domcontentloaded', timeout=30000)
                await page.wait_for_selector('h1[class="sf-heading__title"]', timeout=15000)
                break
            except TimeoutError:
                print(f"Can't load {url}")
            except Exception as e:
                print(f"Error navigating to {url}: {e}")
            await asyncio.sleep(3)
        else:
            return
        reload_btn = page.locator('#reload-button')
        if await reload_btn.count() > 0:
            try:
                await reload_btn.click(timeout=3000)
                await page.wait_for_load_state('domcontentloaded', timeout=15000)
                await asyncio.sleep(1)
            except Exception as e:
                pass
        await page.wait_for_load_state('load')
        await self.select_addr(page, city, addr)
        await page.wait_for_load_state('load')
        product_name = '-'
        for _ in range(30):
            try:
                h1 = await page.locator('h1, div.product__header').first.text_content(timeout=500)
                if h1 and h1.strip() and len(h1.strip()) > 3 and 'varus.ua' not in h1.lower():
                    product_name = h1.strip()
                    break
            except Exception:
                pass
            await asyncio.sleep(0.2)

        in_stock = await self.check_in_stock(page)
        if not in_stock:
            print(f"[Варус] Товар відсутній в наявності: {url} - пропуск.")
            return

        if product_name == '-':
            try:
                t = await page.title()
                if t and 'varus.ua' not in t.lower():
                    product_name = re.split(r' - | \| | купити', t)[0].strip()
            except Exception:
                product_name = '-'

        old_price = '-'
        actual_price = '-'
        block_price = page.locator('div[class="price"]').first
        print('Чекаю на selector')
        await page.wait_for_selector('div[class="price"], button[class="sf-button sf-button--outline btn-not-available"]', state='attached')
        print('Дочекався')
        try:
            old_price = await block_price.locator('del[class="sf-price__old"]').text_content(timeout=1000)
        except TimeoutError:
            old_price = '-'

        try:
            regular_price = await block_price.locator('span[class*="sf-price__regular"]').text_content(timeout=1000)
        except TimeoutError as e:
            print(e)
            regular_price = '-'

        try:
            actual_price = await block_price.locator('ins[class*="sf-price__special"]').text_content(timeout=1000)    
        except TimeoutError:
            actual_price = '-'


        if old_price == '-':
            price = regular_price
            sale_price = '-'
        else:
            price = old_price
            sale_price = actual_price
        producer = '-'
        try:
            raw_producer = await page.locator('div[class*="characteristics"], div', has_text=re.compile(r'Бренд|Торгова марка|Виробник', re.I)).first.locator('div').nth(1).text_content(timeout=1000)
            producer = raw_producer.strip() if raw_producer else '-'
        except Exception:
            producer = '-'

        try:
            id_not_sep = await page.locator('div[class="articul"]').text_content()
            id = id_not_sep.split(':')[1].strip()
        except TimeoutError:
            id = '-'
        data = {
            'shop': 'Varus',
            'name': product_name,
            'price': self.clean_p(price),
            'sale_price': self.clean_p(sale_price),
            'producer': self.clean_prod(producer),
            'url': page.url,
            'id':id,
            'Адреса': fulladr
        }
        await add_to_excel_new(data)
        return (data)

    async def varus_parsing_all(self, page: Page, on_progress=None):
        data = await read_json('dnipro_varus_panikahi.json')
        if not data:
            if on_progress:
                on_progress(100)
            return
        total = len(data)
        for i, item in enumerate(data, start=1):
            try:
                await self.parsing_template_one(page, item)
            except Exception as e:
                print(f"Error parsing Varus item {item}: {e}")
            if on_progress:
                on_progress(int((i / total) * 100))
            await asyncio.sleep(1)

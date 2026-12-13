import re

from src.MainParser import ProductParser
import asyncio

from src.excel_add import add_to_excel_new
from src.json_manager import read_json

class AtbAddrParser(ProductParser):
    async def select_addr(self, page, city, addr):
        await asyncio.sleep(1)
        addr_name = await page.locator('button[class*="delivery-info__button"]').nth(0).text_content(timeout=2000)
        if 'Дніпро' in addr_name:
            return True
        await page.locator('div[class="top-header__store"]').nth(0).click(timeout=3000)
        await page.locator('span[class="city-modal__delivery-name"]', has_text='Самовивіз').click(timeout=3000)
        await page.locator('span[class*="select2-selection"][role="combobox"]').first.click(timeout=3000)
        await asyncio.sleep(1)
        await page.locator('li[class*="select2-results__option"]', has_text=city).first.click(timeout=3000)
        await page.locator('span[class="select2-selection select2-selection--single"]').nth(1).click(timeout=3000)
        await asyncio.sleep(1)
        await page.locator('li[class*="select2-results__option"]', has_text=addr).click(timeout=3000)
        await page.locator('button[class*="city-modal__submit"]').click(timeout=3000)
    
    def addr_split(self, url:str):
        url_list = url.split('&&&')
        return url_list[0], url_list[1]

    async def parsing_template_one(self, page, url: str, city, addr):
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
            print(f"[АТБ] Товар відсутній в наявності: {url} - пропуск.")
            return

        if product_name == '-':
            try:
                t = await page.title()
                if t:
                    product_name = re.split(r' - | \| | купити', t)[0].strip()
            except Exception:
                product_name = '-'

        actual_price = '-'
        old_price = '-'
        await page.wait_for_selector('h1[class="page-title product-page__title"]', state='attached')
        block_price = page.locator('div[class="product-about__buy-row"]').first
        try:
            old_price = await block_price.locator('data[class="product-price__bottom"]').text_content(timeout=1000)
        except TimeoutError:
            old_price = '-'
        try:
            actual_price = await block_price.locator('data[class="product-price__top"]').text_content(timeout=1000)
        except TimeoutError:
            actual_price = '-'
        if old_price == '-':
            price = actual_price
            sale_price = '-'
        else:
            price = old_price
            sale_price = actual_price


        producer = '-'
        try:
            raw_prod = await page.locator('div[class*="product-characteristics__item"]', has_text=re.compile(r'Торгова марка|Бренд|Виробник', re.I)).first.locator('div[class*="value"], span').first.text_content(timeout=1000)
            producer = raw_prod.strip() if raw_prod else '-'
        except Exception:
            producer = '-'
        try:
            id_not_sep = await page.locator('span[class="custom-tag__text"]').first.text_content()
            id = (id_not_sep.split(':'))[1]
        except TimeoutError:
            id = '-'
        data_row = {
            'shop': 'АТБ',
            'name': product_name,
            'price': self.clean_p(price),
            'sale_price': self.clean_p(sale_price),
            'producer': self.clean_prod(producer),
            'url': page.url,
            'id':id.strip(),
            'Адреса': 'Дніпро. Зоряний 3'
        }
        await add_to_excel_new(data_row)
        return (data_row)



    async def atb_all_parsing(self, page, on_progress=None):
        url_list = await read_json('dnipro_atb_zoryanuy.json')
        if not url_list:
            if on_progress:
                on_progress(100)
            return
        total = len(url_list)
        for i, url in enumerate(url_list, start=1):
            try:
                await self.parsing_one(page, url)
            except Exception as e:
                print(f"Error parsing ATB item {url}: {e}")
            if on_progress:
                on_progress(int((i / total) * 100))
            await asyncio.sleep(1)
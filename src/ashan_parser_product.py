import asyncio
import re
from .excel_add import add_to_excel
from .json_manager import read_json
from patchright.async_api import Page, TimeoutError, async_playwright
from .MainParser import ProductParser


class AshanParser(ProductParser):
    def __init__(self):
        super().__init__()


    async def check_in_stock(self, page: Page) -> bool:
        try:
            status = await page.locator('div[class*="product__status"]').text_content(timeout=2500)
            print(status)
            if status.strip() == 'Немає в наявності':
                return False
            else: 
                return True
        except Exception as e:
            print(e)
            return False


    async def parsing_one(self, page: Page, url: str):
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
            print(f"[Ашан] Товар відсутній в наявності: {url} - пропуск.")
            return

        if product_name == '-':
            try:
                t = await page.title()
                if t:
                    product_name = re.split(r' - | \| | купити', t)[0].strip()
            except Exception:
                product_name = '-'

        container = page.locator('div[class*="ProductPage_productPage"], main').first
        price_wrap = container.locator('div[class*="ProductPagePrice_priceWrapper"], div[class*="ProductPage_price"], div[class*="product_product__price"]').first
        
        old_price = '-'
        actual_price = '-'
        try:
            old_price = await page.locator('div[class*="_price_old"]').text_content(timeout=5000)
        except TimeoutError:
            old_price = '-'
        try:
            actual_price = await page.locator('div[class*="_price_actual"]').text_content(timeout=5000)
        except TimeoutError:
            actual_price = '-'
        if old_price == '-':
            sale_price = '-'
            price = actual_price
        else:
            sale_price = actual_price
            price = old_price
        producer = '-'
        try:
            producer_el = container.locator('table[class*="productDetails_features__table"] tr', has_text=re.compile(r'Бренд|Торгова марка|Виробник', re.I)).first
            producer_text = await producer_el.text_content(timeout=1000)
            if producer_text and ":" in producer_text:
                producer = producer_text.split(":", 1)[1].strip()
            else:
                producer = producer_text.strip() if producer_text else '-'
        except Exception:
            producer = '-'  
        id =  '-'
        try:
            id_not_sep = await page.locator('span[class*="product__artikul"]').first.text_content(timeout=1500)
            id = id_not_sep.split(':')[1].strip()
        except TimeoutError:
            pass
        data = {
            'shop': 'Ашан',
            'name': product_name,
            'price': self.clean_p(price),
            'sale_price': self.clean_p(sale_price),
            'producer': self.clean_prod(producer),
            'url': page.url,
            'id':id
        }
        await add_to_excel(data)
        return data

    async def parsing_all(self,page: Page, on_progress=None):
        data = await read_json('ashan.json')
        if not data:
            if on_progress:
                on_progress(100)
            return
        total = len(data)
        for i, item in enumerate(data, start=1):
            try:
                await self.ashan_parsing_one(page, item)
            except Exception as e:
                print(f"Error parsing Ashan item {item}: {e}")
            if on_progress:
                on_progress(int((i / total) * 100))
            await asyncio.sleep(1)
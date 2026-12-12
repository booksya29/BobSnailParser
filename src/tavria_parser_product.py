import asyncio
import re
from patchright.async_api import async_playwright, Page, TimeoutError
from .excel_add import add_to_excel
from .json_manager import read_json
from .MainParser import ProductParser


class TavriaParser(ProductParser):

    async def check_in_stock(self, page: Page) -> bool:
        try:
            res = await page.evaluate('''() => {
                const text = (document.querySelector('div[class*="product-detail"], div.product-page, main')?.innerText || '').toLowerCase();
                const markers = [
                    'немає в наявності',
                    'немає на складі',
                    'товар закінчився',
                    'цей товар закінчився',
                    'закінчився',
                    'повідомити про наявність',
                    'повідомити, коли з’явиться',
                    'повідомити коли з’явиться',
                    'тимчасово відсутній'
                ];
                for (const m of markers) {
                    if (text.includes(m)) return false;
                }
                const outEl = document.querySelector('[data-marker*="Out of Stock"], [data-marker*="outOfStock"], .out-of-stock, [class*="not-available"]');
                if (outEl) return false;
                return true;
            }''')
            return bool(res)
        except Exception:
            return True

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
            print(f"[Таврія] Товар відсутній в наявності: {url} - пропуск.")
            return

        if product_name == '-':
            try:
                t = await page.title()
                if t:
                    product_name = re.split(r' - | \| | купити', t)[0].strip()
            except Exception:
                product_name = '-'

        container = page.locator('div[class*="product-detail"], div.product-page, main').first
        actions_price = container.locator('div[class*="cart__actions__price"], div[class*="actions__price"]').first

        price = '-'
        sale_price = '-'
        try:
            old_el = actions_price.locator('p.prod-crossed-out__price__old:not([class*="before"]), p[class="prod-crossed-out__price__old"]')
            base_el = actions_price.locator('p.base__price')
            has_old = await old_el.count() > 0
            old_price = await old_el.first.text_content(timeout=1000) if has_old else '-'
            base_price = await base_el.first.text_content(timeout=1000) if await base_el.count() > 0 else '-'
            if has_old and old_price != '-':
                price = old_price
                sale_price = base_price
            else:
                price = base_price
                sale_price = '-'
        except Exception:
            price = '-'
            sale_price = '-'

        producer = '-'
        try:
            producer_el = container.locator('table tr, div[class*="feature"]', has_text=re.compile(r'Бренд|Торгова марка|Виробник', re.I)).first
            raw_producer = await producer_el.text_content(timeout=1000)
            if raw_producer and (":" in raw_producer or "\n" in raw_producer):
                parts = re.split(r'[:\n]+', raw_producer)
                producer = parts[-1].strip() if len(parts) > 1 else raw_producer.strip()
            else:
                producer = raw_producer.strip() if raw_producer else '-'
        except Exception:
            producer = '-'
        try:
            id = (await page.locator('span[class="sku__info"]').text_content()).strip()
        except:
            id = '-'
        data = {
            'shop': 'Таврія',
            'name': product_name,
            'price': self.clean_p(price),
            'sale_price': self.clean_p(sale_price),
            'producer': self.clean_prod(producer),
            'url': page.url,
            'id':id
        }
        await add_to_excel(data)
        return (data)

    async def parsing_all(self, page: Page, on_progress=None):
        data = await read_json('tavria.json')
        if not data:
            if on_progress:
                on_progress(100)
            return
        total = len(data)
        for i, item in enumerate(data, start=1):
            try:
                await self.parsing_one(page, item)
            except Exception as e:
                print(f"Error parsing Tavria item {item}: {e}")
            if on_progress:
                on_progress(int((i / total) * 100))
            await asyncio.sleep(1)


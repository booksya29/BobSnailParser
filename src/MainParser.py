import re

class ProductParser:
    def clean_p(self, v):
        """
        Очищає ціну від зайвих символів
        """
        if not v or v == '-' or v == 0 or v == '0':
            return '-'
        s = re.sub(r'\s+', '', str(v).replace('\xa0', ' '))
        m = re.search(r'\d+[\.,]\d{2}|\d+', s)
        return m.group(0).replace(',', '.') if m else str(v).strip()

    def clean_prod(self, v):
        if not v or v == '-' or v == 'NULL':
            return '-'
        cleaned = re.sub(r'^(Бренд|ТМ|Виробник|Торгова марка)\s*:?\s*', '', str(v), flags=re.I).strip()
        return cleaned if len(cleaned) <= 40 else '-'

    async def check_in_stock(self):
        """
        Перевіряє чи є товар в наявності
        """
        pass

    async def parsing_one(self ):
        """
        Паристь один продукт
        """
    async def parsing_all(self ):
        """
        Парсить всі продукти з конфіга
        """
    async def check_in_stock(self, page) -> bool:
        try:
            res = await page.evaluate('''() => {
                const titleTop = document.querySelector('h1')?.getBoundingClientRect().top ?? 0;
                const isProductArea = el => {
                    const r = el.getBoundingClientRect();
                    return r.width > 0 && r.height > 0 && r.top >= titleTop - 100 && r.top <= titleTop + 1200;
                };
                const text = Array.from(document.querySelectorAll(
                    'button, [role="alert"], [class*="stock"], [class*="available"]'
                )).filter(isProductArea).map(el => el.innerText || '').join(' ').toLowerCase();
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
                const outEl = Array.from(document.querySelectorAll(
                    '[data-marker*="Out of Stock"], [data-marker*="outOfStock"], .out-of-stock, [class*="not-available"]'
                )).find(isProductArea);
                if (outEl) return false;
                return true;
            }''')
            return bool(res)
        except Exception:
            return True
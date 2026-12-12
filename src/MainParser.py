import re

class ProductParser:
    def clean_p(v):
        """
        Очищає ціну від зайвих символів
        """
        if not v or v == '-' or v == 0 or v == '0':
            return '-'
        s = re.sub(r'\s+', '', str(v).replace('\xa0', ' '))
        m = re.search(r'\d+[\.,]\d{2}|\d+', s)
        return m.group(0).replace(',', '.') if m else str(v).strip()

    def clean_prod(v):
        if not v or v == '-' or v == 'NULL':
            return '-'
        cleaned = re.sub(r'^(Бренд|ТМ|Виробник|Торгова марка)\s*:?\s*', '', str(v), flags=re.I).strip()
        return cleaned if len(cleaned) <= 40 else '-'

    async def check_in_stock():
        """
        Перевіряє чи є товар в наявності
        """
        pass
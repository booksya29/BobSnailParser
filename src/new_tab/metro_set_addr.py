from patchright.async_api import async_playwright, Page
import asyncio

async def check_addr(page:Page) -> bool:
    try:
        await page.wait_for_selector('div[data-marker="Responsive_tablet_desktop"]')
        await asyncio.sleep(1)
        addr_name = (await page.locator('div[data-marker="Responsive_tablet_desktop"]').first.text_content()).strip()
        print(addr_name)
        if "Київ" in addr_name:
            return True
        else:
            set_b = await set_addr(page)
            return set_b
    except TimeoutError as e:
        print('check_addr -- ', e)
        return False
async def set_addr(page:Page) -> bool:
    try:
        await page.locator('span[class*="AddressButton"]').first.click() # Вибір адреси
        await page.locator('li[data-marker="Pickup"]').first.click() # Кнопка самовивозу
        await page.locator('div[class="SelectStyled__single-value css-r447wv-singleValue"]').nth(0).click() # nth 0 - населений пункт, nth 1 - місце видачі
        await page.locator('div[id*="react-select-"]', has_text='Київ').click() # Адреса в списку
        await page.locator('div[class="SelectStyled__single-value css-r447wv-singleValue"]').nth(1).click() # nth 0 - населений пункт, nth 1 - місце видачі
        await page.locator('div[id*="react-select-"]', has_text='Позняки').click() # Адреса в списку
        await page.locator('span[class*="Button__text"]', has_text='покуп').click() # Перейти до покупок
        await page.wait_for_load_state(state="domcontentloaded")
        return True
    except TimeoutError as e:
        print("set_addr -- ",e)
        return False


async def test():
    async with async_playwright() as pw:
        bw = await pw.chromium.launch(headless= False)
        page = await bw.new_page()
        await page.goto("https://shop.metro.ua/shop/pv/BTY-X342441/0032/0021/Bob-Snail-%D0%9D%D0%B0%D0%B1%D1%96%D1%80-%D0%A6%D1%83%D0%BA%D0%B5%D1%80%D0%BA%D0%B8-%D1%84%D1%80%D1%83%D0%BA%D1%82-%D0%AF%D0%B1%D0%BB%D1%83%D0%BA%D0%BE-%D0%B3%D1%80%D1%83%D1%88%D0%B0-20%D0%B3+%D1%96%D0%B3%D1%80%D0%B0%D1%88%D0%BA%D0%B0-1%D1%88%D1%82")
        await check_addr(page)
        await page.pause()
if __name__ == "__main__":
    asyncio.run(test())
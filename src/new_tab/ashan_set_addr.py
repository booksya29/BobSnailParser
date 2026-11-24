from patchright.async_api import async_playwright, Page
import asyncio


async def check_addr(page:Page, city:str, addr:str) -> bool:
    try:
        await page.wait_for_selector('div[data-marker="Responsive_tablet_desktop"]')
        await asyncio.sleep(1)
        addr_name = (await page.locator('div[data-marker="Responsive_tablet_desktop"]').first.text_content()).strip()
        print(addr_name)
        if city in addr_name:
            return True
        else:
            set_b = await set_addr(page, city, addr)
            return set_b
    except TimeoutError as e:
        print('check_addr -- ', e)
        return False
async def set_addr(page:Page, city:str, addr:str) -> bool:
    try:
        await page.locator('span[class*="AddressButton"]').first.click() # Вибір адреси
        await page.locator('li[data-marker="Pickup"]').first.click() # Кнопка самовивозу
        await page.locator('div[class="SelectStyled__single-value css-r447wv-singleValue"]').nth(0).click() # nth 0 - населений пункт, nth 1 - місце видачі
        await page.locator('div[id*="react-select-"]', has_text=city).click() # Адреса в списку
        await page.locator('div[class="SelectStyled__single-value css-r447wv-singleValue"]').nth(1).click()
        await page.locator('div[id*="react-select-"]', has_text=addr).click() # Адреса в списку
        await page.locator('span[class*="Button__text"]', has_text='покуп').click() # Перейти до покупок
        
        await page.wait_for_load_state(state="domcontentloaded")
        return True
    except TimeoutError as e:
        print("set_addr -- ",e)
        return False

async def test():
    async with async_playwright() as pw:
        bw = await pw.chromium.launch(headless=False)
        page = await bw.new_page()
        await page.goto("https://auchan.zakaz.ua/uk/products/krupa-kozhen-den-1000g--04823090116996/")
        await check_addr(page, 'Київ', "Почайна")
        await page.pause()

if __name__ == "__main__":
    asyncio.run(test())
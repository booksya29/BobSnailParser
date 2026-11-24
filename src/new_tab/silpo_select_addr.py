from patchright.async_api import async_playwright, Page
import asyncio
async def select_addr(page:Page, city:str, addr:str):
    await page.wait_for_load_state("load")
    if await check_addr(page, city, addr):
        return True
    try:
        await asyncio.sleep(1.5)
        await page.locator('div[class*="header__delivery"]').click(timeout=2000)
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

async def check_addr(page:Page, city, addr):
    try:
        await asyncio.sleep(2)
        selector_text_content = 0
        selector_text_content = await page.locator('div[class*="header__delivery"]').text_content(timeout=2999)
        print(f"Current addr: {selector_text_content}")
    except:
        print(f"Current addr: {selector_text_content}")
        return False
    if city in selector_text_content and addr in selector_text_content:
        return True
    else:
        return False

async def main():
    async with async_playwright() as pw:
        bw = await pw.chromium.launch(headless=False)
        page = await bw.new_page()
        await page.goto("https://silpo.ua/product/piure-gerber-iabluko-morkva-garbuz-931700")
        await select_addr(page, "Дніпро", "Новокримська")
if __name__ == "__main__":
    asyncio.run(main())





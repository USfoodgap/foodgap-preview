import asyncio,sys,json
from playwright.async_api import async_playwright
B=sys.argv[1] if len(sys.argv)>1 else "http://localhost:8765/foodgap-preview"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--headless=new","--no-sandbox","--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        pg=await b.new_page(viewport={"width":1280,"height":900})
        errs=[]; pg.on("pageerror",lambda e: errs.append(str(e)))
        await pg.goto(B+"/"); await pg.wait_for_load_state("networkidle")
        await pg.wait_for_timeout(2500)
        print("canvas:", await pg.locator("#map canvas").count(), "| m-areas:", await pg.locator("#m-areas").inner_text())
        await pg.screenshot(path="screens/home-desktop-splash.png")
        await pg.click("#enter-btn"); await pg.wait_for_timeout(1500)
        await pg.screenshot(path="screens/home-desktop.png")
        # real mouse clicks on the map until a county panel opens
        opened=None
        for x,y in [(640,520),(600,560),(700,600),(560,600),(760,560),(520,520),(820,620),(480,640)]:
            await pg.mouse.click(x,y); await pg.wait_for_timeout(1200)
            if await pg.locator("#fg-full-link").count():
                opened=(x,y,await pg.locator("#panel-title").inner_text(),await pg.locator("#fg-full-link").get_attribute("href"),await pg.locator("#fg-full-link").inner_text()); break
        print("mouse-click panel:",opened)
        await pg.screenshot(path="screens/home-desktop-county-click.png")
        if opened:
            href=opened[3]; await pg.click("#fg-full-link"); await pg.wait_for_load_state("load")
            print("followed ->", pg.url, "|", await pg.title())
        # deep links
        for q in ["?region=48113","?state=Texas"]:
            await pg.goto(B+"/"+q); await pg.wait_for_load_state("networkidle"); await pg.wait_for_timeout(2000)
            l=pg.locator("#fg-full-link")
            print(q, "->", await l.count() and await l.get_attribute("href"))
            if q=="?region=48113": await pg.screenshot(path="screens/home-desktop-dallas-panel.png")
        print("page errors:", errs)
        m=await b.new_page(viewport={"width":390,"height":844},device_scale_factor=2,is_mobile=True,has_touch=True)
        await m.goto(B+"/?region=48113"); await m.wait_for_load_state("networkidle"); await m.wait_for_timeout(2500)
        await m.screenshot(path="screens/home-mobile.png")
        await m.goto(B+"/"); await m.wait_for_load_state("networkidle"); await m.wait_for_timeout(1500)
        await m.screenshot(path="screens/home-mobile-splash.png")
        try:
            await m.click("#enter-btn"); await m.wait_for_timeout(1200)
        except Exception as e: print("mobile enter:",e)
        await m.screenshot(path="screens/home-mobile-map.png")
        await m.evaluate("document.getElementById('explore').scrollIntoView()"); await m.wait_for_timeout(500)
        await m.screenshot(path="screens/home-mobile-below.png")
        await pg.goto(B+"/"); await pg.wait_for_load_state("networkidle"); await pg.click("#enter-btn")
        await pg.evaluate("document.getElementById('explore').scrollIntoView()"); await pg.wait_for_timeout(400)
        await pg.screenshot(path="screens/home-desktop-below.png", full_page=False)
        await b.close()
asyncio.run(main())

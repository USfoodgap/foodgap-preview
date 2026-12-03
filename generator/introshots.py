import asyncio, json
from playwright.async_api import async_playwright

B = "http://localhost:8765/foodgap-preview"
CHROME = "/usr/bin/google-chrome"
ARGS = ["--headless=new", "--no-sandbox", "--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]

async def measure(pg, label):
    info = await pg.evaluate("""() => {
      const intro = document.getElementById('intro');
      const modal = document.getElementById('modal');
      const legend = document.querySelector('.legend');
      const map = document.getElementById('map');
      const canvas = map && map.querySelector('canvas');
      const r = (el) => el ? (() => { const b = el.getBoundingClientRect(); return {x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height),vis:!!(b.width&&b.height)}; })() : null;
      const areas = document.getElementById('m-areas');
      const style = modal ? getComputedStyle(modal) : null;
      return {
        vw: window.innerWidth, vh: window.innerHeight,
        intro: r(intro), introCollapsed: intro && intro.classList.contains('collapsed'),
        introText: intro ? intro.innerText.slice(0, 240) : '',
        modalOpen: modal && modal.classList.contains('open'),
        modalDisplay: style && style.display,
        legend: r(legend),
        map: r(map), canvas: !!(canvas && canvas.width),
        areas: areas && areas.textContent,
        enter: !!document.querySelector('#enter-btn') && document.getElementById('enter-btn').offsetParent !== null && document.getElementById('modal').classList.contains('open'),
        tools: r(document.querySelector('.mobile-tools')),
      };
    }""")
    print(label, json.dumps(info, indent=2))
    return info

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=ARGS)

        # 1440x900
        pg = await b.new_page(viewport={"width": 1440, "height": 900})
        pg.on("pageerror", lambda e: print("ERR1440", e))
        await pg.goto(B + "/", wait_until="networkidle")
        await pg.wait_for_timeout(3500)
        await measure(pg, "1440-load")
        await pg.screenshot(path="screens/home-1440x900.png")
        # ensure no enter-to-dismiss needed; map should already show
        # click a county on the right side of the map (away from intro)
        opened = None
        for x, y in [(900, 480), (850, 520), (1000, 500), (800, 450)]:
            await pg.mouse.click(x, y)
            await pg.wait_for_timeout(1200)
            if await pg.locator("#fg-full-link").count():
                opened = (x, y, await pg.locator("#panel-title").inner_text(), await pg.locator("#fg-full-link").get_attribute("href"))
                break
        print("1440 click", opened)
        await pg.screenshot(path="screens/home-1440x900-panel.png")
        await pg.close()

        # 1280x800
        pg = await b.new_page(viewport={"width": 1280, "height": 800})
        await pg.goto(B + "/", wait_until="networkidle")
        await pg.wait_for_timeout(3500)
        await measure(pg, "1280-load")
        await pg.screenshot(path="screens/home-1280x800.png")
        await pg.close()

        # mobile 390x844
        m = await b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        await m.goto(B + "/", wait_until="networkidle")
        await m.wait_for_timeout(3500)
        await measure(m, "mobile-load")
        await m.screenshot(path="screens/home-390x844.png")
        # expand intro
        if await m.locator("#intro.collapsed").count():
            await m.click("#intro-toggle")
            await m.wait_for_timeout(800)
            await measure(m, "mobile-expanded")
            await m.screenshot(path="screens/home-390x844-expanded.png")
        await m.close()

        await b.close()

asyncio.run(main())

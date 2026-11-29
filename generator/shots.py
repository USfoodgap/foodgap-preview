import asyncio
from playwright.async_api import async_playwright
B="http://localhost:8765/foodgap-preview"
P=[("home","/"),("state-texas","/states/texas/"),("county-dallas-tx","/counties/tx/dallas-county/"),("story-75210","/stories/75210/"),("faq","/faq/")]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--headless=new","--no-sandbox"])
        for vw,tag in [((1280,900),"desktop"),((390,844),"mobile")]:
            pg=await b.new_page(viewport={"width":vw[0],"height":vw[1]},device_scale_factor=1 if tag=="desktop" else 2)
            for n,u in P:
                if tag=="mobile" and n=="faq": continue
                await pg.goto(B+u); await pg.wait_for_load_state("networkidle")
                await pg.screenshot(path=f"screens/{n}-{tag}.png",full_page=(tag=="desktop"))
        await b.close()
asyncio.run(main())

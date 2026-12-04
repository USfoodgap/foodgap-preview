import asyncio, json, sys
from playwright.async_api import async_playwright

B="http://localhost:8765/foodgap-preview"
CHROME="/usr/bin/google-chrome"
ARGS=["--headless=new","--no-sandbox","--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]
OUT="screens"

JS = """() => {
  const r=el=>{if(!el)return null; const b=el.getBoundingClientRect(); return {x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height),bottom:Math.round(b.bottom),right:Math.round(b.right)};};
  const map=document.getElementById('map');
  const corners={wa:[-124.73,49.0],ca:[-124.4,40.5],me:[-66.98,47.46],fl:[-80.03,25.4],tx:[-93.5,29.7],seattle:[-122.3,47.6]};
  const proj={};
  if(window.__fgMap && map){
    const mr=map.getBoundingClientRect();
    for(const [k,ll] of Object.entries(corners)){
      const p=window.__fgMap.project(ll);
      proj[k]={x:Math.round(mr.left+p.x), y:Math.round(mr.top+p.y)};
    }
  }
  const cam = window.__fgMap ? {zoom:+window.__fgMap.getZoom().toFixed(3), center:window.__fgMap.getCenter()} : null;
  return {
    vw:innerWidth, vh:innerHeight,
    mast:r(document.getElementById('mast')),
    kstat:r(document.getElementById('kstat')),
    right:r(document.getElementById('right-col')),
    intro:r(document.getElementById('intro')),
    legend:r(document.querySelector('.legend')),
    filters:r(document.getElementById('filters')),
    actions:r(document.getElementById('header-actions')),
    search:r(document.querySelector('.search')),
    areas:(document.getElementById('stat-areas')||{}).textContent,
    peopleFull:(document.querySelector('#stat-people .n-full')||{}).textContent,
    peopleTitle:(document.getElementById('stat-people')||{}).title,
    aboutOpen: document.getElementById('intro')?.classList.contains('open'),
    modalOpen: document.getElementById('modal')?.classList.contains('open'),
    canvas: !!document.querySelector('#map canvas'),
    cam, proj
  };
}"""

async def shot(b, w, h, name, expand=False):
    kw={"viewport":{"width":w,"height":h}}
    if w<=500: kw.update(device_scale_factor=2, is_mobile=True, has_touch=True)
    pg=await b.new_page(**kw)
    pg.on("pageerror", lambda e: print("ERR", e, file=sys.stderr))
    await pg.add_init_script("try{localStorage.removeItem('fg-about-open');localStorage.removeItem('fg-intro-collapsed');}catch(e){}")
    await pg.goto(B+"/", wait_until="load")
    await pg.wait_for_selector("#map canvas", timeout=15000)
    await pg.wait_for_timeout(3500)
    if expand:
        await pg.evaluate("""() => {
          const tog=document.getElementById('intro-toggle');
          if(tog) tog.click();
        }""")
        await pg.wait_for_timeout(800)
    info=await pg.evaluate(JS)
    print(name, json.dumps(info))
    await pg.screenshot(path=f"{OUT}/{name}")
    await pg.close()
    return info

async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME, args=ARGS)
        sizes=[((1024,768),"home-1024x768.png"),((1280,800),"home-1280x800.png"),((1440,900),"home-1440x900.png"),((390,844),"home-390x844.png")]
        for (w,h), name in sizes:
            await shot(b,w,h,name)
        await shot(b,1280,800,"home-1280x800-about.png", expand=True)
        await b.close()
asyncio.run(run())

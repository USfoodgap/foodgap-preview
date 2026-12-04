import asyncio, json, sys
from playwright.async_api import async_playwright

B="http://localhost:8765/foodgap-preview"
CHROME="/usr/bin/google-chrome"
ARGS=["--headless=new","--no-sandbox","--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]
OUT="screens"

JS = """() => {
  const r=el=>{if(!el)return null; const b=el.getBoundingClientRect(); return {x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height),bottom:Math.round(b.bottom),right:Math.round(b.right)};};
  const map=document.getElementById('map');
  const corners={wa:[-124.73,49.0],me:[-66.98,47.46],fl:[-80.03,25.4],tx:[-97.5,26.0],seattle:[-122.3,47.6]};
  const proj={};
  if(window.__fgMap && map){
    const mr=map.getBoundingClientRect();
    for(const [k,ll] of Object.entries(corners)){
      const p=window.__fgMap.project(ll);
      proj[k]={x:Math.round(mr.left+p.x), y:Math.round(mr.top+p.y)};
    }
  }
  const col=document.getElementById('right-col');
  const cr=col?col.getBoundingClientRect():null;
  const me=proj.me, gap=(me&&cr)?Math.round(me.x-cr.left):null; // negative = under panel
  const cam = window.__fgMap ? {zoom:+window.__fgMap.getZoom().toFixed(3), center:window.__fgMap.getCenter()} : null;
  return {
    vw:innerWidth, vh:innerHeight,
    mast:r(document.getElementById('mast')),
    right:r(col),
    credit:r(document.getElementById('map-credit')),
    legend:r(document.querySelector('.legend')),
    areas:(document.getElementById('stat-areas')||{}).textContent,
    canvas: !!document.querySelector('#map canvas'),
    cam, proj, meGapToPanel: gap
  };
}"""

async def shot(b, w, h, name):
    kw={"viewport":{"width":w,"height":h}}
    if w<=500: kw.update(device_scale_factor=2, is_mobile=True, has_touch=True)
    pg=await b.new_page(**kw)
    pg.on("pageerror", lambda e: print("ERR", e, file=sys.stderr))
    await pg.add_init_script("try{localStorage.clear();}catch(e){}")
    await pg.goto(B+"/", wait_until="load")
    await pg.wait_for_selector("#map canvas", timeout=15000)
    await pg.wait_for_function("""() => {
      const m=window.__fgMap; if(!m) return false;
      const z=m.getZoom();
      return z>1.2 && Math.abs(z-3)>0.15;
    }""", timeout=20000)
    await pg.wait_for_timeout(800)
    info=await pg.evaluate(JS)
    print(name, json.dumps(info))
    await pg.screenshot(path=f"{OUT}/{name}")
    await pg.close()
    return info

async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME, args=ARGS)
        sizes=[
            ((975,480),"home-975x480.png"),
            ((1024,768),"home-1024x768.png"),
            ((1280,800),"home-1280x800.png"),
            ((1440,900),"home-1440x900.png"),
            ((1728,1000),"home-1728x1000.png"),
            ((390,844),"home-390x844.png"),
        ]
        for (w,h), name in sizes:
            await shot(b,w,h,name)
        await b.close()
asyncio.run(run())

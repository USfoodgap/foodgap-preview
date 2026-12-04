import asyncio, json
from playwright.async_api import async_playwright

B="http://localhost:8765/foodgap-preview"
CHROME="/usr/bin/google-chrome"
ARGS=["--headless=new","--no-sandbox","--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]

# Approximate CONUS corners in lon/lat for projecting via map if exposed
JS = """() => {
  const intro=document.getElementById('intro');
  const legend=document.querySelector('.legend');
  const filters=document.getElementById('filters');
  const map=document.getElementById('map');
  const r=el=>{if(!el)return null; const b=el.getBoundingClientRect(); return {x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height)};};
  const corners={
    wa:[-124.73,49.0],
    ca:[-124.4,40.5],
    lajolla:[-117.3,32.7],
    fl:[-80.03,25.4],
    me:[-66.98,47.46],
    tx:[-93.5,29.7]
  };
  const proj={};
  if(window.maplibregl){
    // find the map instance is not on window; use canvas transform by querying any map from events — skip
  }
  // Try to read from a hook if we add one
  if(window.__fgMap){
    for(const [k,ll] of Object.entries(corners)){
      const p=window.__fgMap.project(ll);
      const mr=map.getBoundingClientRect();
      proj[k]={x:Math.round(mr.left+p.x), y:Math.round(mr.top+p.y)};
    }
  }
  return {
    vw:innerWidth, vh:innerHeight,
    intro:r(intro), legend:r(legend), filters:r(filters),
    areas:(document.getElementById('m-areas')||{}).textContent,
    modalOpen: document.getElementById('modal')?.classList.contains('open'),
    canvas: !!document.querySelector('#map canvas'),
    proj
  };
}"""

async def run():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME, args=ARGS)
        sizes=[((1024,768),"home-1024x768.png"),((1280,800),"home-1280x800.png"),((1440,900),"home-1440x900.png"),((390,844),"home-390x844.png")]
        for (w,h), name in sizes:
            kw={"viewport":{"width":w,"height":h}}
            if w<=500: kw.update(device_scale_factor=2, is_mobile=True, has_touch=True)
            pg=await b.new_page(**kw)
            pg.on("pageerror", lambda e: print("ERR", e))
            await pg.add_init_script("window.__fgHook=true;")
            # patch: after load, expose map — we'll inject after goto by evaluating if possible
            await pg.goto(B+"/", wait_until="networkidle")
            await pg.wait_for_timeout(3500)
            # try to attach map from MapLibre's internal — not available. We'll add hook in source if needed.
            # Fallback: scan canvases only.
            info=await pg.evaluate(JS)
            print(name, json.dumps(info))
            await pg.screenshot(path="screens/"+name)
            await pg.close()
        await b.close()
asyncio.run(run())

#!/usr/bin/env python3
"""Render src/og/og-card.html to src/data/og-card.jpg (1200x630) in Chrome with Figtree; assert the headline sits inside the panel with >=48px margins."""
import asyncio, json, sys
from pathlib import Path
from playwright.async_api import async_playwright
HERE=Path(__file__).resolve().parent
async def main():
    async with async_playwright() as pw:
        br=await pw.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--allow-file-access-from-files"])
        pg=await br.new_page(viewport={"width":1200,"height":630},device_scale_factor=1)
        await pg.goto((HERE/"og-card.html").as_uri()); await pg.evaluate("document.fonts.ready")
        await pg.wait_for_timeout(300)
        m=await pg.evaluate("""()=>{const h=document.getElementById('h'),p=document.querySelector('.panel');
          const r=document.createRange(); r.selectNodeContents(h); const rs=[...r.getClientRects()];
          const pr=p.getBoundingClientRect();
          return {font:getComputedStyle(h).fontFamily, figtreeLoaded:document.fonts.check('600 54px Figtree'),
            lines:new Set(rs.map(x=>Math.round(x.top))).size, textLeft:Math.min(...rs.map(x=>x.left)), textRight:Math.max(...rs.map(x=>x.right)),
            textTop:Math.min(...rs.map(x=>x.top)), textBottom:Math.max(...rs.map(x=>x.bottom)), panelRight:pr.right, panelBottom:pr.bottom}}""")
        m["marginLeft"]=m["textLeft"]; m["marginRight"]=m["panelRight"]-m["textRight"]
        print(json.dumps(m,indent=1))
        assert m["figtreeLoaded"], "Figtree not loaded"
        assert m["marginLeft"]>=48 and m["marginRight"]>=48, "headline margin < 48px"
        out=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/"data"/"og-card.jpg"
        png=out.with_suffix(".png")
        await pg.screenshot(path=str(png),clip={"x":0,"y":0,"width":1200,"height":630})
        from PIL import Image
        Image.open(png).convert("RGB").save(out,quality=88,optimize=True,progressive=True)
        Path(str(out)+".metrics.json").write_text(json.dumps(m,indent=1))
        await br.close()
asyncio.run(main())

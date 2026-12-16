# Loads the page, opens a precomputed animation and saves the GIF the page's Download GIF button makes
import asyncio, sys
sys.path.insert(0,'/tmp'); import shot
from playwright.async_api import async_playwright
anim, out = sys.argv[1], sys.argv[2]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width':1280,'height':900}, accept_downloads=True)
        msgs=[]; pg.on('pageerror', lambda e: msgs.append('PAGEERROR '+str(e)))
        async def route(r):
            u=r.request.url
            if 'd3.min.js' in u: await r.fulfill(path='/tmp/d3pkg/node_modules/d3/dist/d3.min.js', content_type='text/javascript')
            elif 'katex' in u: await r.fulfill(body='', content_type='text/plain')
            else: await r.continue_()
        await pg.route('**/*', route)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.click(f'#animbar button[data-a="{anim}"]'); await pg.wait_for_selector('#gifBtn', timeout=30000)
        print(await pg.evaluate("document.getElementById('scrub').max"), await pg.evaluate("document.querySelector('[data-p=checks]').innerText"))
        await (await pg.query_selector('section.pair')).screenshot(path=out.replace('.gif','_page.png'))
        async with pg.expect_download(timeout=300000) as dl:
            await pg.click('#gifBtn')
        d = await dl.value; await d.save_as(out)
        print('\n'.join(msgs)); await b.close()
asyncio.run(main())

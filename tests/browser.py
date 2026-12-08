"""Browser regression suite; isolated loopback HTTP server and configurable engine."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=ROOT/'dist'))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
engine=os.environ.get('BROWSER','chromium')
try:
    with sync_playwright() as p:
        opts={}
        if engine=='chromium' and os.environ.get('CHROMIUM_PATH'):opts['executable_path']=os.environ['CHROMIUM_PATH']
        browser=getattr(p,engine).launch(**opts)
        errors=[]
        context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');page=context.new_page()
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.goto(base+'/index.html');page.locator('[data-filter="Design"]').click()
        assert page.locator('[data-story]:visible').count()==1
        assert page.locator('[data-status]').text_content()=='1 story'
        page.locator('[data-search]').fill('not present')
        assert page.locator('[data-empty]').is_visible()
        page.locator('[data-search]').fill('');page.locator('[data-filter="All"]').click()
        assert page.locator('[data-story]:visible').count()==6
        page.locator('[data-story]:visible h3 a').first.click();assert '/stories/' in page.url
        assert page.locator('main h1').is_visible()
        page.goto(base+'/categories/architecture.html');assert page.locator('[data-story]').count()==2
        page.goto(base+'/embeds/blog-grid.html?category=Travel');assert page.locator('[data-story]:visible').count()==1
        assert page.locator('[data-story]:visible h3 a').get_attribute('target')=='_blank'
        page.goto(base+'/embeds/footer.html');assert page.locator('footer a').count()>5
        for width in (320,390,768,1440):
            page.set_viewport_size({'width':width,'height':900});page.goto(base+'/index.html');page.locator('footer').scroll_into_view_if_needed();assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),f'Horizontal overflow at {width}'
        assert not errors,errors
        # Test the actual responsive pages, including embeds and narrow landscape.
        routes = sorted(path.relative_to(ROOT/'dist').as_posix() for path in (ROOT/'dist').rglob('*.html'))
        for width,height in ((320,568),(360,800),(390,844),(430,932),(540,720),(600,960),(768,1024),(844,390)):
            page.set_viewport_size({'width':width,'height':height})
            for route in routes:
                page.goto(base+'/'+route)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), f'Overflow: {route} at {width}x{height}'
            page.goto(base+'/index.html')
            toggle=page.locator('.nav-toggle')
            nav=page.locator('#primary-nav')
            if width<=760:
                assert toggle.is_visible() and not nav.is_visible()
                toggle.click();assert nav.is_visible() and toggle.get_attribute('aria-expanded')=='true'
                assert nav.locator('a').first.bounding_box()['height']>=44
                page.keyboard.press('Escape');assert not nav.is_visible() and toggle.evaluate('el => el === document.activeElement')
                assert page.locator('[data-filter="All"]').bounding_box()['height']>=44
                assert page.locator('[data-search]').bounding_box()['height']>=44
                page.locator('[data-filter="Design"]').click();assert page.locator('[data-story]:visible').count()==1
                page.locator('[data-search]').fill('no matching story xyz');assert page.locator('[data-empty]').is_visible()
            else:
                assert not toggle.is_visible() and nav.is_visible()
        page.set_viewport_size({'width':1440,'height':900});page.goto(base+'/index.html')
        # Scroll entrances: prepared off-screen, animated only on entry, one-time.
        assert page.locator('.frame-pending, .frame-reveal').count()==0
        motion=browser.new_context(viewport={'width':1440,'height':600},reduced_motion='no-preference')
        animated=motion.new_page()
        animated.on('pageerror',lambda error:errors.append(str(error)))
        animated.goto(base+'/index.html')
        last=animated.locator('[data-story]').last
        assert last.evaluate('el => el.getBoundingClientRect().top >= innerHeight')
        assert last.evaluate('el => el.classList.contains("frame-pending") && getComputedStyle(el).opacity === "0"')
        last.scroll_into_view_if_needed()
        animated.wait_for_function('document.querySelectorAll("[data-story]")[5].classList.contains("frame-reveal")')
        assert last.evaluate('el => getComputedStyle(el).animationName')=='frame-scroll-in'
        animated.wait_for_function('getComputedStyle(document.querySelectorAll("[data-story]")[5]).opacity === "1"')
        animated.evaluate('window.scrollTo({top:0,behavior:"instant"})')
        last.scroll_into_view_if_needed()
        assert not last.evaluate('el => el.classList.contains("frame-pending")')
        animated.emulate_media(reduced_motion='reduce')
        animated.wait_for_function('!document.querySelector(".frame-pending")')
        assert last.evaluate('el => getComputedStyle(el).animationName')=='none'
        motion.close()
        assert not errors,errors
        nojs=browser.new_context(java_script_enabled=False,viewport={'width':320,'height':568});tab=nojs.new_page();tab.goto(base+'/index.html');assert tab.locator('[data-story]:visible').count()==6;assert tab.locator('#primary-nav').is_visible();nojs.close()
        browser.close()
    print(f'PASS: {engine} filtering, search, empty state, articles, category navigation, embeds, all-page mobile layouts, touch targets, menu, responsive widths 320–1440, no-JS fallback, scroll reveal and reduced motion, no page errors.')
finally:server.shutdown();server.server_close()

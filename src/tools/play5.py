from playwright.sync_api import sync_playwright
import sys
W = int(sys.argv[1]) if len(sys.argv) > 1 else 1366
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': W, 'height': 800})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(10000)
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(1500); pg.screenshot(path=f'/tmp/r_home_{W}.png')
    pg.screenshot(path=f'/tmp/r_homefull_{W}.png', full_page=True)
    pg.click('#newGame'); pg.wait_for_timeout(800); pg.screenshot(path=f'/tmp/r_create_{W}.png')
    for nm in ['عالم الفلك القادم سلطان', 'جزء عمّ', 'أعلام الدول', 'كلمات معكوسة', 'أسئلة عامة', 'الكلاسيكو']:
        pg.locator('.ccard', has_text=nm).first.click(); pg.wait_for_timeout(120)
    pg.click('.hp[data-t="1"][data-k="swap"]'); pg.click('.hp[data-t="0"][data-k="block"]')
    pg.screenshot(path=f'/tmp/r_create2_{W}.png', full_page=True)
    pg.click('#startGame'); pg.wait_for_selector('.cell'); pg.wait_for_timeout(5200); pg.screenshot(path=f'/tmp/r_board_{W}.png')
    for n in range(36):
        pg.locator('.cell:not([disabled])').first.click(); pg.wait_for_timeout(1300 if n < 2 else 250)
        if n == 0: pg.wait_for_timeout(1200); pg.screenshot(path=f'/tmp/r_q_{W}.png')
        if n == 1:
            hb = pg.locator('#helpRow .hb').first
            if hb.count(): hb.click(); pg.wait_for_timeout(600)
        if n == 2:
            pg.click('#wrong'); pg.wait_for_timeout(300)
        pg.click('#reveal'); pg.wait_for_timeout(1300)
        if n == 0: pg.screenshot(path=f'/tmp/r_a_{W}.png')
        pg.click(f'[data-w="{0 if n % 2 == 0 else 1}"]'); pg.wait_for_timeout(1200)
        if n == 3: pg.screenshot(path=f'/tmp/r_board2_{W}.png')
    pg.wait_for_timeout(1500); pg.screenshot(path=f'/tmp/r_end_{W}.png')
    print('played', errs, pg.inner_text('#winner')); b.close()

// Run with Playwright and MK8_LAUNCHER_EXE pointing at the built launcher.
const { chromium } = require('playwright');
const { spawn } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

async function test() {
  const dir = fs.mkdtempSync(path.join(require('node:os').tmpdir(), 'launcher-pad-'));
  const launcher = spawn(process.env.MK8_LAUNCHER_EXE, ['--headless', '--data-dir', dir], {windowsHide:true});
  let browser;
  try {
    browser = await chromium.launch({executablePath: process.env.EDGE});
    const page = await browser.newPage();
    page.setDefaultTimeout(4000);
    const config = path.join(dir, 'launcher.json');
    for (let i = 0; i < 100 && !fs.existsSync(config); i++)
      await new Promise(resolve => setTimeout(resolve, 100));
    await page.goto(JSON.parse(fs.readFileSync(config)).url);
    const hints = page.locator('#pad-hints');
    assert(await hints.isVisible());
    await page.evaluate(() => {
      window.pad = {index:0, id:'Xbox Controller', connected:true, mapping:'standard', buttons:[], axes:[0,0]};
      navigator.getGamepads = () => [pad];
    });
    await hints.waitFor();
    const press = key => page.evaluate(async key => {
      const frame = () => new Promise(resolve => requestAnimationFrame(resolve));
      await frame();
      if (Array.isArray(key)) pad.axes = key;
      else pad.buttons[key] = {pressed:true};
      await frame();
      pad.buttons = [];
      pad.axes = [0,0];
      await frame();
    }, key);
    await page.click('[data-tab=install]');
    await press(5);
    await page.locator('#flow-step-1[aria-current=step]').waitFor();
    await press(4);
    await page.locator('#flow-step-0[aria-current=step]').waitFor();
    await page.focus('[data-tab=install]');
    await press(12);
    assert(await page.locator('[data-tab=settings]:focus').count());
    await press(0);
    await press(5);
    await page.locator('#config-tab-launcher[aria-selected=true]').waitFor();
    const subHints = page.locator('.pad-subtabs');
    assert(await subHints.isVisible());
    await press(7);
    assert(await page.locator('#config-tab-launcher[aria-selected=true]').count());
    await press(4);
    await page.locator('#config-tab-video[aria-selected=true]').waitFor();
    await subHints.waitFor();
    assert.deepEqual(await hints.locator('.pad-tabs kbd, .pad-subtabs kbd').allTextContents(), ['LB','RB','LT','RT']);
    const checkLabels = async expected => {
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(resolve)));
      assert.deepEqual(await hints.locator('[data-hint]').allTextContents(), expected.split(' '));
    };
    await checkLabels('A B LB RB LT RT');
    await page.evaluate(() => pad.id = 'Wireless Controller (STANDARD GAMEPAD Vendor: 054c Product: 0ce6)');
    await checkLabels('× ○ L1 R1 L2 R2');
    await page.evaluate(() => {
      window.second = {...pad, index:1, id:'Nintendo Switch Pro Controller', buttons:[]};
      navigator.getGamepads = () => [pad, second];
    });
    await checkLabels('× ○ L1 R1 L2 R2');
    await page.evaluate(() => second.buttons[7] = {pressed:true});
    await checkLabels('B A L R ZL ZR');
    await page.evaluate(() => second.buttons = []);
    await checkLabels('B A L R ZL ZR');
    await page.locator('#config-sub-audio[aria-selected=true]').waitFor();
    await press(6);
    await checkLabels('× ○ L1 R1 L2 R2');
    await page.evaluate(() => { pad.connected = false; second.id = '057e-2009-Pro Controller'; });
    await checkLabels('B A L R ZL ZR');
    await page.evaluate(() => { second.connected = false; pad.connected = true; pad.id = 'Generic Gamepad'; });
    await checkLabels('A B LB RB LT RT');
    for (const [key, name] of [[7,'audio'],[7,'controls'],[7,'experimental'],[7,'image'],[6,'experimental']]) {
      await press(key);
      await page.locator('#config-sub-' + name + '[aria-selected=true]').waitFor();
    }
    await press(1);
    await press(15);
    assert(await page.locator('main :focus').count());
    await press(5);
    await page.focus('#launcher-color');
    const color = page.locator('#launcher-color');
    const before = await color.inputValue();
    await press(0);
    await press(before === 'dark' ? 14 : 15);
    assert.notEqual(await color.inputValue(), before);
    await press(0);
    await press(1);
    await press([0,-1]);
    assert(await page.locator('[data-tab=miis]:focus').count());
    await press(0);
    assert(await page.locator('.pad-tabs').isVisible());
    await page.fill('#mii-name', 'Test');
    await page.click('#mii-continue');
    await page.locator('#mii-area-face').waitFor();
    assert(await page.locator('.pad-tabs').isVisible());
    await subHints.waitFor();
    await press(7);
    await page.locator('#mii-area-body[aria-pressed=true]').waitFor();
    await press(6);
    await page.locator('#mii-area-face[aria-pressed=true]').waitFor();
    await press(5);
    await page.locator('#mii-step-name[aria-current=step]').waitFor();
    assert(await subHints.isVisible());
    await press(4);
    await page.locator('#mii-step-customize[aria-current=step]').waitFor();
    await page.click('[data-tab=play]');
    for (const [key, name] of [[4,'content'], [5,'saves'], [5,'language'], [5,'content'], [4,'language']]) {
      await press(key);
      await page.locator('#play-' + name + '[aria-expanded=true]').waitFor();
      assert(await subHints.isVisible());
      if (name === 'content') {
        await press(7);
        await page.locator('[data-play-addon=ctgp][aria-pressed=true]').waitFor();
        await press(6);
        await page.locator('[data-play-addon=dlc][aria-pressed=true]').waitFor();
      }
    }
    await page.click('[data-tab=session]');
    await page.click('#online-infinity');
    for (const name of ['rustendo','steam','infinity']) {
      await press(5);
      await page.locator('#online-' + name + '[aria-pressed=true]').waitFor();
    }
    await page.click('[data-tab=support]');
    const credit = page.locator('#support a[href="https://github.com/sx-nn"]');
    await credit.waitFor();
    assert.equal(await credit.innerText(), 'SX-NN');
    assert(await subHints.isVisible());
    await page.evaluate(() => pad.connected = false);
    await checkLabels('A B LB RB LT RT');
    assert(await hints.isVisible());
    await page.click('[data-tab=settings]');
    await page.click('#config-tab-launcher');
    const nav = page.locator('#launcher-navigation');
    const layout = page.locator('#launcher-indicators');
    const save = async change => {
      const response = page.waitForResponse(r => r.url().endsWith('/api/launcher-controller'));
      await change();
      assert((await response).ok());
    };
    assert(await nav.isChecked());
    assert.equal(await layout.inputValue(), 'auto');
    await page.evaluate(() => pad.connected = true);
    for (const [type, labels] of [['playstation','× ○ L1 R1 L2 R2'], ['xbox','A B LB RB LT RT'], ['switch','B A L R ZL ZR']]) {
      await save(() => layout.selectOption(type));
      await checkLabels(labels);
    }
    await save(() => nav.uncheck());
    await hints.waitFor({state:'hidden'});
    await press(5);
    assert(await page.locator('#config-tab-launcher[aria-selected=true]').count());
    await page.reload();
    await page.click('[data-tab=settings]');
    await page.click('#config-tab-launcher');
    assert(await hints.isHidden());
    assert.equal(await layout.inputValue(), 'switch');
    await save(() => nav.check());
    await checkLabels('B A L R ZL ZR');
    assert(await hints.isVisible());
    await save(() => layout.selectOption('auto'));
    await checkLabels('A B LB RB LT RT');
  } finally {
    launcher.kill();
    await browser?.close();
    fs.rmSync(dir, {recursive:true, force:true, maxRetries:3});
  }
}
test().catch(error => { console.error(error); process.exitCode = 1; });

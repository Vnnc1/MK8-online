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
    for (let i = 0; i < 600 && !fs.existsSync(config); i++)
      await new Promise(resolve => setTimeout(resolve, 100));
    // Opening the Mii editor must not start a background resource download.
    await page.route('**/api/mii/composer/download', route =>
      route.fulfill({json:{ok:false, error:'Offline test'}}));
    await page.goto(JSON.parse(fs.readFileSync(config)).url);
    const hints = page.locator('#pad-hints');
    assert(await hints.isVisible());
    // Reads in half a second: a few without a controller or beside the game, one per frame otherwise.
    const reads = state => page.evaluate(async state => {
      const real = navigator.getGamepads;
      const {gamePid: pid} = state;
      if (pid) gamePid = pid;
      let count = 0;
      navigator.getGamepads = () => { count++; if (pid) gamePid = pid; return state.pads; };
      window.dispatchEvent(new Event('gamepadconnected'));
      await new Promise(resolve => setTimeout(resolve, 500));
      navigator.getGamepads = real;
      if (pid) gamePid = null;
      return count;
    }, state);
    const idle = {index:0, id:'', connected:true, mapping:'standard', buttons:[], axes:[0,0]};
    const [none, playing, ready] = [await reads({pads:[]}), await reads({pads:[idle], gamePid:1}), await reads({pads:[idle]})];
    assert(none <= 4 && playing <= 4 && ready > 8, 'reads: ' + [none, playing, ready]);
    await page.evaluate(() => {
      window.pad = {index:0, id:'Xbox Controller', connected:true, mapping:'standard', buttons:[], axes:[0,0]};
      navigator.getGamepads = () => [pad];
      window.dispatchEvent(new Event('gamepadconnected'));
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
    await page.route('**/api/gamebanana', route => {
      const {action} = route.request().postDataJSON();
      const data = action === 'browse'
        ? {items:[{id:11, name:'Paint', category:'Mario', author:'Test'}], count:1, pages:1}
        : action === 'files' ? {files:[]} : [];
      return route.fulfill({json:{ok:true, data}});
    });
    await page.evaluate(() => document.querySelector('#browse-gamebanana').click());
    // Modal dialogs reset the page's selection rules. Only text fields should select.
    const heading = await page.locator('#gb-heading').boundingBox();
    await page.mouse.move(heading.x + 2, heading.y + heading.height / 2);
    await page.mouse.down();
    await page.mouse.move(heading.x + heading.width - 2, heading.y + heading.height / 2, {steps: 5});
    await page.mouse.up();
    assert.equal(await page.evaluate(() => getSelection().toString()), '');
    assert.equal(await page.locator('#gb-path').evaluate(el => getComputedStyle(el).userSelect), 'none');
    const term = page.locator('#gb-term');
    await term.fill('Paint');
    await term.press('Control+a');
    assert.deepEqual(await term.evaluate(el => [el.selectionStart, el.selectionEnd]), [0, 5]);
    assert.deepEqual(await page.locator('input, textarea').evaluateAll(fields => fields
      .filter(el => ['text', 'search', 'textarea', 'number'].includes(el.type)
        && el.autocomplete !== 'off' && el.form?.autocomplete !== 'off')
      .map(el => el.id || el.dataset.key)), []);
    await page.click('.gb-tile');
    await press(13);
    await press(1);
    const backToResults = await page.locator('#gamebanana[open] .gb-tile:focus').count();
    const outlined = await page.locator('.gb-tile').evaluate(tile =>
      document.body.classList.contains('pad-active') && getComputedStyle(tile).outlineWidth === '3px');
    if (backToResults) await press(1);
    assert(!await page.locator('#gamebanana').isVisible());

    const viewport = page.viewportSize();
    for (const width of [400, 820]) {
      await page.setViewportSize({width, height:800});
      await page.locator('.nav [data-tab]:visible').last().focus();
      await press(13);
      assert(await page.locator('main :focus').count(), 'Down enters main at ' + width);
    }
    await page.setViewportSize(viewport);

    // A harmless dialog counts actions without accepting a real confirmation.
    const counts = await page.evaluate(async () => {
      const dialog = document.createElement('dialog');
      const button = document.createElement('button');
      const below = document.createElement('button');
      below.style.display = 'block';
      dialog.append(button, below);
      document.body.append(dialog);
      dialog.showModal();
      let clicks = 0, cancels = 0;
      button.onclick = () => clicks++;
      dialog.oncancel = event => { event.preventDefault(); cancels++; };
      const other = {...pad, index:1, buttons:[]};
      navigator.getGamepads = () => [pad, other];
      const frame = async (keys = [], second = []) => {
        for (const [device, pressed] of [[pad, keys], [other, second]]) {
          device.buttons = [];
          for (const i of pressed) device.buttons[i] = {pressed:true};
        }
        await new Promise(resolve => requestAnimationFrame(resolve));
      };
      await frame();
      await frame([1]);
      await frame([1,0]);
      await frame([1]);
      await frame();
      const chord = {clicks, cancels};
      await frame([0]);
      await frame([0,13]);
      const moved = document.activeElement === below;
      await frame([13]);
      const stayed = document.activeElement === below;
      await frame();
      button.focus();
      clicks = 0;
      await frame([12]);
      await frame([12], [0]);
      const immediate = clicks;
      await frame([], [0]);
      await frame();
      const overlap = clicks;
      clicks = 0;
      for (const [target, type] of [[window,'blur'], [document,'visibilitychange']]) {
        target.dispatchEvent(new Event(type));
        await frame([0]);
        await frame();
      }
      const resumed = clicks;
      await frame([0]);
      await frame();
      dialog.close();
      dialog.remove();
      navigator.getGamepads = () => [pad];
      return {chord, moved, stayed, immediate, overlap, resumed, fresh:clicks - resumed};
    });
    assert.deepEqual({backToResults, outlined, ...counts}, {
      backToResults:1, outlined:true, chord:{clicks:1, cancels:1}, moved:true, stayed:true,
      immediate:1, overlap:1, resumed:0, fresh:1
    });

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
    if (launcher.exitCode === null && launcher.signalCode === null) {
      const exited = require('node:events').once(launcher, 'exit');
      launcher.kill();
      await exited;
    }
    await browser?.close();
    fs.rmSync(dir, {recursive:true, force:true, maxRetries:3});
  }
}
test().catch(error => { console.error(error); process.exitCode = 1; });

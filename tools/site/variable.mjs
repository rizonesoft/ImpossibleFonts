// Verify the font that supplied the glyphs after using the real specimen controls.
import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {chromium} from 'playwright-core';

async function rendered(page, session, selector, expected, weight, italic) {
  const sample = page.locator(selector);
  await sample.scrollIntoViewIfNeeded();
  const style = await sample.evaluate(async node => {
    const css = getComputedStyle(node);
    await document.fonts.load(css.fontStyle+' '+css.fontWeight+' 24px '+css.fontFamily, node.textContent);
    await document.fonts.ready;
    return [Number(css.fontWeight), css.fontStyle];
  });
  assert.deepEqual(style, [weight, italic ? 'italic' : 'normal']);
  const {root} = await session.send('DOM.getDocument');
  const {nodeId} = await session.send('DOM.querySelector', {nodeId:root.nodeId, selector});
  const {fonts} = await session.send('CSS.getPlatformFontsForNode', {nodeId});
  assert(fonts.length && fonts.every(f => f.isCustomFont && f.glyphCount && f.postScriptName === expected),
         JSON.stringify({expected, fonts}));
}

async function check(page, url, slug) {
  await page.goto(url);
  const session = await page.context().newCDPSession(page);
  await session.send('DOM.enable');
  await session.send('CSS.enable');
  const selector = slug === 'argon' ? '#vs' : '#pn';
  const cjk = slug === 'neodymium';
  const stem = slug === 'tellurium-mono' ? 'TelluriumMono' : slug[0].toUpperCase()+slug.slice(1);
  for (const region of cjk ? ['JP','KR','SC','TC','HK'] : ['']) {
    if (cjk) await page.selectOption('#rg', region);
    for (const alternate of [false,true]) {
      if (cjk) await page.selectOption('#fc', alternate ? 'UI ' : '');
      else if (alternate) await page.locator('#it').click();
      const expected = cjk ? stem+(alternate?'UI':'')+region+'Variable-Thin'
                           : stem+'Variable-'+(alternate?'Italic':'Regular');
      for (const weight of [400,700]) {
        await page.locator('#wt').fill(String(weight));
        await rendered(page, session, selector, expected, weight, !cjk && alternate);
      }
    }
  }
  if (cjk) {
    await page.locator(selector).evaluate(node => node.style.fontFamily = '"Neodymium JP"');
    await assert.rejects(rendered(page, session, selector, 'NeodymiumUIHKVariable-Thin', 700, false),
                         /"postScriptName":"NeodymiumJPVariable-Thin"/);
  }
  await session.detach();
}

const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  await page.route(/^https?:/, route => route.abort());
  for (const slug of ['argon','germanium','gold','tellurium-mono','neodymium']) {
    for (const dir of ['families/'+slug+'/specimen', 'site/'+slug]) {
      await check(page, pathToFileURL(resolve(dir,'index.html')).href, slug);
      console.log(dir+' verified');
    }
  }
} finally {
  await browser.close();
}

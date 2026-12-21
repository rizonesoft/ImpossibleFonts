// Inspect the actual glyph providers in both editable specimens and the catalogue.
import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {chromium} from 'playwright-core';

const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  await page.route(/^https?:/, route => route.abort());
  const session = await page.context().newCDPSession(page);
  await session.send('DOM.enable');
  await session.send('CSS.enable');
  async function check(selector, expected) {
    await page.locator(selector).scrollIntoViewIfNeeded();
    await page.evaluate(() => document.fonts.ready);
    const {root} = await session.send('DOM.getDocument');
    const {nodeId} = await session.send('DOM.querySelector', {nodeId:root.nodeId, selector});
    const {fonts} = await session.send('CSS.getPlatformFontsForNode', {nodeId});
    assert(fonts.length && fonts.every(f => f.isCustomFont && f.glyphCount && f.postScriptName === expected),
           JSON.stringify({expected, fonts}));
  }

  for (const dir of ['families/francium/specimen', 'site/francium', 'site']) {
    await page.goto(pathToFileURL(resolve(process.argv[2] || '.', dir, 'index.html')).href);
    if (dir === 'site') {
      await check('#francium .sample', 'Francium-Book');
      await check('a[href="francium/"].t .s', 'Francium-Book');
      continue;
    }
    assert.equal(await page.locator('[contenteditable]').count(), 10);
    for (const suffix of ['', ' Italic']) {
      const selector = '[aria-label="Edit Francium Book'+suffix+' sample"]';
      const expected = 'Francium-Book'+suffix.trim();
      await page.locator(selector).fill('Annual Report 2026 AV To');
      await check(selector, expected);
      const wrap = await page.locator(selector).evaluate(node => {
        const sample = document.createElement('span');
        sample.textContent = 'Annual Report';
        sample.style.cssText = 'display:block;font-size:32px;line-height:48px;white-space:normal;letter-spacing:normal';
        sample.style.fontFamily = node.style.fontFamily;
        document.body.appendChild(sample);
        const lines = [187.5, 195.3125].map(width => {
          sample.style.width = width+'px';
          return sample.offsetHeight / 48;
        });
        sample.remove();
        return lines;
      });
      assert.deepEqual(wrap, [2, 1]);
      const medium = await page.locator('[aria-label="Edit Francium Medium sample"]').evaluate(n => n.style.fontFamily);
      await page.locator(selector).evaluate((node, family) => node.style.fontFamily = family, medium);
      await assert.rejects(check(selector, expected), /"postScriptName":"Francium-Medium"/);
    }
    console.log(dir+' verified both styles and rejected Medium');
  }
  console.log('Francium catalogue previews verified');
} finally {
  await browser.close();
}

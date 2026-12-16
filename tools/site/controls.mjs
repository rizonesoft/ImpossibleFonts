import assert from 'node:assert/strict';

async function focused(page, locator) {
  assert(await locator.evaluate(el => {
    if (document.activeElement !== el || !el.matches(':focus-visible') || (el.tabIndex < 0 && (!el.isContentEditable || el.hasAttribute('tabindex')))) return false;
    const css = getComputedStyle(el);
    const box = el.getBoundingClientRect();
    const top = document.elementFromPoint(box.x + box.width/2, box.y + box.height/2);
    return css.visibility === 'visible' && Number(css.opacity) > 0 && el.contains(top)
      && parseFloat(css.outlineWidth) >= 2 && css.outlineStyle !== 'none'
      && css.outlineColor !== 'rgba(0, 0, 0, 0)';
  }), 'keyboard focus ' + locator);
}

async function copies(page, audit) {
  const buttons = await page.locator('[data-copy]').all();
  if (!buttons.length) return;
  // Exercise both permission paths without writing to the machine clipboard.
  await page.evaluate(() => {
    window.writes = [];
    Object.defineProperty(navigator, 'clipboard', {value:{
      async writeText(text) {
        if (window.denied) throw new DOMException('Denied', 'NotAllowedError');
        window.writes.push(text);
      }
    }});
  });
  for (const denied of [true,false]) {
    await page.evaluate(value => { window.denied = value; }, denied);
    for (const button of buttons) {
      const id = await button.getAttribute('data-copy');
      const target = page.locator('#' + id);
      const status = page.locator('#' + id + '-feedback[role=status]');
      await button.press('Enter');
      await focused(page, button);
      assert.equal(await button.innerText(), denied ? 'Retry' : 'Copied');
      assert.match(await status.innerText(), denied ? /Copy failed/ : /Copied to clipboard/);
      assert.deepEqual(await page.evaluate(() => window.writes.splice(0)), denied ? [] : [await target.textContent()]);
    }
    await audit();
    await page.waitForFunction(() => [...document.querySelectorAll('[data-copy]')].every(b => b.textContent === 'Copy'));
  }
}

export async function exercise(page, slug, audit) {
  const el = selector => page.locator(selector);
  const press = async (selector, key) => {
    const target = el(selector);
    await target.press(key);
    await focused(page, target);
  };
  const style = (selector, prop) => el(selector).evaluate((e, key) => getComputedStyle(e)[key], prop);

  await page.keyboard.press('Tab');
  await focused(page, el(':focus'));
  if (!slug) {
    const roadmap = el('a[href="https://github.com/rizonesoft/ImpossibleFonts/blob/main/todo/implementation-plan.md"]');
    for (let i=0; i<48 && !await roadmap.evaluate(a => a === document.activeElement); i++)
      await page.keyboard.press('Tab');
    await focused(page, roadmap);
    assert.match(await roadmap.innerText(), /roadmap/i);
    assert.equal(await el('#open,a[href="#open"]').count(), 0);
    await el('#tt').press('Control+a');
    await page.keyboard.type('Tall glyphs Ajy');
    await press('#ts', 'ArrowRight');
    assert.equal(await el('#argon .sample').textContent(), 'Tall glyphs Ajy');
    assert.equal(await style('#argon .sample','fontSize'), '31px');
    assert.equal(await el('[data-copy]').count(), 4);
  }
  await copies(page, audit);
  if (['indium','selenium-ui'].includes(slug)) {
    await press('#size','ArrowRight');
    await press('#wght','ArrowRight');
    await press('#ital','Space');
    await page.keyboard.press('Tab');
    await focused(page, el('#showb'));
    await page.keyboard.press('Tab');
    await focused(page, el('#ed'));
    await page.keyboard.press('Control+a');
    await page.keyboard.type('Handgloves');
    await focused(page, el('#ed'));
    for (const selector of ['#ed','#btxt']) {
      assert.equal(await style(selector,'fontWeight'),'401');
      assert.equal(await style(selector,'fontStyle'),'italic');
      assert.equal(await style(selector,'fontSize'),'41px');
      assert.equal(await el(selector).innerText(),'Handgloves');
    }
    await press('#showb','Space');
    assert.equal(await el('#bline').isVisible(),false);
    await audit();
  }
  if (slug === 'argon') {
    await press('#wt','ArrowRight');
    assert.equal(await style('#vs','fontWeight'), '401');
    await press('#it','Space');
    assert.equal(await el('#it').getAttribute('aria-pressed'), 'true');
    assert.equal(await style('#vs','fontStyle'), 'italic');
    await press('[data-g=italic]','Enter');
    assert.equal(await el('[data-g][aria-pressed=true]').getAttribute('data-g'), 'italic');
    assert.equal(await style('#grid button:first-child','fontStyle'), 'italic');
    const initial = await el('#grid button').count();
    await press('[data-f=all]','Enter');
    assert.equal(await el('[data-f][aria-pressed=true]').getAttribute('data-f'), 'all');
    const count = await el('#grid button').count();
    assert(count > initial);
    await audit();
    await el('#more').press('Enter');
    assert(await el('#grid button').count() > count);
    const next = el('#grid button').nth(count);
    await focused(page, next);
    await next.press('Space');
    assert.equal(await el('#cp').innerText(), 'U+' + Number(await next.getAttribute('data-c')).toString(16).toUpperCase().padStart(4,'0'));
    await audit();
  }
  if (['iodine','tungsten-dings','rhodium-web'].includes(slug)) {
    const iodine = slug === 'iodine';
    const cells = el(iodine ? '#tiles .tile' : '#grid .cell');
    const count = await cells.count();
    assert(count > 0);
    await el('#q').pressSequentially(iodine ? 'E713' : '0x4A');
    assert.equal(await cells.count(),1);
    if (!iodine) assert.match(await el('#pick').innerText(), /0x4A/);
    await el('#q').press('Control+a');
    await el('#q').pressSequentially('zzzznoresult');
    await focused(page, el('#q'));
    assert.equal(await cells.count(),0);
    if (iodine) assert.match(await el('#count').innerText(), /^0 code points/);
    else {
      assert.match(await el('#grid').innerText(), /No slot matches/);
      assert.equal(await el('#pick').innerText(), '');
    }
    await audit();
    await el('#q').press('Control+a');
    await press('#q','Backspace');
    assert.equal(await cells.count(), count);
    if (iodine) {
      await press('#show','ArrowDown');
      assert.equal(await el('#show').inputValue(),'filled');
      assert.equal(await el('#tiles .gap').count(),0);
      await el('#more').press('Enter');
      assert(await cells.count() > count);
      assert(await cells.nth(count).evaluate(e => e === document.activeElement && e.matches(':focus-visible')
        && parseFloat(getComputedStyle(e).outlineWidth) >= 2));
    } else {
      if (slug === 'tungsten-dings') {
        await press('#fam','ArrowDown');
        assert.match(await style('#out','fontFamily'), /Tungsten Dings 2/);
        assert.match(await el('#pick').innerText(), /Wingdings 2/);
      }
      await cells.nth(1).press('Space');
      await focused(page, cells.nth(1));
      assert.equal(await el('.cell[aria-pressed=true]').count(),1);
      assert.equal(await cells.nth(1).getAttribute('aria-pressed'),'true');
      await press('#sz','ArrowRight');
      assert.equal(await style('#out','fontSize'),'57px');
    }
    await audit();
  }
}

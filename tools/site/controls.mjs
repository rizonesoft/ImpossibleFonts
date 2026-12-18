import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';

// Drive the browser from its initial focus. All observations use the audit world.
export async function exercise(page, slug, scan, evaluate, report) {
  let rule = 'keyboard', target = 'body';
  function testing(name, selector) {
    rule = name;
    target = selector;
  }
  const press = key => page.keyboard.press(key);
  const count = selector => evaluate(s => document.querySelectorAll(s).length, selector);
  const read = selector => evaluate(s => {
    const el = document.querySelector(s);
    if (!el) throw Error('missing ' + s);
    const css = getComputedStyle(el);
    return {text:el.textContent, value:el.value, visible:!!el.getClientRects().length,
      pressed:el.getAttribute('aria-pressed'), checked:el.getAttribute('aria-checked'),
      font:css.fontFamily, size:css.fontSize, weight:css.fontWeight, style:css.fontStyle,
      code:el.dataset.c, group:el.dataset.g};
  },selector);
  const text = async s => (await read(s)).text;

  async function focus(selector) {
    testing('keyboard',selector);
    assert(await evaluate(s => {
      const el = document.activeElement;
      if (!el.matches(s) || !el.matches(':focus-visible')) return false;
      const css = getComputedStyle(el), box = el.getBoundingClientRect();
      const top = document.elementFromPoint(box.x + box.width/2, box.y + box.height/2);
      return css.visibility === 'visible' && Number(css.opacity) > 0 && el.contains(top)
        && parseFloat(css.outlineWidth) >= 2 && css.outlineStyle !== 'none'
        && css.outlineColor !== 'rgba(0, 0, 0, 0)';
    },selector), 'focus missing, obscured or invisible');
  }
  async function reach(selector) {
    testing('keyboard',selector);
    for (let n=0; n<800; n++) {
      if (await evaluate(s => document.activeElement.matches(s),selector)) return focus(selector);
      await press('Tab');
      if (await evaluate(() => document.activeElement === document.body)) break;
    }
    throw Error('unreachable by Tab');
  }
  async function change(selector,key) {
    await reach(selector);
    await press(key);
    await focus(selector);
  }
  async function type(selector,value) {
    await reach(selector);
    await press('Control+a');
    if (value) await page.keyboard.type(value);
    else await press('Backspace');
    await focus(selector);
  }
  async function select(selector) {
    await change(selector,'Enter');
    testing('selection',selector);
    assert.equal((await read(selector)).pressed,'true');
  }
  async function size(output, control='#sz') {
    await change(control,'ArrowRight');
    testing('size',output);
    assert.equal((await read(output)).size,(await read(control)).value + 'px');
  }
  async function sample(output, input='#txt') {
    await type(input,'Handgloves');
    testing('sample',output);
    assert.equal(await text(output),'Handgloves');
  }
  async function preview() {
    await reach('#grid button:first-child');
    await press('ArrowRight');
    await focus('#grid button:nth-child(2)');
    testing('preview','#zoom');
    const glyph = await text('#grid button:nth-child(2)');
    assert.equal(await text('#zoom b'),glyph);
    assert.match(await text('#zoom span'),new RegExp('U[+]' + glyph.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')));
  }
  async function copy(ids) {
    testing('clipboard','[data-copy]');
    assert.equal(await count('[data-copy]'),ids.length);
    // Mock only the device API. Never access the host clipboard.
    await page.evaluate(() => {
      window.writes = [];
      Object.defineProperty(navigator,'clipboard',{value:{
        async writeText(value) {
          if (window.denied) throw new DOMException('Denied','NotAllowedError');
          window.writes.push(value);
        }
      }});
    });
    for (const id of ids) {
      const selector = '[data-copy="' + id + '"]';
      await reach(selector);
      for (const denied of [true,false]) {
        await page.evaluate(value => { window.denied = value; },denied);
        await press('Enter');
        await focus(selector);
        testing('clipboard',selector);
        assert.equal(await text(selector),denied ? 'Retry' : 'Copied');
        const status = await read('#' + id + '-feedback[role=status]');
        assert(status.visible);
        assert.match(status.text,denied ? /Copy failed/ : /Copied to clipboard/);
        assert.deepEqual(await page.evaluate(() => window.writes.splice(0)),denied ? [] : [await text('#'+id)]);
        if (id === ids[0]) await scan();
        await page.locator(selector).filter({hasText:/^Copy$/}).waitFor({timeout:3000});
      }
    }
  }

  try {
    await press('Tab');
    await focus(slug ? 'a[href="../"]' : 'a');
    if (!slug) {
      const link = 'nav a[href="https://github.com/rizonesoft/ImpossibleFonts/blob/main/todo/implementation-plan.md"]';
      await reach(link);
      testing('roadmap',link);
      assert.match(await text(link),/roadmap/i);
      assert.equal(await count('#open,a[href="#open"]'),0);
      await sample('#argon .sample','#tt');
      await size('#argon .sample','#ts');
      testing('clipboard','#reg');
      const reg = new URL('../../substitution/impossible-os-font-substitutes.reg', import.meta.url);
      assert.equal(await text('#reg'), readFileSync(reg,'utf8').replaceAll('\r\n','\n'));
      await copy(['conf','reg','om']);
      return;
    }
    if (['argon','argon-narrow','vanadium','cesium','copper','lutetium-mono','terbium','thallium'].includes(slug)) {
      if (slug === 'argon') {
        await change('#wt','ArrowRight');
        testing('weight','#vs');
        assert.equal((await read('#vs')).weight,'401');
        await select('#it');
        assert.equal((await read('#vs')).style,'italic');
      }
      await select('[data-g]:nth-child(2)');
      const group = (await read('[data-g]:nth-child(2)')).group;
      const initial = await count('#grid button');
      await select('[data-f=all]');
      testing('filter','#grid');
      const first = await read('#grid button');
      assert(group === 'italic' ? first.style === 'italic' : first.weight === '700', JSON.stringify({group,first}));
      const shown = await count('#grid button');
      assert(shown > initial);
      await scan();
      // Calculate the expected page from the selected style's Unicode ranges.
      // The button and the displayed count can both be wrong after a render.
      testing('pagination','#more');
      const ranges = await evaluate(key => {
        const script = [...document.scripts].find(s => s.textContent.includes('const D='));
        const data = script.textContent.split('const D=')[1].split(', G=')[0];
        return JSON.parse(data)[key].n;
      },group);
      const total = ranges.split(',').reduce((sum,range) => {
        assert.match(range,/^[a-f0-9]+(-[a-f0-9]+)?$/i);
        const [first,last=first] = range.split('-').map(n => parseInt(n,16));
        assert(last >= first && last <= 0x10ffff);
        return sum + last - first + 1;
      },0);
      assert.equal(shown,Math.min(total,600));
      assert.equal((await read('#more')).visible,total > shown);
      if (total > shown) {
        await reach('#more');
        await press('Enter');
        testing('pagination','#more');
        const loaded = Math.min(shown+600,total);
        assert.equal(await count('#grid button'),loaded);
        assert.equal((await read('#more')).visible,total > loaded);
        const next = '#grid button:nth-child(' + (shown+1) + ')';
        await focus(next);
        await press('Space');
        testing('preview','#cp');
        assert.equal(await text('#cp'),'U+' + Number((await read(next)).code).toString(16).toUpperCase().padStart(4,'0'));
      }
    } else if (['selenium-ui','indium'].includes(slug)) {
      if (slug === 'selenium-ui') {
        await select('#hb');
        assert.match((await read('#win')).font,/Base/);
      }
      await size('#ed','#size');
      await change('#wght','ArrowRight');
      await change('#ital','Space');
      await reach('#showb');
      await sample('#btxt','#ed');
      for (const selector of ['#ed','#btxt']) {
        testing('weight',selector);
        const state = await read(selector);
        assert(state.visible);
        assert.equal(state.weight,'401');
        assert.equal(state.style,'italic');
        assert.equal(state.size,'41px');
      }
      await scan();
      await press('Shift+Tab');
      await change('#showb','Space');
      testing('comparison','#bline');
      assert.equal((await read('#bline')).visible,false);
    } else if (['boron','cerium','gold','germanium','platinum','titanium','silicon'].includes(slug)) {
      await size('#pn');
      await change('#f-smcp','Space');
      await sample('#pn');
      const before = await count('#grid button');
      await select('#t-sc');
      assert(await count('#grid button') < before);
      await preview();
    } else if (['neon','neodymium'].includes(slug)) {
      if (slug === 'neodymium') {
        await change('#rg','ArrowDown');
        testing('region','#pn');
        assert.match((await read('#pn')).font,/TC/);
      }
      const output = slug === 'neon' ? '#compare .t' : '#pn';
      await size(output);
      await sample(output);
      if (slug === 'neon') {
        const before = await text('#pres');
        await select('#p-t');
        assert.notEqual(await text('#pres'),before);
      }
      await select('#gt button:nth-child(2)');
      if (slug === 'neon') {
        await select('#r-o');
        assert.match((await read('#grid')).font,/Outline/);
      } else await select('#gr button:nth-child(2)');
      await preview();
    } else if (['carbon','calcium'].includes(slug)) {
      await sample('#on');
      await change('#sty','ArrowDown');
      testing('style','#on');
      assert.equal((await read('#on')).style,'italic');
      await size('#ob');
    } else if (slug === 'manganese-math') {
      const formula = await text('#on');
      await change('#frm','ArrowDown');
      testing('formula','#on');
      assert.notEqual(await text('#on'),formula);
      await sample('#tn');
      await size('#tb');
    } else if (['nickel-mono','cobalt-mono','tellurium-mono'].includes(slug)) {
      await select('[data-s=own]');
      await size('#pn');
      await change('#it','Space');
      testing('italic','#pn');
      assert.equal((await read('#pn')).style,'italic');
      await sample('#pn','#own');
      await select('[data-g=all]');
      await reach('#grid i:first-child');
      testing('preview','#gi');
      assert.match(await text('#gi'),/U[+]/);
    } else if (['iodine','tungsten-dings','rhodium-web'].includes(slug)) {
      const iodine = slug === 'iodine';
      if (!iodine) {
        if (slug === 'tungsten-dings') {
          await change('#fam','ArrowDown');
          testing('family','#out');
          assert.match((await read('#out')).font,/Tungsten Dings 2/);
          assert.match(await text('#pick'),/Wingdings 2/);
        }
        await size('#out');
      }
      const cells = iodine ? '#tiles .tile' : '#grid .cell';
      const before = await count(cells);
      await type('#q',iodine ? 'E713' : '0x4A');
      testing('search',cells);
      assert.equal(await count(cells),1);
      if (!iodine) assert.match(await text('#pick'),/0x4A/);
      await type('#q','zzzznoresult');
      testing('empty-results',cells);
      assert.equal(await count(cells),0);
      if (iodine) assert.match(await text('#count'),/^0 code points/);
      else {
        assert.match(await text('#grid'),/No slot matches/);
        assert.equal(await text('#pick'),'');
      }
      await scan();
      await type('#q','');
      testing('clear-search',cells);
      assert.equal(await count(cells),before);
      if (iodine) {
        await change('#show','ArrowDown');
        testing('filter','#tiles');
        assert.equal((await read('#show')).value,'filled');
        assert.equal(await count('#tiles .gap'),0);
        await reach('#more');
        await press('Enter');
        testing('pagination','#more');
        assert(await count(cells) > before);
        await focus('#tiles .tile:nth-child(' + (before+1) + ')');
      } else {
        await change('#grid .cell:nth-child(2)','Space');
        testing('selection','#grid .cell:nth-child(2)');
        assert.equal(await count('.cell[aria-pressed=true]'),1);
        assert.equal((await read('#grid .cell:nth-child(2)')).pressed,'true');
      }
    } else if (['molybdenum','sulfur-symbol'].includes(slug)) {
      if (slug === 'molybdenum') {
        const session = await page.context().newCDPSession(page);
        try {
          await session.send('DOM.enable');
          await session.send('CSS.enable');
          const {root} = await session.send('DOM.getDocument');
          async function symbols(selector, expected) {
            testing('symbol-font',selector);
            const {nodeIds} = await session.send('DOM.querySelectorAll',{nodeId:root.nodeId,selector});
            assert.equal(nodeIds.length,expected);
            for (const nodeId of nodeIds) {
              const {fonts} = await session.send('CSS.getPlatformFontsForNode',{nodeId});
              assert.equal(fonts.length,1);
              assert(fonts[0].isCustomFont && fonts[0].familyName === 'Molybdenum');
            }
          }
          async function marks(checked, radio) {
            testing('toggle','#win .ctrlx');
            const states = await evaluate(() => [...document.querySelectorAll('#win .ctrlx')].map(el =>
              [el.getAttribute('aria-checked'),[...el.querySelectorAll('.mk')].map(m => m.textContent)]));
            assert.deepEqual(states,[checked,false,radio === 0,radio === 1].map((on,i) =>
              [String(on),on ? [i < 2 ? '\uf062' : '\uf069'] : []]));
            await symbols('#win .ctrlx .s, #win .grip .s',checked ? 24 : 23);
          }
          await symbols('#t .tile .s, .cap .s, .menu .s',41);
          await symbols('.layerdemo .s',12);
          await marks(true,0);
          await change('.cb','Space');
          await marks(false,0);
          await page.locator('.cb').first().click({timeout:3000});
          await marks(true,0);
          await change('.opt:last-child .rb','Space');
          await marks(true,1);
          await page.locator('.rb').first().click({timeout:3000});
          await marks(true,0);
          await size('.cb');
        } finally {
          await session.detach();
        }
        testing('menu-alignment','.menu .s');
        assert(await evaluate(() => [...document.querySelectorAll('.menu .s')].every(icon => {
          const box = icon.getBoundingClientRect(), row = icon.parentElement.getBoundingClientRect();
          return box.top >= row.top && box.bottom <= row.bottom && box.left >= row.left && box.right <= row.right;
        })));
      } else await size('#o');
      const before = await count('#t .tile');
      await type('#f','zzzznoresult');
      testing('empty-results','#t');
      assert.equal(await count('#t .tile'),0);
      await scan();
      await type('#f','');
      testing('clear-search','#t');
      assert(before && await count('#t .tile') === before);
      await copy(['c1','c2']);
    } else if (slug === 'bismuth') {
      const initial = await text('#outp');
      await change('#box','Enter');
      testing('frame','#outp');
      assert.notEqual(await text('#outp'),initial);
      await sample('#outp');
      await reach('[data-b="1"]');
      testing('preview','#info');
      assert.match(await text('#info'),/0x01/);
    } else {
      assert(['barium','argon-rounded','francium','iridium'].includes(slug),'uncovered specimen');
      await sample('[contenteditable]','[contenteditable]');
    }
    await scan();
  } catch (error) {
    report(rule,target,error.message);
  }
}

import assert from 'node:assert/strict';
import { lstatSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright-core';
import { exercise } from './controls.mjs';

const read = name => JSON.parse(readFileSync(new URL('../../pack/' + name, import.meta.url)));
const slugs = Object.keys(read('site.json'));
const catalogue = read('families.json').families.map(f => f.slug);
assert.equal(slugs.length, 35);
assert.deepEqual([...slugs].sort(), [...catalogue].sort());
assert(slugs.every(s => /^[a-z0-9-]+$/.test(s)));
const file = slug => (slug ? slug + '/' : '') + 'index.html';
const origin = 'https://fonts.invalid';
const axe = readFileSync(createRequire(import.meta.url).resolve('axe-core/axe.min.js'), 'utf8');

export function inventory(path) {
  assert(path && !path.split('/').includes('..'), 'expected a site directory without parent traversal');
  const root = resolve(path);
  let current = '/';
  for (const segment of root.split('/').filter(Boolean)) {
    current = join(current, segment);
    assert(lstatSync(current).isDirectory(), 'unsafe directory ' + current);
  }
  const files = new Map();
  function visit(dir) {
    for (const name of readdirSync(join(root, dir))) {
      const relative = join(dir, name), local = join(root, relative), stat = lstatSync(local);
      if (stat.isDirectory()) visit(relative);
      else {
        assert(stat.isFile(), 'unsafe entry ' + relative);
        files.set(relative, local);
      }
    }
  }
  visit('');
  assert.deepEqual([...files.keys()].filter(p => /\.html?$/i.test(p)).sort(),
    ['', ...catalogue].map(file).sort(), 'missing or extra HTML page');
  assert(files.has('assets/social-preview.png'), 'missing social image');
  return files;
}

// Run in Chromium with fonts loaded. Check actual clipping even inside a page that fits.
function inspect(address) {
  const faults = [];
  const identify = el => el.id ? '#' + el.id : el.outerHTML.split('>')[0].slice(0, 120) + '>';
  const report = (rule, el, detail) => faults.push([rule, identify(el), detail]);
  const html = document.documentElement;
  if (html.scrollWidth !== innerWidth) report('page-width', html, html.scrollWidth);
  for (const [selector, attr, expected] of [
    ['title', 'textContent'], ['meta[name="description"]', 'content'],
    ['link[rel~="canonical"]', 'href', address],
    ['meta[property="og:image"]', 'content', 'https://fonts.impossibleos.co/assets/social-preview.png'],
  ]) {
    const items = document.head.querySelectorAll(selector), value = items[0]?.[attr]?.trim();
    if (items.length !== 1 || !value || (expected && value !== expected))
      faults.push(['metadata', selector, expected || 'one nonempty value']);
  }
  if (address === 'https://fonts.impossibleos.co/') {
    for (const el of document.querySelectorAll('h1,h2,h3,h4,li,p')) {
      if (/open points|waiting on a decision|not yet tested, and known gaps/i.test(el.textContent))
        report('roadmap', el, 'obsolete planning content');
    }
  }
  for (const el of document.querySelectorAll('a[href],input,select,textarea,button,[contenteditable]')) {
    if (el.matches('#grid[role=group] > button') && el.parentElement.querySelector('[tabindex="0"]')) continue;
    if (el.getClientRects().length && !el.disabled && el.tabIndex < 0 &&
        (!el.isContentEditable || el.hasAttribute('tabindex'))) report('tab-order', el, 'removed from keyboard navigation');
  }
  for (const el of document.querySelectorAll('body *')) {
    if (!el.clientWidth || !el.clientHeight || el.matches('input, textarea, select')) continue;
    const css = getComputedStyle(el);
    if (css.clipPath === 'inset(50%)' && el.clientWidth <= 1) continue;  // Text for screen readers alone.
    if ((['hidden','clip'].includes(css.overflowX) && el.scrollWidth > el.clientWidth + 1) ||
        (['hidden','clip'].includes(css.overflowY) && el.scrollHeight > el.clientHeight + 1))
      report('clipping', el, [el.scrollWidth, el.clientWidth, el.scrollHeight, el.clientHeight]);
  }
  const [r,g,b] = getComputedStyle(document.body).backgroundColor.match(/\d+/g).map(Number);
  if ((r+g+b < 384) !== matchMedia('(prefers-color-scheme: dark)').matches)
    report('theme', document.body, [r,g,b]);
  const faces = [...document.fonts];
  if (!faces.some(face => face.status === 'loaded')) faults.push(['font', 'body', 'no loaded font']);
  for (const face of faces) if (face.status === 'error') faults.push(['font', face.family, 'failed']);
  return faults;
}

// The specimen runs in the default world. Only the DOM is shared with the audit.
async function measurements(context, page) {
  const session = await context.newCDPSession(page);
  const { frameTree } = await session.send('Page.getFrameTree');
  const { executionContextId } = await session.send('Page.createIsolatedWorld', {
    frameId:frameTree.frame.id, worldName:'specimen-checks'
  });
  async function evaluate(fn, arg) {
    const expression = typeof fn === 'string' ? fn : '(' + fn + ')(' + JSON.stringify(arg) + ')';
    const { result, exceptionDetails } = await session.send('Runtime.evaluate', {
      contextId:executionContextId, expression, awaitPromise:true, returnByValue:true
    });
    if (exceptionDetails) throw Error(exceptionDetails.exception?.description || exceptionDetails.text);
    return result.value;
  }
  await evaluate(axe + '\n;void 0');
  return evaluate;
}

async function navigation(evaluate, files, slug, report) {
  const links = await evaluate(() => [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href')));
  if (slug) {
    const asset = 'https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/' + slug + '.zip';
    const valid = await evaluate(expected => {
      const downloads = [...document.links].filter(a => a.href.includes('/releases/latest/download/'));
      const a = downloads[0];
      return downloads.length === 1 && a.href === expected && a.closest('[aria-label="Collection"]')
        && a.innerText.trim().startsWith('Download ') && a.tabIndex === 0
        && a.checkVisibility({opacityProperty:true, visibilityProperty:true});
    }, asset);
    if (!valid) report('download', slug + '.zip', 'expected one visible family download');
  }
  const base = origin + '/' + file(slug);
  for (const href of links) {
    try {
      assert(href && !/[\x00-\x1f\\]/.test(href));
      const url = new URL(href, base);
      if (url.origin !== origin) {
        assert(/^(https?:\/\/|mailto:)/i.test(href));
        continue;
      }
      const raw = decodeURIComponent(href.split(/[?#]/)[0]);
      let depth = raw.startsWith('/') || !slug ? 0 : 1;
      for (const part of raw.split('/')) {
        if (part === '..') assert(--depth >= 0);
        else if (part && part !== '.') depth++;
      }
      const target = decodeURIComponent(url.pathname.slice(1)) + (url.pathname.endsWith('/') ? 'index.html' : '');
      assert(files.has(target));
      if (url.hash) {
        const id = decodeURIComponent(url.hash.slice(1));
        const html = target === file(slug) ? null : readFileSync(files.get(target),'utf8');
        assert(await evaluate(({id,html}) => {
          const doc = html === null ? document : new DOMParser().parseFromString(html,'text/html');
          return !!doc.getElementById(id);
        },{id,html}));
      }
    } catch {
      report('navigation', 'a[href="' + href + '"]', 'missing or unsafe destination');
    }
  }
}

async function scan(evaluate, address, report) {
  await evaluate(async () => { await document.fonts.ready; });
  for (const fault of await evaluate(inspect, address)) report(...fault);
  const evidence = await evaluate(async () => {
    const result = await axe.run({ runOnly: {type:'tag', values:[
      'wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice'
    ]}});
    return {path:location.pathname, width:innerWidth,
      theme:matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light',
      engine:result.testEngine.name, passes:result.passes.length,
      failures:result.violations.flatMap(v => v.nodes.map(n => [v.id, n.target.join(' '), n.failureSummary]))};
  });
  for (const fault of evidence.failures) report(...fault);
  return evidence;
}

// The states that a page takes by itself or by a choice: each is as readable as the page at rest.
export const LOOKED = ['', 'argon', 'selenium-ui', 'barium', 'iodine', 'neodymium'];

export async function states(page, slug, width, scan, report) {
  const at = name => (rule, target, detail) => report(rule, target, name + ': ' + detail);
  if (!slug) {
    const menu = page.locator('.ptable details summary');
    if (await menu.isVisible()) {
      await menu.click();
      await page.locator('.ptable details a').first().waitFor();
      await page.locator('.ptable .t[inert]').first().waitFor({state:'attached'});  // The page answers the menu a moment later.
      await scan(at('open menu'));
      await page.keyboard.press('Escape');
    }
    await page.locator('#find').fill('zzz');
    await page.locator('article.card').first().waitFor({state:'hidden'});
    await scan(at('empty search'));
    await page.locator('#clear').click();
  } else if (slug === 'argon') {
    await page.route('**/*.woff2', route => route.abort());
    const style = page.locator('#ifv [data-ifv="style"]');
    await style.selectOption(await style.locator('option').last().getAttribute('value'));
    await page.locator('#ifv [data-ifv="retry"]').waitFor();
    await scan((rule, ...rest) => { if (rule !== 'font') at('failed font')(rule, ...rest); });
    await page.unroute('**/*.woff2');
    await page.locator('#ifv [data-ifv="retry"]').click();
    await page.locator('#ifv [data-ifv="retry"]').waitFor({state:'hidden'});
  }
  if (width !== 1280 || !LOOKED.includes(slug)) return;
  await page.emulateMedia({reducedMotion:'reduce'});
  const moving = await page.evaluate(() => [...document.querySelectorAll('body *')].filter(el => {
    const css = getComputedStyle(el);
    return [css.transitionDuration, css.animationDuration].some(time => time.split(',').some(one => parseFloat(one) > 0));
  }).length);
  if (moving) report('motion', file(slug), moving + ' elements move with reduced motion');
  await page.setViewportSize({width:640, height:425});  // What 200 percent zoom leaves of 1280 pixels.
  await scan(at('zoom 200 percent'));
}

// What a page may load before the visitor chooses anything. A specimen has its own fonts, which are not counted here.
export const LIMITS = {start:1_500_000, view:1_000_000};

export function weigh(slug, loaded, report, specimen = new Set()) {
  const own = loaded.filter(([name]) => !specimen.has(name));
  const total = own.reduce((sum, [, size]) => sum + size, 0), limit = slug ? LIMITS.view : LIMITS.start;
  if (total > limit) report('weight', file(slug), total + ' bytes before a choice, the limit is ' + limit);
  // The bar and the view are set in two faces of Selenium UI. They count for the bytes and are no style of the family.
  const fonts = own.filter(([name]) => name.endsWith('.woff2') && !/^assets\/(?:none|fonts\/SeleniumUI-(?:Regular|Semibold))\.woff2$/.test(name));
  if (slug && fonts.length > 1) report('weight', file(slug), 'more than one style before a choice: ' + fonts.map(([name]) => name));
}

// The files that the specimen asks for by itself: the page is opened with the script of the view taken out.
const quiet = new WeakMap();
async function specimenFiles(browser, files, slug, width) {
  if (!quiet.has(files)) quiet.set(files, new Map());
  const known = quiet.get(files), key = slug + ' ' + width;
  if (!known.has(key)) known.set(key, (async () => {
    const context = await browser.newContext({viewport:{width,height:850}, offline:true, serviceWorkers:'block'}), asked = new Set();
    try {
      await context.route('**/*', route => {
        const name = decodeURIComponent(new URL(route.request().url()).pathname.slice(1)), path = files.get(name);
        if (!path) return route.abort();
        if (!/^(assets|type)\//.test(name)) asked.add(name);
        return name === 'assets/showcase.js' ? route.fulfill({body:'', contentType:'text/javascript'}) : route.fulfill({path});
      });
      const page = await context.newPage();
      await page.goto(origin + '/' + file(slug), {waitUntil:'networkidle'});
      await page.evaluate(() => document.fonts.ready.then(() => 0));
      return asked;
    } finally {
      await context.close();
    }
  })());
  return known.get(key);
}

export async function check(browser, files, slug, width, colorScheme, report) {
  const context = await browser.newContext({viewport:{width,height:850}, colorScheme,
    offline:true, serviceWorkers:'block', acceptDownloads:false});
  try {
    context.setDefaultTimeout(5000);
    const loaded = [];
    await context.routeWebSocket('**/*', socket => {
      report('network', 'WebSocket', 'blocked');
      socket.close();
    });
    await context.route('**/*', async route => {
      const url = new URL(route.request().url());
      const path = files.get(decodeURIComponent(url.pathname.slice(1)));
      if (url.origin !== origin || !path || route.request().method() !== 'GET') {
        report('network', url.pathname, 'blocked');
        return route.abort();
      }
      loaded.push([decodeURIComponent(url.pathname.slice(1)), statSync(path).size]);
      await route.fulfill({path, headers:{
        'Content-Security-Policy': "default-src 'none'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; font-src 'self'; connect-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'",
        'X-DNS-Prefetch-Control':'off',
      }});
    });
    const page = await context.newPage();
    page.on('pageerror', e => report('script', 'page', e.message));
    let broken = false;  // A font that is taken away on purpose is an error of the browser, not of the page.
    page.on('console', msg => { if (msg.type() === 'error' && !(broken && /ERR_FAILED/.test(msg.text()))) report('console', 'page', msg.text()); });
    await page.goto(origin + '/' + file(slug));
    const evaluate = await measurements(context, page);
    await navigation(evaluate,files,slug,report);
    const audit = (told = report) => scan(evaluate, 'https://fonts.impossibleos.co/' + (slug ? slug + '/' : ''), told);
    if (slug) await page.waitForFunction(() => /^You see /.test(
      document.getElementById('ifv')?.shadowRoot.querySelector('[data-ifv=state]').textContent));
    weigh(slug, loaded, report, slug ? await specimenFiles(browser, files, slug, width) : undefined);  // Before the audit, which reads the style sheets again.
    const evidence = await audit();
    await exercise(page, slug, () => audit(), evaluate, report);
    broken = slug === 'argon';
    await states(page, slug, width, audit, report);
    return evidence;
  } finally {
    await context.close();
  }
}

export function verify(results) {
  const remaining = new Set();
  for (const slug of ['', ...catalogue]) {
    for (const variant of ['360 light','360 dark','1280 light','1280 dark'])
      remaining.add(file(slug) + ' ' + variant);
  }
  for (const key of results) assert(remaining.delete(key), 'duplicate or unexpected result ' + key);
  assert.equal(remaining.size, 0, 'missing result ' + [...remaining][0]);
}

export async function audit(path, run = check, timeout = 180000) {
  const files = inventory(path), results = [];
  let failures = 0, interrupted = false, browser;
  const stop = () => { interrupted = true; void browser?.close(); };
  const signals = ['SIGINT','SIGTERM','SIGHUP'];
  for (const signal of signals) process.on(signal, stop);
  try {
    browser = await chromium.launch({handleSIGINT:false, handleSIGTERM:false, handleSIGHUP:false});
    const views = ['', ...slugs].flatMap(slug => [360,1280].flatMap(width => ['light','dark'].map(theme => [slug,width,theme])));
    const lane = async () => {
      for (let view; !interrupted && (view = views.shift());) await one(...view);
      assert(!interrupted, 'interrupted');
    };
    const one = async (slug, width, theme) => {
      const key = [file(slug),width,theme].join(' ');
      const report = (rule, target, detail) => {
        failures++;
        console.error(JSON.stringify([key,rule,target,String(detail).slice(0,600)]));
      };
      let timer;
      try {
        const measured = await Promise.race([run(browser, files, slug, width, theme, report),
          new Promise((_, reject) => { timer = setTimeout(() => reject(Error('timeout')), timeout); })]);
        assert(!interrupted && browser.isConnected(), 'interrupted or browser closed');
        assert(measured?.engine === 'axe-core' && measured.passes > 0, 'missing axe measurement');
        const actual = [measured.path.slice(1),measured.width,measured.theme].join(' ');
        assert.equal(actual,key,'wrong measurement');
        results.push(actual);
        console.log(key);
      } catch (error) {
        if (!interrupted) report('audit', 'page', error.message);
        interrupted = true;  // The other lane ends too, and its page closes with the browser.
        throw error;
      } finally {
        clearTimeout(timer);
      }
    };
    await Promise.all([lane(), lane()]);
    verify(results);
    assert.equal(failures, 0, failures + ' accessibility failures');
    console.log(results.length + ' combinations passed');
  } finally {
    await browser?.close();
    for (const signal of signals) process.off(signal, stop);
  }
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  assert.equal(process.argv.length, 3, 'usage: node tools/site/audit.mjs site');
  await audit(process.argv[2]);
}

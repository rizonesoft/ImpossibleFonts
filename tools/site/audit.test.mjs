import assert from 'node:assert/strict';
import { cpSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { chromium } from 'playwright-core';
import { LIMITS, audit, check, inventory, verify, weigh } from './audit.mjs';

test('reject partial or repeated evidence', () => {
  assert.throws(() => verify([]), /missing result/);
  assert.throws(() => verify(['index.html 360 dark','index.html 360 dark']), /duplicate/);
  assert.throws(() => verify(['index.html 320 dark']), /unexpected/);
});

test('reject unsafe paths, missing and extra pages before launching', t => {
  const root = mkdtempSync(join(tmpdir(), 'site-test-'));
  t.after(() => rmSync(root,{recursive:true,force:true}));
  symlinkSync(process.cwd(), join(root,'link'));
  assert.throws(() => inventory(root), /unsafe entry/);
  assert.throws(() => inventory(join(root,'link','site')), /unsafe directory/);
  assert.throws(() => inventory('site/../site'), /traversal/);
  assert.throws(() => inventory('site/index.html'), /unsafe directory/);
  rmSync(join(root,'link'));
  assert.throws(() => inventory(root), /missing or extra/);
  cpSync('site', root, {recursive:true});
  writeFileSync(join(root,'extra.html'),'');
  assert.throws(() => inventory(root), /missing or extra/);
});

test('shutdown after loss, timeout and interruption, then retry', async () => {
  for (const error of ['closed','timeout','interrupted']) {
    let instance;
    await assert.rejects(audit('site', async browser => {
      instance = browser;
      if (error === 'closed') await browser.close();
      if (error === 'timeout') await new Promise(resolve => browser.once('disconnected', resolve));
      if (error === 'interrupted') process.emit('SIGTERM');
    }, error === 'timeout' ? 500 : undefined), new RegExp(error));
    assert.equal(instance.isConnected(),false);
  }
  const browser = await chromium.launch();
  try {
    const issues = [];
    await check(browser,inventory('site'),'barium',360,'dark',(...args) => issues.push(args));
    assert.deepEqual(issues,[]);
    assert.deepEqual(browser.contexts(),[]);
  } finally {
    await browser.close();
  }
});

test('rendered mutations identify the intended rule and element', async t => {
  const root = mkdtempSync(join(tmpdir(), 'site-test-'));
  t.after(() => rmSync(root,{recursive:true,force:true}));
  cpSync('site',root,{recursive:true});
  const files = inventory(root), path = files.get('barium/index.html');
  const source = readFileSync(path,'utf8');
  const browser = await chromium.launch();
  try {
    for (const [bad,rule,target] of [
      [source.replace('<body>','<body><input id="unlabelled">'),'label','#unlabelled'],
      [source.replace('contenteditable>', 'tabindex="-1" contenteditable>'), 'tab-order', 'textbox'],
      [source.replace('</style>', '@media(prefers-color-scheme:light){h1{color:#eee;background:white}}</style>'),'color-contrast','h1'],
      [source.replace('</style>', 'a:focus-visible{outline:none}</style>'),'keyboard','a[href'],
      [source.replace('</style>', '@media(max-width:400px){body{width:600px}}</style>'),'page-width','html'],
      [source.replace('<main>', '<main><div id="cut" style="width:4px;overflow:hidden;white-space:nowrap">Long text</div>'),'clipping','#cut'],
      [source.replace('rel="canonical"', 'rel="other"'),'metadata','canonical'],
    ]) {
      assert.notEqual(bad,source);
      writeFileSync(path,bad);
      const faults = [];
      await check(browser,files,'barium',360,'light',(...args) => faults.push(args));
      assert(faults.some(([id,el]) => id === rule && el.includes(target)), JSON.stringify([rule,faults]));
    }
  } finally {
    await browser.close();
  }
});

test('open menu, empty search, failed font, zoom and motion are looked at', async t => {
  const root = mkdtempSync(join(tmpdir(), 'site-test-'));
  t.after(() => rmSync(root,{recursive:true,force:true}));
  cpSync('site',root,{recursive:true});
  const files = inventory(root), browser = await chromium.launch();
  const faint = selector => selector + '{color:#eee!important;background:white!important}';
  try {
    for (const [slug,css,rule,state] of [
      ['','.ptable details[open] a, .ptable details[open] a *'.split(', ').map(faint).join(''),'color-contrast','open menu'],
      ['',faint('body:has(article.card):not(:has(article.card:not([hidden]))) #hits'),'color-contrast','empty search'],
      ['argon','','color-contrast','failed font'],
      ['barium','@media(min-width:639px) and (max-width:641px){' + faint('h1') + '}','color-contrast','zoom 200 percent'],
      ['barium','h1{transition:color 1s!important}','motion','reduced motion'],
    ]) {
      const path = files.get((slug ? slug + '/' : '') + 'index.html'), source = readFileSync(path,'utf8');
      const sheet = files.get('assets/showcase.css'), style = readFileSync(sheet,'utf8');
      const bad = source.replace('</head>', '<style>' + css + '</style></head>');
      writeFileSync(path,bad);
      if (slug === 'argon') writeFileSync(sheet, style + faint('[data-ifv="state"]:has(~ [data-ifv="retry"]:not([hidden])), [data-ifv="retry"]'));
      try {
        const faults = [];
        await check(browser,files,slug,1280,'light',(...args) => faults.push(args));
        assert(faults.some(([id,,detail]) => id === rule && String(detail).includes(state)), JSON.stringify([rule,state,faults]).slice(0,1500));
      } finally {
        writeFileSync(path,source);
        writeFileSync(sheet,style);
      }
    }
  } finally {
    await browser.close();
  }
});

test('weight before a choice', () => {
  const faults = (...args) => { const found = []; weigh(...args, (...fault) => found.push(fault)); return found; };
  assert.deepEqual(faults('', [['index.html', LIMITS.start]]), []);
  assert.equal(faults('', [['index.html', LIMITS.start], ['a.css', 1]])[0][0], 'weight');
  const weight = (loaded, specimen) => { const found = []; weigh('argon', loaded, (...fault) => found.push(fault), new Set(specimen)); return found.length; };
  assert.equal(weight([['argon/f/a.woff2', LIMITS.view], ['argon/f/b.woff2', LIMITS.view]], ['argon/f/b.woff2']), 0);
  assert.equal(weight([['type/argon/a.woff2', LIMITS.view], ['assets/showcase.js', 1]]), 1);
  assert.equal(weight([['type/argon/a.woff2', 1], ['type/argon/b.woff2', 1]]), 1);
  assert.equal(weight([['argon/f/a.woff2', 1], ['argon/f/b.woff2', 1], ['assets/none.woff2', 1]]), 1);
  assert.equal(weight([['argon/f/a.woff2', 1], ['assets/none.woff2', 1]]), 0);
});

test('a skipped scan cannot count as a result', async () => {
  await assert.rejects(audit('site', async () => {}), /measurement/);
});

test('browser regressions are reported against their actual controls', async t => {
  const dir = mkdtempSync(join(tmpdir(), 'specimen-'));
  t.after(() => rmSync(dir,{recursive:true,force:true}));
  cpSync('site',dir,{recursive:true});
  const files = inventory(dir), browser = await chromium.launch();
  try {
    for (const [slug,from,to,rule,target,other] of [
      ['','&quot;Terminal&quot;=&quot;Bismuth&quot;','&quot;Terminal&quot;=&quot;Tellurium Mono&quot;','clipboard','#reg'],
      ['barium','/download/barium.zip','/download/gold.zip','download','barium.zip'],
      ['barium','/download/barium.zip','/unpublished/barium.zip','download','barium.zip'],
      ['barium','</body>', '<a href="https://github.com/rizonesoft/ImpossibleFonts/releases/latest/download/barium.zip">Download</a></body>','download','barium.zip'],
      ['barium','href="../"','href="../../missing.html"','navigation','../../missing.html'],
      ['barium','href="../"','href="../#missing"','navigation','../#missing'],
      ['barium','<body>', '<body><script>Object.defineProperty(window,"axe",{value:{run:()=>({violations:[]})}})</script><input id="missing">','label','#missing'],
      ['argon','<body>', '<body><script>document.addEventListener("keydown",e=>{if(e.key==="Tab" && document.activeElement.tagName==="A")e.preventDefault()})</script>','keyboard','#wt'],
      ['argon-narrow',"more.addEventListener('click'", "more.addEventListener('unused'",'pagination','#more'],
      ['calcium',"e.addEventListener('input',show)", "e.addEventListener('unused',show)",'sample','#on'],
      ['molybdenum','.s{font-family:"Molybdenum"', '.s{font-family:"Arial"','symbol-font','#t .tile .s'],
      ['molybdenum','.ly{position:absolute;', '#win .ctrlx .mk{font-family:Arial}.ly{position:absolute;','symbol-font','.ctrlx'],
      ['molybdenum','</style>', '.layerdemo figure:last-child .mk{font-family:Arial}</style>','symbol-font','.layerdemo'],
      ['indium','e.style.fontWeight=w','e.style.fontWeight=402','weight','#ed'],
      ['indium','</style>', '#btxt[style*="401"]{height:3px;overflow:hidden}</style>', 'clipping','#btxt'],
      ['boron',"addEventListener('focusin',preview)", "addEventListener('unused',preview)",'preview','#zoom'],
      ['','<main>', '<main><section><h2>Open points</h2></section>', 'roadmap','h2'],
      ['','<main>', '<style>@font-face{font-family:Whole;src:url(type/neodymium/NeodymiumSC-VF.woff2)}</style><main><p style="font-family:Whole">a</p>', 'weight','index.html'],
      ['barium',"  host.dataset.ready = 'yes';", "  new FontFace('Whole', 'url(../type/neodymium/NeodymiumSC-VF.woff2)').load();", 'weight','barium/index.html','assets/showcase.js'],
      ['argon',"  host.dataset.ready = 'yes';", "  new FontFace('Two', 'url(../type/argon/Argon-BoldItalic.woff2)').load();", 'weight','argon/index.html','assets/showcase.js'],
    ]) {
      const path = files.get(other ?? (slug ? slug + '/' : '') + 'index.html');
      const source = readFileSync(path,'utf8');
      assert(source.includes(from), slug + ' fixture ' + from);
      writeFileSync(path,source.replace(from,to));
      const issues = [];
      try {
        await check(browser,files,slug,360,'light',(...args) => issues.push(args));
      } finally {
        writeFileSync(path,source);
      }
      assert(issues.some(([id,el]) => id === rule && el.includes(target)), JSON.stringify([slug,rule,issues]).slice(0,500));
    }
  } finally {
    await browser.close();
  }
});

test('missing pagination and empty-only clipping cannot disappear between scans', async t => {
  const dir = mkdtempSync(join(tmpdir(), 'state-check-'));
  t.after(() => rmSync(dir,{recursive:true,force:true}));
  cpSync('site',dir,{recursive:true});
  const files = inventory(dir), browser = await chromium.launch();
  try {
    for (const slug of ['argon-narrow','sulfur-symbol','molybdenum']) {
      const pagination = slug === 'argon-narrow';
      const path = files.get(slug + '/index.html'), source = readFileSync(path,'utf8');
      const fault = pagination ? '#more{display:none}' : 'body:has(#t:empty) #cnt{height:2px;overflow:hidden}';
      writeFileSync(path,source.replace('</style>',fault + '</style>'));
      const issues = [];
      await check(browser,files,slug,360,'light',(...args) => issues.push(args));
      t.assert.ok(issues.some(([rule,el]) => pagination ? rule === 'pagination' && el === '#more'
        : rule === 'clipping' && el === '#cnt'),JSON.stringify([slug,issues]));
    }
  } finally {
    await browser.close();
  }
});

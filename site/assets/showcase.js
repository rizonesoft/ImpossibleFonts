// The search, the table and the sample document of the start page, and the family view of each specimen page.
// The visitor's text stays in the page and is only ever written as text.
(() => {
  'use strict';
  const by = id => document.getElementById(id);
  const make = (tag, text, props) => Object.assign(document.createElement(tag), text === undefined ? {} : {textContent: text}, props);

  // A name that no computer has. When it is answered, the computer answers every name, and nothing can be told.
  const NOBODY = 'Impossible Nobody 7f3a91';
  const local = async (name, label) => {
    const face = new FontFace(label, `local("${name.replace(/["\\]/g, '')}")`);
    await face.load();
    document.fonts.add(face);
    return face;
  };
  let honest;
  const canTell = () => honest ??= local(NOBODY, 'W-nobody').then(() => false, () => true);

  // Table: the panel shows the family under the pointer or the focus, and the menu closes as menus do.
  const table = document.querySelector('.ptable');
  if (table) {
    const show = table.querySelector('.show'), parts = name => show.querySelector('.' + name);
    const tell = tile => {
      const slug = tile.dataset.family, card = by(slug);
      if (!card) return;
      const signs = card.querySelector('.sample.fixed');
      parts('big').textContent = signs ? signs.textContent.trim().slice(0, 16) : 'Handgloves 28';
      parts('big').style.fontFamily = `'T-${slug}'`;
      parts('who').textContent = card.querySelector('h3').textContent;
      parts('for').textContent = card.querySelector('.sub').textContent;
    };
    for (const kind of ['pointerover', 'focusin'])
      table.addEventListener(kind, event => {
        const tile = event.target.closest('[data-family]');
        if (tile) tell(tile);
      });
    tell(table.querySelector('[data-family="selenium-ui"]'));
    const menus = table.querySelectorAll('details');
    const close = (menu, back) => {
      if (!menu.open) return;
      menu.open = false;
      if (back) menu.querySelector('summary').focus();
    };
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape') menus.forEach(menu => close(menu, true));
    });
    document.addEventListener('pointerdown', event => {
      menus.forEach(menu => { if (!menu.contains(event.target)) close(menu, true); });
    });
    menus.forEach(menu => menu.addEventListener('focusout', event => {
      if (event.relatedTarget && !menu.contains(event.relatedTarget)) close(menu, false);
    }));
  }

  // Search over the names of the families and of the Windows fonts.
  // A specimen may use the same names, so this part belongs to the page with the table.
  const find = table && by('find');
  if (find) {
    const cards = [...document.querySelectorAll('article.card')];
    const text = new Map(cards.map(card => [card, card.querySelector('.head').textContent.toLowerCase()]));
    const search = () => {
      const words = find.value.toLowerCase().split(/\s+/).filter(Boolean);
      let hits = 0;
      for (const card of cards) {
        const hit = words.every(word => text.get(card).includes(word));
        card.hidden = !hit;
        hits += hit;
      }
      for (const group of document.querySelectorAll('.group'))
        group.hidden = ![...group.nextElementSibling.children].some(card => !card.hidden);
      by('hits').textContent = !words.length ? '' : hits ? `${hits} ${hits === 1 ? 'family' : 'families'}` : 'No family has this name.';
      by('clear').hidden = !words.length;
    };
    const clear = () => { find.value = ''; search(); };
    find.addEventListener('input', search);
    by('clear').addEventListener('click', () => { clear(); find.focus(); });
    const follow = () => {
      let name;
      try { name = decodeURIComponent(location.hash.slice(1)); } catch { return; }
      const card = cards.find(one => one.id === name);
      if (!card) return;
      if (card.hidden) clear();
      card.scrollIntoView();
      // Firefox may still scroll by itself after this event, to where the page was before the search was cleared.
      requestAnimationFrame(() => card.scrollIntoView());
      // Fonts that arrive now move the cards. Go there again, unless the visitor has moved on by then.
      if (document.fonts.status !== 'loading') return;
      const asked = location.hash, stop = new AbortController();
      for (const kind of ['wheel', 'keydown', 'pointerdown', 'touchmove'])
        addEventListener(kind, () => stop.abort(), {signal: stop.signal, passive: true});
      document.fonts.ready.then(() => {
        if (!stop.signal.aborted && location.hash === asked && !card.hidden) card.scrollIntoView();
        stop.abort();
      });
    };
    addEventListener('hashchange', follow);
    search();
    if (location.hash) follow();
  }

  // The sample document in our families, or in the fonts that this computer gives for the Windows names.
  const windows = table && by('windows');
  if (windows) {
    const sheet = document.querySelector('.doc-sample'), state = by('windows-state');
    const lines = [...sheet.querySelectorAll('[data-windows]')];
    windows.hidden = false;
    windows.addEventListener('click', async () => {
      const on = windows.getAttribute('aria-pressed') !== 'true';
      windows.setAttribute('aria-pressed', on);
      windows.textContent = on ? 'Show the Impossible OS fonts' : 'Show the fonts of this computer';
      for (const line of lines) line.querySelector('small').textContent = line.dataset.windows;
      sheet.classList.toggle('windows', on);
      if (!on) { state.textContent = 'You see the Impossible OS families.'; return; }
      const sure = await canTell();
      let missing = 0;
      await Promise.all(lines.map(async (line, number) => {
        const label = line.querySelector('small'), name = line.dataset.windows;
        let there = false;
        try { if (sure) { await local(name, `W-${number}`); there = true; } } catch { /* The name is not on this computer. */ }
        if (windows.getAttribute('aria-pressed') !== 'true') return;
        missing += !there;
        label.textContent = there ? `${name}, from this computer` : `${name} is not on this computer, so the Impossible OS family stays`;
      }));
      if (windows.getAttribute('aria-pressed') === 'true')
        state.textContent = missing === lines.length ? 'This computer has none of these fonts.' : 'You see the fonts that this computer gives for the names.';
    });
  }

  // The family view.
  // It stands in a shadow root, so its styles and names and those of the specimen never meet.
  const host = by('ifv'), view = host?.shadowRoot;
  if (!view) return;
  const data = JSON.parse(view.querySelector('script[type="application/json"]').textContent);
  const part = name => view.querySelector(`[data-ifv="${name}"]`);
  const input = part('text'), out = part('out'), over = part('over'), style = part('style'), size = part('size');
  const say = (name, text) => { part(name).textContent = text; };
  const megabytes = bytes => `${(bytes / 1e6).toFixed(1)} MB`;
  const loaded = new Map();
  const signs = /[\uE000-\uF8FF]/.test(data.sample);
  const context = document.createElement('canvas').getContext('2d');
  let wanted = 0, shown = null, theirs = null;

  // A letter that a font lacks is drawn by the last font of the list, in which each letter is seven em wide.
  const blank = new FontFace('IFV-none', `url(${JSON.stringify(data.none)})`);
  const ready = blank.load().then(face => document.fonts.add(face));
  const measure = (family, text) => {
    context.font = `100px '${family}', 'IFV-none'`;
    return context.measureText(text).width;
  };
  const lacks = (family, letter) => !/^[\s\p{M}\p{Cf}]$/u.test(letter) && measure(family, letter) >= 600;

  const write = () => {
    const text = input.value || data.sample;
    out.replaceChildren();
    let missing = 0, run = '';
    const flush = () => { if (run) out.append(run); run = ''; };
    for (const letter of text) {
      if (shown && lacks(shown.family, letter)) {
        flush();
        out.append(make('mark', letter, {title: 'Not in this font'}));
        missing++;
      } else run += letter;
    }
    flush();
    say('missing', missing ? `${missing} ${missing === 1 ? 'letter is' : 'letters are'} not in this font and marked.` : '');
    over.textContent = text;
    const px = `${size.value}px`;
    for (const box of [out, over]) box.style.fontSize = px;
    say('px', px);
    compare();
  };

  const settings = one => (one.axes || []).map(axis => `"${axis.tag}" ${part('axes').querySelector(`[data-axis="${axis.tag}"]`)?.value ?? axis.value}`).join(', ');
  const dress = one => {
    out.style.fontFamily = `'${one.family}'`;
    // The field shows plain letters. Chromium draws signs for private use in the first font alone, so they get one of their own.
    input.style.fontFamily = `${signs ? `'${one.family}-signs', ` : ''}system-ui, '${one.family}'`;
    out.style.fontVariationSettings = settings(one) || 'normal';
  };

  const load = one => {
    if (!loaded.has(one)) {
      one.family = `IFV-${data.styles.indexOf(one)}`;
      const face = new FontFace(one.family, `url(${JSON.stringify(one.file)})`);
      const faces = [face];
      if (signs) faces.push(new FontFace(`${one.family}-signs`, `url(${JSON.stringify(one.file)})`, {unicodeRange: 'U+E000-F8FF'}));
      const work = Promise.all(faces.map(each => each.load())).then(() => { for (const each of faces) document.fonts.add(each); });
      loaded.set(one, work);
      work.catch(() => loaded.delete(one));
    }
    return loaded.get(one);
  };

  const choose = async (one, asked) => {
    const mine = ++wanted;
    part('retry').hidden = part('heavy').hidden = true;
    part('axes').replaceChildren(...(one.axes || []).map(axis => {
      const label = make('label', `${axis.name} `), slider = make('input', undefined, {type: 'range', min: axis.min, max: axis.max, step: (axis.max - axis.min) / 200 || 1});
      const number = make('output', String(axis.value));
      slider.value = axis.value;
      slider.dataset.axis = axis.tag;
      slider.addEventListener('input', () => { number.textContent = String(Math.round(slider.value * 100) / 100); if (shown === one) { dress(one); compare(); } });
      label.append(slider, number);
      return label;
    }));
    offer(one);
    if (one.heavy && !asked && !loaded.has(one)) {
      say('state', `${one.label} is not loaded yet.`);
      part('heavy').textContent = `Load ${one.label}, ${megabytes(one.bytes)}`;
      part('heavy').hidden = false;
      return;
    }
    say('state', `Loading ${one.label}`);
    try {
      await Promise.all([load(one), ready]);
      if (mine !== wanted) return;
      shown = one;
      dress(one);
      write();
      say('state', `You see ${one.label}.`);
    } catch {
      if (mine !== wanted) return;
      say('state', `${one.label} could not be loaded.`);
      part('retry').hidden = false;
    }
  };
  const current = () => data.styles[style.value];

  // The font that this computer gives for a Windows name, laid over the family.
  const offer = one => {
    part('windows').replaceChildren(...(one.windows || []).map(name => make('option', name, {value: name})));
    part('overlay').hidden = !(one.windows || []).length;
    drop();
  };
  const drop = () => {
    theirs = null;
    over.hidden = true;
    part('lay').setAttribute('aria-pressed', 'false');
    say('difference', '');
  };
  const compare = () => {
    if (!theirs || !shown) return;
    const text = input.value || data.sample, letters = [...new Set(text)];
    if (letters.some(letter => lacks(theirs.family, letter))) {
      say('difference', `The font your computer gives for ${theirs.name} lacks a letter of this text, so no difference is shown.`);
      return;
    }
    if (letters.some(letter => lacks(shown.family, letter))) {
      say('difference', `${data.name} lacks a letter of this text, so no difference is shown.`);
      return;
    }
    if ((shown.axes || []).length) { say('difference', 'Choose a style without axes to see the difference in width.'); return; }
    const width = family => Math.max(...text.split('\n').map(line => measure(family, line)));
    const change = (width(shown.family) / width(theirs.family) - 1) * 100;
    say('difference', Math.abs(change) < 0.005 ? `Both are equally wide in this text.`
      : `${data.name} is ${Math.abs(change).toFixed(2)} percent ${change > 0 ? 'wider' : 'narrower'} here, kerning included, than the font your computer gives for ${theirs.name}.`);
  };
  part('lay').addEventListener('click', async () => {
    if (theirs) { drop(); return; }
    const name = part('windows').value, mine = wanted;
    if (!await canTell()) { say('difference', 'This computer answers every font name, so the font cannot be told.'); return; }
    try {
      const family = `W-${name}`;
      await local(name, family);
      if (mine !== wanted || part('windows').value !== name) return;
      theirs = {name, family};
      over.style.fontFamily = `'${family}'`;
      over.hidden = false;
      part('lay').setAttribute('aria-pressed', 'true');
      compare();
    } catch {
      if (mine === wanted) say('difference', `This computer has no font with the name ${name}. You see ${data.name} alone.`);
    }
  });
  part('windows').addEventListener('change', drop);

  part('all').addEventListener('click', event => {
    const list = part('every'), open = list.hidden;
    list.hidden = !open;
    event.target.setAttribute('aria-expanded', open);
    if (!open || list.children.length) return;
    for (const one of data.styles) {
      if (one.heavy) continue;
      const row = make('li'), line = make('span', data.word, {className: 'ifv-line'});
      row.append(make('span', one.label, {className: 'ifv-name'}), line);
      list.append(row);
      load(one).then(() => { line.style.fontFamily = `'${one.family}'`; row.dataset.done = 'yes'; }, () => { row.dataset.done = 'no'; line.textContent = 'could not be loaded'; });
    }
  });
  for (const button of view.querySelectorAll('[data-script]'))
    button.addEventListener('click', () => { input.value = button.dataset.sample; write(); });
  style.addEventListener('change', () => choose(current()));
  part('retry').addEventListener('click', () => choose(current(), true));
  part('heavy').addEventListener('click', () => choose(current(), true));
  input.addEventListener('input', write);
  size.addEventListener('input', write);
  part('reset').addEventListener('click', () => {
    input.value = data.sample;
    size.value = 32;
    style.value = data.start;
    choose(current());
  });
  host.dataset.ready = 'yes';
  input.value = data.sample;
  style.value = data.start;
  choose(current());
})();

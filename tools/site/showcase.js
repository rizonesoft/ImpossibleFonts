// The search, the table and the sample document of the start page, and the family view of each specimen page.
// The visitor's text stays in the page and is only ever written as text.
(() => {
  'use strict';
  const by = id => document.getElementById(id);
  const make = (tag, text, props) => Object.assign(document.createElement(tag), text === undefined ? {} : {textContent: text}, props);

  // A name that no computer has. When it is answered, the computer answers every name, and nothing can be told.
  const NOBODY = 'Impossible Nobody 7f3a91';
  const answers = new Map();  // A font of this computer is taken once, however often it is shown.
  const local = (name, label) => {
    if (!answers.has(label)) {
      const face = new FontFace(label, `local("${name.replace(/["\\]/g, '')}")`);
      answers.set(label, face.load().then(() => { document.fonts.add(face); return face; }));
      answers.get(label).catch(() => answers.delete(label));
    }
    return answers.get(label);
  };
  let honest;
  const canTell = () => honest ??= local(NOBODY, 'W-nobody').then(() => false, () => true);

  // Whether a font draws these letters as the default font does, which a browser may give for a name that it does not know.
  const asDefault = (family, text) => {
    const letters = [...new Set(`${text}Handgloves`)].slice(0, 40).join('');
    const draw = name => {
      const canvas = make('canvas', undefined, {width: 1800, height: 90}), pen = canvas.getContext('2d', {willReadFrequently: true});
      pen.font = `40px '${name}'`;
      pen.fillText(letters, 4, 60);
      return [pen.measureText(letters).width, pen.getImageData(0, 0, 1800, 90).data];
    };
    const [width, one] = draw(family), [plain, two] = draw(NOBODY);
    if (Math.abs(width - plain) > 0.05) return false;
    let ink = 0, other = 0;
    for (let at = 3; at < one.length; at += 4) {
      ink += one[at] > 0 || two[at] > 0;
      other += Math.abs(one[at] - two[at]) > 64;
    }
    return other <= ink / 100;
  };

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
    // A tile under an open menu can be neither clicked nor reached by a key, also when a strip of it shows.
    menus.forEach(menu => menu.addEventListener('toggle', () => {
      const list = menu.querySelector('ul').getBoundingClientRect();
      for (const tile of table.querySelectorAll('.t')) {
        const box = tile.getBoundingClientRect();
        tile.inert = menu.open && !tile.contains(menu) && box.left < list.right && box.right > list.left
          && box.top < list.bottom && box.bottom > list.top;
      }
    }));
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
    // A new address clears the search first. A name that this page does not have leads to the table.
    const follow = () => {
      if (find.value) clear();
      if (location.hash.length < 2) return;
      let name = '';
      try { name = decodeURIComponent(location.hash.slice(1)); } catch { /* A broken address is an unknown one. */ }
      const place = name && by(name) || (table.getClientRects().length ? table : find);
      place.scrollIntoView();
      // Firefox may still scroll by itself after this event, to where the page was before the search was cleared.
      requestAnimationFrame(() => place.scrollIntoView());
      // Fonts that arrive now move the cards. Go there again, unless the visitor has moved on by then.
      if (document.fonts.status !== 'loading') return;
      const asked = location.hash, stop = new AbortController();
      for (const kind of ['wheel', 'keydown', 'pointerdown', 'touchmove'])
        addEventListener(kind, () => stop.abort(), {signal: stop.signal, passive: true});
      document.fonts.ready.then(() => {
        if (!stop.signal.aborted && location.hash === asked && !find.value) place.scrollIntoView();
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
        let there = false, plain = false;
        try {
          if (sure) { await local(name, `W-${number}`); there = true; plain = asDefault(`W-${number}`, line.firstChild.textContent); }
        } catch { /* The name is not on this computer. */ }
        if (windows.getAttribute('aria-pressed') !== 'true') return;
        missing += !there;
        label.textContent = plain ? `${name}: this computer gives its default font` : there ? `${name}, from this computer` : `${name} is not on this computer, so the Impossible OS family stays`;
      }));
      if (windows.getAttribute('aria-pressed') === 'true')
        state.textContent = missing === lines.length ? 'This computer has none of these fonts.' : 'You see the fonts that this computer gives for the names.';
    });
  }

  // The family view.
  // It stands in a shadow root, so its styles and names and those of the specimen never meet.
  const host = by('ifv'), view = host?.shadowRoot;
  if (!view) return;
  // The words of the bar and of this view are set in Selenium UI. tools/showcase.py puts its letters here, by weight.
  const FACES = {};
  for (const [weight, letters] of Object.entries(FACES))
    document.fonts.add(new FontFace('SiteUI', Uint8Array.from(atob(letters), sign => sign.charCodeAt(0)), {weight}));
  const data = JSON.parse(view.querySelector('script[type="application/json"]').textContent);
  const part = name => view.querySelector(`[data-ifv="${name}"]`);
  const input = part('text'), out = part('out'), over = part('over'), style = part('style'), size = part('size');
  const say = (name, text) => { part(name).textContent = text; };
  const megabytes = bytes => `${(bytes / 1e6).toFixed(1)} MB`;
  const loaded = new Map();
  const signs = /[\uE000-\uF8FF]/.test(data.sample);
  const context = document.createElement('canvas').getContext('2d');
  let wanted = 0, turn = 0, shown = null, theirs = null, example = data.sample;

  // A letter that a font lacks is drawn by the last font of the list, in which each letter is seven em wide.
  let blank;
  const ready = () => blank ??= new FontFace('IFV-none', `url(${JSON.stringify(data.none)})`).load()
    .then(face => document.fonts.add(face)).catch(error => { blank = undefined; throw error; });
  // A letter with its accents is looked at as one, because a font may have both together and the accent alone not.
  const cut = typeof Intl.Segmenter === 'function' ? new Intl.Segmenter('und', {granularity: 'grapheme'}) : null;
  const clusters = text => cut ? Array.from(cut.segment(text), one => one.segment) : [...text];
  const known = new Map();
  const lacks = (family, letter) => {
    if (/^[\s\p{Cf}\p{Default_Ignorable_Code_Point}]*$/u.test(letter)) return false;
    const key = `${family} ${letter}`;
    if (!known.has(key)) {
      context.font = `100px '${family}', 'IFV-none'`;
      known.set(key, context.measureText(letter).width >= 600);
    }
    return known.get(key);
  };
  // The widest line of the text as the page draws it, axes included.
  const width = (family, settings) => {
    const box = make('div'), line = make('span', input.value || example);
    box.style.cssText = 'position:fixed;width:0;height:0;overflow:hidden;visibility:hidden';
    line.style.cssText = 'position:absolute;white-space:pre;font:400 100px/1 serif;font-synthesis:none;text-rendering:geometricPrecision';
    line.style.fontFamily = `'${family}'`;
    line.style.fontVariationSettings = settings || 'normal';
    box.append(line);
    view.append(box);
    const wide = line.getBoundingClientRect().width;
    box.remove();
    return wide;
  };

  const resize = () => {
    const px = `${size.value}px`;
    for (const box of [out, over]) box.style.fontSize = px;
    say('px', px);
  };
  const write = () => {
    const text = input.value || example;
    out.replaceChildren();
    let missing = 0, run = '';
    const flush = () => { if (run) out.append(run); run = ''; };
    for (const letter of clusters(text)) {
      if (shown && lacks(shown.family, letter)) {
        flush();
        out.append(make('mark', letter, {title: 'Not in this font'}));
        missing++;
      } else run += letter;
    }
    flush();
    say('missing', missing ? `${missing} ${missing === 1 ? 'letter is' : 'letters are'} not in this font and marked.` : '');
    over.textContent = text;
    resize();
    compare();
  };

  const settings = one => (one.axes || []).map(axis => `"${axis.tag}" ${part('axes').querySelector(`[data-axis="${axis.tag}"]`)?.value ?? axis.value}`).join(', ');
  const dress = one => {
    out.style.fontFamily = `'${one.family}'`;
    // The field shows plain letters. Chromium draws signs for private use in the first font alone, so they get one of their own.
    input.style.fontFamily = `${signs ? `'${one.family}-signs', ` : ''}SiteUI, system-ui, '${one.family}'`;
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
      const label = make('label', `${axis.name} `), slider = make('input', undefined, {type: 'range', min: axis.min, max: axis.max, step: axis.step});
      const number = make('output', String(axis.value));
      slider.value = axis.value;
      slider.dataset.axis = axis.tag;
      slider.addEventListener('input', () => { number.textContent = String(Math.round(slider.value * 100) / 100); if (shown === one) { dress(one); compare(); } });
      label.append(slider, number);
      return label;
    }));
    drop();
    part('overlay').hidden = true;  // It returns with the style, so a style that fails is never compared.
    if (one.heavy && !asked && !loaded.has(one)) {
      say('state', `${one.label} is not loaded yet.`);
      part('heavy').textContent = `Load ${one.label}, ${megabytes(one.bytes)}`;
      part('heavy').hidden = false;
      return;
    }
    say('state', `Loading ${one.label}`);
    try {
      await Promise.all([load(one), ready()]);
      if (mine !== wanted) return;
      shown = one;
      dress(one);
      offer(one);
      if (input.value === example) input.value = one.sample ?? data.sample;  // The visitor's own text stays.
      example = one.sample ?? data.sample;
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
  };
  const drop = () => {
    turn++;
    theirs = null;
    over.hidden = true;
    part('lay').setAttribute('aria-pressed', 'false');
    say('difference', '');
  };
  const compare = () => {
    if (!theirs || !shown) return;
    const letters = [...new Set(clusters(input.value || example))];
    if (letters.some(letter => lacks(theirs.family, letter))) {
      say('difference', `The font your computer gives for ${theirs.name} lacks a letter of this text, so no difference is shown.`);
      return;
    }
    if (letters.some(letter => lacks(shown.family, letter))) {
      say('difference', `${data.name} lacks a letter of this text, so no difference is shown.`);
      return;
    }
    if (theirs.plain) {
      say('difference', `Your computer gives its default font for ${theirs.name}, so it cannot be told whether that is the real one. No difference is shown.`);
      return;
    }
    const change = (width(shown.family, settings(shown)) / width(theirs.family) - 1) * 100;
    say('difference', Math.abs(change) < 0.005 ? `Both are equally wide in this text.`
      : `${data.name} is ${Math.abs(change).toFixed(2)} percent ${change > 0 ? 'wider' : 'narrower'} here, kerning included, than the font your computer gives for ${theirs.name}.`);
  };
  part('lay').addEventListener('click', async () => {
    if (theirs) { drop(); return; }
    drop();
    const name = part('windows').value, mine = turn, family = `W-${name}`;
    const sure = await canTell();
    if (mine !== turn) return;
    if (!sure) { say('difference', 'This computer answers every font name, so the font cannot be told.'); return; }
    try {
      await local(name, family);
    } catch {
      if (mine === turn) say('difference', `This computer has no font with the name ${name}. You see ${data.name} alone.`);
      return;
    }
    if (mine !== turn) return;
    theirs = {name, family, plain: asDefault(family, data.sample)};
    over.style.fontFamily = `'${family}'`;
    over.hidden = false;
    part('lay').setAttribute('aria-pressed', 'true');
    compare();
  });
  part('windows').addEventListener('change', drop);

  part('all').addEventListener('click', event => {
    const list = part('every'), open = list.hidden;
    list.hidden = !open;
    event.target.setAttribute('aria-expanded', open);
    if (!open || list.children.length) return;
    for (const one of data.styles) {
      if (one.heavy) continue;
      const row = make('li'), line = make('span', one.sample ?? data.word, {className: 'ifv-line'});
      row.append(make('span', one.label, {className: 'ifv-name'}), line);
      list.append(row);
      load(one).then(() => { line.style.fontFamily = `'${one.family}'`; row.dataset.done = 'yes'; }, () => { row.dataset.done = 'no'; line.textContent = 'could not be loaded'; });
    }
  });
  for (const button of view.querySelectorAll('[data-script]'))
    button.addEventListener('click', () => {
      input.value = button.dataset.sample;
      write();
      // Not every style has these letters. Where the chosen one lacks them, the first that has them takes its place.
      const held = button.dataset.styles?.split(' ');
      if (!held || held.includes(style.value)) return;
      style.value = held[0];
      choose(current());
    });
  style.addEventListener('change', () => choose(current()));
  part('retry').addEventListener('click', () => choose(current(), true));
  part('heavy').addEventListener('click', () => choose(current(), true));
  input.addEventListener('input', write);
  size.addEventListener('input', resize);
  part('reset').addEventListener('click', () => {
    input.value = example = data.sample;
    size.value = 32;
    style.value = data.start;
    choose(current());
  });
  host.dataset.ready = 'yes';
  input.value = data.sample;
  style.value = data.start;
  choose(current());
})();

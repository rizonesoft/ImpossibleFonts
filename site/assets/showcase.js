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
  const FACES = {"400": "d09GMgABAAAAACa4AA8AAAAAXuwAACZbAAEaoAAAAAAAAAAAAAAAAAAAAAAAAAAAGigbuBAch2QGYD9TVEFUSACBNhEICt8Uy1wBNgIkA4UsC4JiAAQgBZAqByAbzVIF3Bi6GeMAYLA+PopyQXraKKomf4P/L8kdYvgrbAMzSYkoEDRjw+Z0kMF11hgtBoMT7vTqraJAdKaX8ZNOaCjYUmbsDY8gYxO6KhoNcTa69EqnP1+mZLqsL06V/ztCY5/k8tBn93y3qrtnPrHGWwCOHG5EnvyHG0KK6P6B32bvf0ARbYyoidVDJZxRaAMmRqE9MdCJ0ThFUWdjzFlb3+Y2V+XCVbu+LO/2o077J9shPclOesAwTPeJJStO2qaUUo7AjhY73ZJ2+0Qw/5s+yM4RzHR+vy3Hn//UytjrdK1W37XitRZEJIg8RCQEkSAhhCAi+aXV/2dTeB3m7oxRriZTRKwbgX9i6EW3pcjNdBMA/T9mDnxzrpuyU/ZJmAG514o0sANU3DVJQQ1IqJfjH9ZkPy5k6SaRhWMsXFoaJjGIoWVz2Pt7m2m7z1/yOeE9mbrkZqwQFo1B55agCzTN3797+/fv02aP5kbk6CwHBKOMZELtae1IOjlwEDqYUWdXSTrAs8NcceUqCCVVgHUqoiqTokndpGhTdH36TB/LltO787S1dEWQOITs3flWbNU4NMGo7g5hwGL0C0lpkiAUpmtUWigGTxJHGGpl+TzO9/rqvxd6fmbo0aKVEhERcUSUust7X/tjOI+TV7uNK4vGeL0lBTADgIQFVoUwkw7BwYHIsQKBAIsoIECYQ845zeTIFnbX3cdrZH3K1aTI+gwDCbI+l7kcWZOBh1KlCwSwAAgo8O/1K58DOgTIpV+CBUu/tXQE5QLcAKZFnSaJwTZf2zkGjbdYcnv50mBWeIFIiBatqSquzthL6W/bVCPlcUqUQgFxqpoxGrpD8rVcwW25hS1idRwJhE+Ve82fx9GkXNqpbovmz9lmqRKkuIGj0u1U2bEBy0wVIyIzH+3dJlHtLIHhKZ6OK0bSpce0Mn5SffbkMqZMZLfNKu4edaaYyiNAWvn1UByLFiuy2BzaW6vxvKiLmz8OkQqAPx2tRU4y2vxG6l1wW+dPCK/OZZtF09wX1e3WotPmoJTjcXoJEVLAre4BgO5YirUHVW4V2TJmlscVSvLAlcUrJQW0gFTu0MGP3mdgRgZUa+gR+mqSXk2sb+AW31K+niUj3/sOL0FQ0YyO82WxXRXLwrjX3loGnmIHGFd5zGzYfALUKmXRyqOm6E70ygZiYE7BbiFohQz+eB4PLFHoK3xOMHfigWBh1FsLIEDt5SislWQJTciN0cmYZ0dVzyxyv/5GOlg5wqlkkz0okw1kE5UbbjuIq+qj3CKgEMO0jZso5qK5oNGHbWubVqQqDhPEh62zSnoXbGrSCVYE5y182AeVpsp1ug3vKiB/a/QGWF4bNgTpVMZv4G08UpenWrpWuvrmBBM+qxST542xZ3VMk/EiVbm+5mNlBZpyayPewSZJVt6r6lKxwpil3ywfkA2+NUK2A3rdvIyoRKtfa3KAcSGJTalJXev39lWiMZlDI9pw/1CFbTEWj+K6Tgnt53H/du40wct693tcTCF795ONvMWvbxhWFnL8s0kaUaIidqOkTdvSYTvaIdqq69Cwoz0XxpgoyXpTEwvie7be84GRrjuKzXPlwrx+PlWjfsM32nFPjkk35ceaAEqwb2fnKx6yqYBWmqzCbYdsg0ZdWQ32GKE1aIJ6te3ptXrje53ucf3VeRPyetqAgTvlSjUr7duQ5Fu0OPF5PHH2Y0nyNLK1N2O7tbbOQkmrj4eKKm6BLjgghr20vaJj9V5qOnnj7dyiGK3yrB2nj9cYCydw887M6mXFWLKynWmMr2QU8nDbHoZRKHB22a5tzgJYdS5HHM3XV9ALtOsZekfbhszy8d1mlNLhCGQ4Rm3MThUfl2BTnQ0gQDCKMHJcww7Zunu6V+16qqxWYoKV8DPzPnx8gntu8Mllcg0MQrzAOhzKRqBA3hqDdfGi2QN5VPEJc4oBCGdMtHNX12mr4/Jk25JRGgESd6jlAo/9x6NnSCdUBdaWA7E4gucVrdN+zoqtBLIxbFZOjkC51+XW9B9nJKlHilSZxQ1sjiDiZaMlohExWOG0V4VSKkqwjI9uhdmfozrFKzz+xETFzSgTYOu4qxGtO9C9xnCYtZ0ThfZ1Wh0TwbcI6hNsYZgTDuSUlGePCouXW7gk3958McVzknoPTwvro+tMoLeRrSE3KfnjkhAFUyJNvrJllo+NKaGIoIjDXWEDSbAxzPtOMKU5hEcR1te4Y8bF+Q22AzuVeMSYdPTsGTtHBzMW1tJqi+CGrv4ez9sSHVN1dIetJslTU9GOq3ZZQLDxekI71W12UlxMkm3hL3GDdmjUguU0J/RS4vi4Oc0LUg2gfibtQTkz/xwlzwpkpjfo6ueNlrYp4FjboKRKUI0kVuzuS53oLcutcdmx/g4Px+W4SAajjC+Zxjwu1aTBlJi1+3+jRKTHrcTR3gObm09eHumMxETPHolP/LVMoJQsu+BLwx7NXGV6TFvgY63InRMGmBh3HWV1tizVZ3orrrvB6j3jl4GlEDwe3rALOs34mYpT9bOfbrj2rS1hy2lkVRb5jkB3fAhzMznX2VDnXX4a7LfxIaY/OCi8gV+3Bk/WIid09sIyr47F2dOTts87o5c0vU82r7avuU9b22v97uJ0ZOfGaBumqrthYUulzLd9k04nZOhszlqLWWlwdjPqAa/I4XK5n6wDaSXq3ArDRhK2vP581dTE9H1uy/oOG3yN64iT+PRTrPW9lATkGjFYveu3gainCa7OzdWUG4FY080sPhDHpTokq+a916c0hsd1ag2gtxam0s6jtvpZG57sfDYErxIZsLY/WHWaE+roBTrfqnuWCQZI2Up6J0D1YG/rL1/wr6ktybO6g4eis7TvmrVle+sEDHLms/AkAQGYqR18hu92R+c6AHWMnwOwKwiwCJQjZ8g7QSBNBlMAzJVZjoABlv/dcCoVGPoIDMgiQoEZtGBZUgWAZQDWJk+aNTtqFKjDcaLImRINp6/rlRkzZwGwHhJ7DnQ4AqsyBVZnw5Ymx0grQclCSIMe5PIVGZNhAcfWY8WBPqfdb8GFK0sUdNaChLMTKY6zNGm8IFCpDODpQBlSBmA5mgCD2qdbhQwiDBMEpmSpQliQQ4JlT40DACwPbOxKgxM36qAN0BgQa8gD38EOYHPuPHjS5wWszdqRk3bmQqsBVl8ZTBPC9GeBREIkoySrYSVE3W8NA8bM3r8zlh1zxmUbHnrpgx8o/QzzCtFPolBm6I//6m4dHHSu5CnavuyFUYInCmuqnl9kBmtfYBbD2PDC4ZVi80ui3Me2/w5dM3ZUSbW6X3pv+v7EeD1MCU0g3vGH67iICG+at8xqbvferBeS8vkL+Zzkc0IsDe3eQ7fy1iLcTkd3CFKyy3LdTRTu4/cXXj7Uj028eej1EX7ZUWUjBIIlGAIEISiRIYoER/BEmkgRJVDGAuny8pBYha4QZK6zrhULUMNGCMxvvM8K6KCkwBeLwNKgQBFGrBVsb/v3FMyCxjC8KdMmTBozbpQEGjwEhUpU4OETaNOtjxgaKQjy+fEXoNYeLTr1GoAGDUGBYuWq1GnUqsteg9CwRZCnSJndajRo1kFIBA0VBLm4SlWqVq9Jux79oMOAgMLYcT4DxwaOC1xq6tKffNQAVTNmzZm334IDFi1ZvssgECYXDN+jOmxespsZF/aPjUK4IQNEy+bQ4CSppLuX9XLlIQhVbqmn5ep78+FrJ3KMd46t9BDCgbZJvQXcfzUSax0z0OnIAljJG/bgo6drRGa4srBt/h+JyOOnEgUQgPJKGwZWgoFA4KHAAiiwGvSKM0KHAZx1KUsxCggsVRggA0GEIJcABQINDAACIIECehDZfVhTz6YSDCwSD2SJUuTgqVtZ2DuwEnue/CRJlav6NjOCvmkxswQ+ed+5BrAheCMDdgQ4UqAQuyRgSxMqRiyKZHRxgoSjCcOShClYKgaqaOkicERKESURAul4AC8A4kTgTTDjb7DgTuAbEEsBJPRA9NXlmwctfs8v2hHvtLvp5mL8VYb5TnZy801XTDa0WqcMhMJwSajOUeTRQXRfFJzWbrog6WqL1b1vi3SgVFpNS4yuZQ7z8ptWlMustLzey9Ku4oC7fmWZbuTlysql7tLiipWVJVFq1ELOtiXy2CtumdP1y9eUN7qLKOeFDbvQ3rhqoLDWKy93C6u3DywYJTRWZ7FmWTgsZ8WKYtF1f5IsFJY5zrkOcx7gOzgWSUbZLH4lFaTV0pZ2tFGslfZlHERB4ssZ27QvRZV01jGHCd3ydDmoK9FJr+SixojW3Koe9GZfxKX0ee6Nad6DFGIu4P7mTBt7RBKkNNrknZgv7bnq/YhSfIjZ1sxcgY7M90JJY6TmC4UVizvUx4VK7qlkArUHrsWBWR6Yzu9EznLofG51ipzj2ox4Q5XGd4KOl8OI5lynsaHA798EGQRjSs5n8a5LcrrWz1atVg8e1nkF0hX4Fq3r3K0UElL09YVuSNvfOjQQi1c2bwm+iaSQn9j2q7iSvgApFKNueo0k+j72kqsiFnf8Hl33E5XRLr8CsUxRc2VDcjqlzvCukni5RaRCc6++cQKwg5ihs11HyVGT+WpZe65ejSF9EwfGvMySMMKkij7v2HDNSAVYdGJe2QXMxy8rLdHJT7T7dsUr8DVapWXIjZS0v2NnZtjlEddSI0JszWLzleXL+7jWmcLpGTr74kydPr9Qnea5Ns68EJBeMlqL989Bol1SgbACo13MSELYs1uf7HLh94eRBT/o93pf4savjam90y4kmYF/wvk0UUIsVkFf1GPo6/0QXW4ehxNdRZJK9tNHxK87hF6xJRQ8USPDxTks1hMzZ2OeVjvb02tMatPExidy/Cp3YPxsN97OjDjVzzJVoES5SsMD4sdHNduDCzRfxfIK8zG/I2R1emKwSZVZkiQI7whodsqAQ3NJXvJpR3eZGrG79g/ib1jAPCK91PFRJxlDt8pUW6a7yr923TUlJ2bopFgpBeUM2//X4MlK3zHhYHlHEyRjDXZBLTbEyWSGyi4hTBpg4ahv52gjrJ3mwqw6zwKK9xnt/orCjmWkyIQzKkfK2tS7xyX+dd6bp6kRb8BVG3SEsFyOErQxgNnExQbwvo7l0GE3+8+aJi/xujGjsgqNJtUsPJnWMIWHh16AfFFa1jDEQjqcfm538SBOTWKAdZxo0hqtev6Ial8bZySqlgrNTZem6UnpVuw5jdCTVkf4y3rXaaeiXZHXlSdKI/44Rjhy7Ir52IHGHPZ/wjSuMZUDHij1g2rl4tTvlfd8dGrHAivq38oJ2yVa5hGodZbnfgAfMFRDdfnNDQ9Y9aNZ0uzU0aeWN6fvj4psEhfwF8mYfTaNmbbAIrtj3rUOGU629dicNyVi798FlnQ8E6RDKoakSq1ZGeVOmCwi5k57wpa6iRFaRHROjBBofa32Wz/mAwfdxaOqLSJtLx8IvfjbcufvhmSrLnwFnbKG1WoIuWw/ONFWUSMsSgdNWgy/QoxFvY1h1aMyqs4Uv5Wxij4uWA6t02odrVTaWFMTa/gF/VSk1cHU+QCcp7SNFsNRurA1o8P7LH0tz9yz7cQhfWLPDcFYsQVpC4EMPMXSiUsyUrL5riWmDfen42sONEJoMoKaEt7MhNimZKqn39f1+9dJonyVLsxsnXhwIsq3Ym6tlIQiCEFi/OoHreieI4CStpmlbGOipNJosC4ANS1KKFE22a1WY/Er+ODGyTlylkSg20TDaThzymaEh2bICrRWEyXs0DtwYLCUzJXsU6umzrS5Q+fTniTu84Wk7QNRsjiqp7U0RnzepHtcZuVKqoxGhy1n4073jmCY2EW2ajbeyRebpdMzktY1DPRQKWdpK8oRaOKSgIY2mFgEAyAutpwg4Hl9LFvdKCEwHVgTW4HSnh+99zTtRtjMzpjN1SIl0CDWUB+kIK4ZcVSPXrreZlW60cH7bRFGWtJBoDCJ9qhxSj1lc8WGegHS/v/jtNHmOhdMvLQPv8FnmSIFrgOXwVYkbSWpO8Rn63TtR775DWSwraPUxurGNjdoNBjxNoR479GeQJPoedTlZY4POwoN92JnIqPdbw+/QLhbz2566unZxMYnxPMPj67m8LG1k623SZZslG5UsJrwtdTdGAYMjilDQ77ecI/41vzc+PErOdF81rNKPHhN+WdUoCWgEddfCWsrvyVDyL0a4RPwT2HPe8NqGnOGl42bhk+Wuk0VuWlTOrfXnDFrGsp0Elbf/o6APQmAGxYXLoWk9+ZUVx7KM8P2KS6c7uVXn7ibrnHBebFmsI5f1s4sXwfV3HedC3saO88Wj6zDYyIphM/KqGtmJU9q+yvZj1/LV8iXuXMA/2sLH3dM6Q/Ht2nrpAgdN3Gc0W+OcBIB3HBnWUNU1ta5wMSDnzb7Huq62alp28gbvERgDXDDj8X2L34Z/OWPCPFz+Onprgb7O+r0zKr4XEFnGueRXoiia9+DMqUueYqUgbO2uqrDf/t5/q35YlWo5Xj8s9NFer7tQ9v8Y4z3gZej4L2BhDeqIhZBSIqq4gHuuARwyxtiF+/Fl3w418btxuRqTmhesdUzab4m+O6Tzl1oR8kNuy8vdRrfCLQpmlSq1EML7mtd4qt78rgkIxTMASkqdsD9jr4kIkq/P1CiQMbaIeXVls3bP21Gntq+4zywigzG0nAtbr/Mgtrwxo7fqi7oB5RL2aHhSKKhPNgbam2S1qdCNu9PRZAubD4kXZiIQDY3x0Ps1h+MTzzpKUJhaZWLe9I7MfG8twi3ulyEPu+BM4Abbn+FPrknbLr9hSs+pQ9HViXnRCODq4LxS+D8M+bxHGNfEiXjRluVTuKo0PTvbxgCBpFZ2T+mT/+7dGZg8lbLjgONj4XpcnKnMuCf1fG1lo49C8UjlwB+I+TDWadKD3J/udekdcicoCsjjJ5REdDl1uVbEU9rzYSGqsk7QY3ps2aBuuR9SLVlWkizCYMBdAhJSR2iL+4aykwdAx4c/XsTLgMOHRVviccAh8JhDaV/SGoF82m3V75cXJ97d7l4PtYE5w4aYNg0fEILW7GgELATG67st6IlKFsBI5dhOK1NHT5OdI6sVYhUxFkRY3qI9yMnidiEf6V3YTWVIvgqZTGHtWKGL6mU6dXKRSlhcTRioEq/Aei8uvfN1Zvmf0/9UIp9cu2C4+9nz1++ce9GsEUiMxmrOpMUYwmvFXQ3O9cCOs260jHh0XujOlf1+lpVwIVEOrL5Wvydpb3pU3UxHFVPHvVi8Tk9d6aX2mtomdUluXnm++ToBJ3pXFmRvFMRWosYQLjdgDlN6L9ilXYPkxbZRPrdSrEsgl3RXZkuQ6gyCMhtCIL9YPbdjKhZePPZU/kXv/xo9KW5LUWHatdjO5lILkr3ztWwrpw9dL2793gb+Kcps6wH1sBP/f1/it99RrR+QBjIqMEui5kLfOPIReGq5OjywkRQsSFVy3EwUn/VFDTVBRd5+S9F41XfvWjsFwuyCiTTjfsDZs3ZjPlG8+8I7wlBXn7f4NygbYCnyNxVvHoBwtW35H5T/Btw75uWiuOPyt/RZh3H2ih6+g3oBus5dmw1GnQo49IzxdC2KLNHFyvlb9Gaz4S3iM9KzzLs49odq8kvNWPIYE3GA45rRjuVFc/+AL0/+rTrS53oqVRjVW8sTG9ap10DlaEzMlsxGVM1Ml7JvX+dVoTEKfsAr4HdEzADuO8lFcVFJwQHONErRWkS512WdalhcfGDvo2PQfHIV3swSTgSyf4rnvJ1Y7oBswcjdNr5+dmhRB5Ffpr9dKTeqI7zlTuiXUaq+iUnD/Me3kuHWcB9J/nzg6EzXyTRomYVZR2z+PH4dRM4KvKAYQZMNqr0k7lVJ3P2hloHvFhkFFeNccJa9O4g0LyOFRbF6PKwfxpgXim82dMQeclQm1LKW+/C8yk8Lg5EvgLkITA1h97X1r0bGqn7+J4/NPiKz/uIDA/x3r2sFY32rJxFRzETKxe6B49fgAkYPX4WZh8ATsIzr/anr4am330HX0T0ntraMnQCC4gPtEdhLN0n0W8pxff17Z+H97cNxG/HeyrUmDWAm5WUJK+O+9+JbXHq2OiBszC3UaPG2jP41kpnZJ1YUfQexjRHYSHEZe8EvRi5jUITnupbaF5tXuBDzYcEVCNqpMTZvb/EMe0QIlWnSHUtNOFZFgbQSpMN4V+NlPrInS3hNqu9q+xhtlyvnMLO6LIkS/O+X6JQUFUT7S+hHkphSawDzQRcBte/wjI4IzFDIpDs/+GOWaXeux8R1eQJfVjNgM0VzL6Q7acErO7CNQ/FiSNajZsQiiWmb85tHteQCZDHE+Ro3h8PDzw6bkmgyONl5Py9b5+YJzptLmz2+ipQ8Fi8IiX01V7QiXoU8Pvaj03Yr01m6Ef6+7U/qrH/VkPBG1NxnW5XvV29vmbjtXXpb4ihUsRg4qkziG5ZonVBWl0emasHLk7GW3hinzrJpFHOuw+0tB9/Vx5dtL33I/roOz6bs91yXwRt/fZqBr2ezd3DZDOlAWswh/93pJt0d/SWgtopyPfpoF0u7WrPaWeWptHqE3PZef3GczL9uo+1xtR6tI4pnlaZCEsbb+mMP9XBH8noyIrvyBmdg3YVnelFkc5+7KBlSkFmThHvqnMjrv3w84redEZWo6kQU6Omrix6x1eZkJaoddJiOkp134ZjkwhVGT59UZ1Zi7Px53SOy7RqwTIYTHVbpf+wBO9PDJwwaD/y+SdoMNGfyC7Q6yL2SdW5hVbl9F/pHNVOQlm48/aPB+e/6gojYjHys/eLMs/xRgpOr7JvaJ9WbDECTy3R0Rr2ZaOt7NjF+owaFQe96SP673fwW5xvow0Yrf7IevFxAeNG3hjv4c383mbEDz9rJy5P53JKGfYtoWHOPVXM7Ko9oQwpCNcTbF8aEyJM/aM+YK0+dKsya70wLXyAl/kx0ZE7yWEnzR3K2cP8JqRmqp7DnUhw+rg7K3wgtSh3faNcxoTjzHEOyA71dMhNpQTm1rekuTrlZQUG38mojvUUUFJj6hp2UtJqY70aKZwIfoMXfMEQ52/bfmZm/iJ7KDr7c85JTukNcWvR/Y2qbsmF8ViLm+sBgbPvLVhyzkaSsbGiDVoZRhqkql+O5JRG2zWCBrF0fivYRJBa6wbEZJAyKfcJDSkrTimOD2F7UiKcyqBEXV2rv5+nMYDvMEss5oaQK1KYKbvI3nqsUVBvTPauUT5D7H2+W8HVPcDZ1r3aPxMzxOQG+1q9MncuVhkjtkzsIfpl1xQkhYRWkTWwoWqsyvCCiSbIvqui8HowoPzXil8rAspfD6ootObcS7GKIjT/aK3eLnCwetgOL9+5Bwe6uuEYd48WN9e+0j/q0cOKdCvVJtKxXq0+6kh1jBw8j0NM/RcRZ39ygdNNJ6dbd+nFDT+HzYqobkXdXBlfG4N6A5qM3uro3u1YEV8MwrgTu9NGRzvVGO18zfmX0Z3797+Tmm14qcbzTaBkTWXvENAZEZ50zx2R4AdJVRmFYMdXpiuZDnabDR29tDzBsa2jR4R50n1sE4PmabU6X//XTw96H7zACBCcnuWCgompYyAtkhtIcXSiUZy0liYVbdulBDT8WD8aT6jAAaypjhhH2+sjMmUjhFumro6Y+jHMebN7IhJWZLtpxKWx4xDwo9bFISTENdr0aE2S7pmdH3tPa8jV9NYqrQ9P5rqtI1yhgtTrosqXgPvlZSVIqM8ebRGcdxhf7hapENpFQ8eSw6uWCws/b5UW1h+Bww6p4U8qzVufZ3RO33wgw8faRASVbhH0XGkwbgD8L9ZrG0v0197jkxu3szEFFjYWJ5QP5S6xYcKMpkPe93OlBQs24i0WMgumoAHGzlxf1dzIvSxXFgpRpekMC3GUfEms/pZqSkF+uNnTLPWYWrjThO3un+V7FbsUUDkuJJ9dqUh4i1Tf3sk6cqlzNpXtbNuJW4GPHwWLAs9zC929AMU6UaObVGP6gMu5t15AW+cfLatezBiY0ZrrBry6vr7m+2dqU19/c38fHHgDeOgHPID7hMbP0fdned3y3WXqOfdusmw9wrIpUVW8YEaR+F8vvp/D7vIglYBTtrsPHazeYb1UUbRqphI3PclUc3yt8i+i9D31X7RRmKCyYLuGto8M9u3dvyU5tbWT0MoySinna2l99fnkIkl2OrtDnBFn6ZHgeyimIH1xIT0/cyKVOZebmT9woIRt3yR60B7O7PjyG5fuICQFMsyEjLjC0OTy2viEyjb56UjmEm9P5GJ4NP3dkGg5332YB++52un+frp9/gPBuVLOuSD325g9nepoT6M4OFL8HR0oNFATnP/Z5/JVH8CYznT+0AlhXj1erkfXu72g7xfm3vhocQonYWyEmcbsjWWIkjMTpoZYcZ27UnhJ0WwuPTi9LC4+tRwsfstls0tKppunS0rYbKIqsK2bep5ffzr0fRfS2PP2zqb4Y0Mz4u2/r7ufPOlFpknEHQFiYCuWHqr6rxzsb6Ex3FC7x9ppB51GzVgGh9WBDzqI+2vERj/ZbE/TYmpHZmLmLmoCnRxMKoBctYcKXaVFxDYM34SRnsLy4SUxkig+wW4xLZD8qSrqzEwo90Ch8+xcY1qhUAU/SFVquJqjwMWHOriF1HpnYDoTC9xpLn47WFJxshmEqjSOfHWJ0a64qHkxCU2USawMzIjPa7LuRgqVdwQQKg6t9Uplh8lTnbSONY/xnuRmRid4snezx/PVP6XMQsOyzlbZuDC5hdGBnLf6NBEumxWuXP8+TCVFOkn5pBed4x+hmYLZq3ZnHOkgypwWNkh17hFxC1kVXbZ9CFdjiVVJORKlhP4iVdKN7agMKv+DzxVYs4p2eZartviQfnq0baPUVU1stfMoxkX2hxm4JeSF2VeSuyf2Fg+dI6uy5Qlc90g61Sna1dE9egMrmMq40+NZio3ATvc6mZhs84ikHR8DGluZWFGo/e691BrBfxuef1+o7nKQUk7XhtvPpvK/lm+m8FJFfxCybJsGe/LCUiuommOBae4sQU0Zp6c4242S3h2gya4MzR/orjexnHO0tbWzH7azKbRf8A+IcPcLo+AiNcw1IJQGWfJMJcNTyzNL60mKdDuoRmMW7rXSED4x70YQFqjzrb1KpGMiCn0LvSmViVV9o3X7+HePllidy2w95hZSHBK8yy1mEOV55wQGOjBWrQihp2ypdDS3hAhVLNtXiitOqEJ1XpTd3Y23x3erCjzjqiMSExszuRSygYVHr5t2LkFbqS5QJkPW+B/0Dey314y3arV49kQu07dyRdvPxptOtkOKdzoe2SvK88gDnX77niVJa/vSbI9wcRZpaz0g6WoIjGdBCBLSzdODElmhEJJP/8U7j5f3b3Nv32D5ec5j6Yabj0DXYAoMMtYGdIRM8PcLc1n3Aawpu8T9Z1tSkE0cuI2ZuN8hHj+K5+vidYB4fyA+34nv37LTgDzwz+KAFxvF0BOGWGLQw4ZoQ6QhilIbP7YBHYcgMWJ5VPyM//BvY0b2O/s6QAW4MQFdZWW8/5yW3oEbQVzQOjj+32fYu4h+m19bx+xFsbhDmL1NZjuJCcrryqdXWttxb1vj27C9NDn8tl2nN783Dxv/8ehlPrfDhNmZh4o89PfL32wwFZUs2fK/2lnvPvhwsWSmzlSyqfsLKdcW45Zty71v0b2w3b4Ny65YtpMKQflS7tve/q0z7Tjrrpq3Yc39Gzd6SE391C5LVvETv7v43vi7fSutMz+2w7zPAQgQyzywR9L9P1nR+7eihwfA67taDAC+3Tv78f93/tcfk4efgQEKEGDKQ//9D+MjIelKT1Pg6sl6rIbY3axo1gFr9Tests+pKgdr5ZO1Viu5LVtLI0w9Q60SX7rYMpIixrasN+CBWaudeZSu7bZKFlEdWDW+/fUvSmMVrXqCTs1HrEIuVUVSPWKuHJJcj0mvJCnZwNmU32ImftKBMCvVL+3CP5CeHd6ZoSXqqmQeZjdiXjVXOGLzGJvIfReWB5TaVZplkU55RbGMcakRYhAeQD50gDzsAS6kAfPYsXlbTv4gbeTGEiuu4L8+a5JwbYukOVxP0mQ755YBNcXEdDwynY1Y9CElimPmYir4w1Vwgf7bjipOhOkA6oEyWpW7KH3aM5QSQ6cIc058sThKZMmQpVLW/RD7xKWZTP7EOBZn6esNH+XlhqDb+h8kLqkpmAkPQua2Q3kCMBlozMetO5ALNPn45R3aged2Wz1ShNlQ/4PdbeU/gAiIgBRfSqVDGIQB28euQRAMwWYS9FYTOCTqTiPt/3cwJspLiRpsNMwf3SvdO91L5okSfazRYanQXtaapUoWL000BHhBFAweHQcBYKEjc90jNqoyAHk1ePgR6snzoxRS6MfwzDE/lnk+9uNo5/9+KaZF04/nXLz9MppLkZ8QU+UPvxxaE/vlw7i9nKTAdYQjIQAzRtcSRFcLgvpe/92BAcL4LqYtqa4mCkJHXp6e38kk4kZa6TexzqhRlztiLpI5KZ3fLplm3TLla2flGjkX2YUPZAkWzAkE6bIyuTuesgzIClLWLyfUlXr55SW6DtfwVCaQOFeViYH3RBqFEtUKWguM66adsj+eF2iNF0cTi72c2fLVZq2XunHXeT0wAEmd64ymqS/Vlw2IZ8Q6wVam9PKFPIJK9eB+26yVKz17nA7LQoEDhYkQir4BHrbmGbPEfYcPsRS8tTWAAwiFh5lBpnBY3kbHVFTMDouGK0MuF1l0M9AdDQp30+aZOvQBv/0u/6brXwZ2VKivbkQqkQduHbItylx2i6W2vn1sMGii2NyHP62heymwXITgziU7EmAUg4X5JPxGOCMwQxuvJNPkVs4JpD3OC7Mdz2SqMIctTnop4iZ7aqWJcQBXaR4g1s0zD6wEdnZFI0ARg24huMzODk0uBZEYsBiJlkswjZ5Yu80MX/QMqc6yS9QngKGTZ66xViys8hh5AMvba3Y0OKClyXdfsMJj8lVhIJtW4RUupsmZfmvFEDmzjYev2UVIu+alKBgIMJbDNLMajENG1eMQKB8zQc1FziyKfVF5jqLq9yxRypFCtkcaC0rx4KfLIg9Kpbyyu5BDivCFEHSX7oIvHcCSWcpstx9+Nc/olwkA", "600": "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"};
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

'use strict';

// Loaded before app.js. Use the room's language, cache token and dialog helpers at interaction time.
const subcollections = (() => {
  const get = id => document.getElementById(id);
  const panel = get('collection-dialog');
  const photo = get('collection-photo');
  const cards = get('slot-cards');
  const map = get('slot-map');
  const viewport = map.parentElement;
  const search = get('slot-search');
  const view = get('slot-view');
  const fields = ['door', 'row', 'zone'];
  const filters = fields.map(key => get('slot-' + key));
  const actions = document.createElement('div');
  actions.className = 'collection-actions';
  get('detail-brand').after(actions);

  const labels = {
    browse: ['查看单件清单', '查看單件清單', 'Explore collection', '一覧を見る', '목록 보기'],
    verified: ['已核实', '已核實', 'Verified', '確認済み', '확인됨'],
    likely: ['很可能', '很可能', 'Likely', '推定', '유력'],
    unresolved: ['待确认', '待確認', 'Unresolved', '未特定', '미확인'],
    occluded: ['被遮挡', '被遮擋', 'Occluded', '隠れあり', '가려짐'],
    row: ['全部排位', '全部排位', 'All rows', 'すべての段', '모든 행'],
    zone: ['全部区域', '全部區域', 'All zones', 'すべてのエリア', '모든 구역'],
    door: ['全部冰箱门', '全部冰箱門', 'Both doors', 'すべての扉', '모든 문'],
    'upper-door': ['上门', '上門', 'Upper door', '上扉', '위쪽 문'],
    'lower-door': ['下门', '下門', 'Lower door', '下扉', '아래쪽 문'],
    top: ['顶部', '頂部', 'Top', '上部', '맨 위'],
    upper: ['上方', '上方', 'Upper', '上段', '상단'],
    'upper-middle': ['中上', '中上', 'Upper middle', '中央上', '중상단'],
    middle: ['中部', '中部', 'Middle', '中央', '중간'],
    'lower-middle': ['中下', '中下', 'Lower middle', '中央下', '중하단'],
    bottom: ['底部', '底部', 'Bottom', '下部', '하단'],
    left: ['左', '左', 'Left', '左', '왼쪽'],
    center: ['中', '中', 'Center', '中', '가운데'],
    right: ['右', '右', 'Right', '右', '오른쪽'],
    front: ['前', '前', 'Front', '前', '앞'],
    back: ['后', '後', 'Back', '後', '뒤'],
    reset: ['重置', '重設', 'Reset', 'リセット', '초기화'],
    find: ['搜索名称、编号或描述', '搜尋名稱、編號或描述', 'Search names, codes or notes', '名前・番号・説明を検索', '이름, 번호, 설명 검색'],
    map: ['定位图', '定位圖', 'Locator', '位置図', '위치 지도'],
    list: ['清单', '清單', 'List', '一覧', '목록'],
    numbers: ['编号', '編號', 'Numbers', '番号', '번호'],
    zoom: ['放大', '放大', 'Enlarge', '拡大', '확대'],
    reduce: ['缩小', '縮小', 'Zoom out', '縮小', '축소'],
    close: ['关闭', '關閉', 'Close', '閉じる', '닫기'],
    source: ['来源', '來源', 'Source', '出典', '출처'],
    notes: ['辨认记录', '辨認記錄', 'Notes', 'メモ', '메모'],
    noImage: ['暂无商品图', '暫無商品圖', 'No product photo', '商品写真なし', '상품 사진 없음'],
    retry: ['重新加载清单', '重新載入清單', 'Reload collection', '一覧を再読み込み', '목록 다시 불러오기'],
  };
  const local = values => values[['zh-Hans', 'zh-Hant', 'en', 'ja', 'ko'].indexOf(lang)];
  const label = key => Object.hasOwn(labels, key) ? local(labels[key]) : key;
  const viewTitle = entry => entry.label[lang] || entry.label.en;
  const statusOf = slot => ['uncertain', 'unmatched'].includes(slot.confidence) ? 'unresolved' : slot.confidence;
  const titleOf = slot => (isChinese() && slot.name_zh) || slot.name_en || slot.name_zh || slot.slot_id;

  function locationLabel(value) {
    if (/^row\d+$/.test(value)) {
      const n = value.slice(3);
      return local([`第 ${n} 排`, `第 ${n} 排`, `Row ${n}`, `${n}段目`, `${n}행`]);
    }
    const zone = /^(.*)-(left|center|right)$/.exec(value);
    return zone ? label(zone[1]) + ' · ' + label(zone[2]) : label(value);
  }

  function element(tag, className, text) {
    const node = document.createElement(tag);
    node.className = className;
    if (text) node.textContent = text;
    return node;
  }

  function image(src, alt) {
    const img = new Image();
    img.decoding = 'async';
    img.loading = 'lazy';
    img.alt = alt;
    if (isSafePath(src)) img.src = withV(src);
    return img;
  }

  for (const modal of [panel, photo]) {
    modal.querySelector('.close').onclick = () => modal.close();
    modal.addEventListener('click', e => {
      if (isBackdropClick(e, modal)) modal.close();
    });
  }

  function enlarge(src, title) {
    get('photo-caption').textContent = title;
    photo.querySelector('.close').ariaLabel = label('close');
    get('photo-large').replaceChildren(image(src, title));
    photo.showModal();
  }

  const cache = new Map();
  let request = 0;
  async function attach(item) {
    const token = ++request;
    actions.replaceChildren();
    if (!isSafePath(item.subcollection)) return;
    try {
      const path = item.subcollection;
      if (!cache.has(path)) cache.set(path, fetchSiteJSON(path));
      const data = await cache.get(path);
      if (token !== request || !data) return;
      if (data.id !== item.id || !data.slots?.length) throw new Error('Invalid collection');
      const open = makeButton(`${label('browse')} · ${data.slots.length}  →`,
        () => show(item, data), 'collection-open');
      open.setAttribute('aria-haspopup', 'dialog');
      actions.append(open);
      for (const entry of Object.values(data.views)) {
        if (!entry.detail) continue;
        const button = makeButton(viewTitle(entry) + ' ↗', () => enlarge(entry.src, viewTitle(entry)), 'collection-view');
        button.setAttribute('aria-haspopup', 'dialog');
        actions.append(button);
      }
    } catch {
      cache.delete(item.subcollection);
      if (token === request) actions.replaceChildren(makeButton(label('retry'), () => attach(item), 'collection-view'));
    }
  }

  let data, entries, active, status, zoom;
  function makeEntry(slot, index) {
    const number = index + 1;
    const state = statusOf(slot);
    const card = element('article', 'slot-card');
    card.dataset.slot = slot.slot_id;
    card.dataset.status = state;
    card.dataset.confidence = slot.confidence;
    const heading = element('div', 'slot-heading');
    const locate = makeButton('#' + number, () => select(entry, true), 'slot-number');
    card.onclick = event => {
      if (!event.target.closest('button, a, details') && !window.getSelection().toString()) select(entry, true);
    };
    locate.ariaLabel = `${label('map')} · ${number} · ${titleOf(slot)}`;
    const badge = element('span', 'slot-badge', label(state));
    badge.title = slot.confidence;
    heading.append(locate, badge);
    card.append(heading);
    if (slot.image) {
      const button = makeButton('', () => enlarge(slot.image, titleOf(slot)), 'slot-image');
      button.ariaLabel = label('zoom') + ' · ' + titleOf(slot);
      button.setAttribute('aria-haspopup', 'dialog');
      button.append(image(slot.image, titleOf(slot)));
      card.append(button);
    } else {
      card.append(element('div', 'slot-placeholder', label('noImage')));
    }
    const position = [slot.door, slot.row, slot.zone, slot.depth].filter(Boolean).map(locationLabel);
    card.append(element('small', 'slot-position', [slot.slot_id, ...position].join(' · ')));
    const names = [slot.name_zh, slot.name_en].filter(Boolean);
    if (!isChinese()) names.reverse();
    if (names.length) card.append(element('h3', '', names.join(' · ')));
    for (const line of [
      [slot.brand, slot.year], [slot.series_or_set, slot.series_or_category, slot.category], [slot.item_code]
    ]) {
      const text = line.filter(Boolean).join(' · ');
      if (text) card.append(element('div', 'slot-meta', text));
    }
    if (slot.notes) {
      const note = element('p', 'slot-note', slot.notes);
      note.lang = 'en';
      if (slot.image) {
        const details = element('details', 'slot-notes');
        details.append(element('summary', '', label('notes')), note);
        card.append(details);
      } else card.append(note);
    }
    if (/^https?:\/\//i.test(slot.source_url)) {
      const link = element('a', 'slot-source', label('source') + ' ↗');
      link.href = slot.source_url;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      card.append(link);
    }
    const marker = makeButton(number, () => select(entry, false), 'slot-marker');
    marker.dataset.status = state;
    marker.dataset.slot = slot.slot_id;
    marker.title = `#${number} · ${titleOf(slot)} · ${label(state)}`;
    marker.ariaLabel = marker.title;
    const words = [slot.slot_id, ...names, ...position, slot.brand, slot.item_code, slot.year,
      slot.category, slot.series_or_category, slot.series_or_set, slot.notes, slot.confidence, '#' + number];
    const entry = { slot, state, card, marker, locate, search: words.join(' ').toLowerCase() };
    return entry;
  }

  function switchPane(showMap) {
    panel.classList.toggle('show-map', showMap);
    get('slot-toggle').textContent = label(showMap ? 'list' : 'map');
  }

  function select(entry, fromCard) {
    active?.card.classList.remove('selected');
    active?.marker.removeAttribute('aria-current');
    active = entry;
    entry.card.classList.add('selected');
    entry.marker.setAttribute('aria-current', 'true');
    switchPane(fromCard);
    setNumbers(true);
    if (view.value !== entry.slot.view) {
      view.value = entry.slot.view;
      changeView();
    }
    if (fromCard) {
      layoutMap();
      map.querySelector('[tabindex="0"]')?.setAttribute('tabindex', '-1');
      entry.marker.tabIndex = 0;
      entry.marker.focus({ preventScroll: true });
      entry.marker.scrollIntoView({ block: 'center', inline: 'center' });
    } else {
      entry.locate.focus({ preventScroll: true });
      entry.card.scrollIntoView({ block: 'center' });
    }
  }

  function separate(points, w, h, spacing) {
    // Move both labels when they intersect, so a crowded row can borrow space
    // on either side. Keep the photo coordinates unchanged for the leaders.
    const edge = spacing / 2;
    for (let pass = 0; pass < 120; pass++) {
      let maxOverlap = 0;
      for (let i = 0; i < points.length; i++) {
        const a = points[i];
        for (let j = 0; j < i; j++) {
          const b = points[j];
          const dx = a.x - b.x, dy = a.y - b.y;
          if (Math.abs(dx) >= spacing || Math.abs(dy) >= spacing) continue;
          const distance = Math.sqrt(dx * dx + dy * dy);
          if (distance >= spacing) continue;
          maxOverlap = Math.max(maxOverlap, spacing - distance);
          const push = (spacing - distance) * .53;
          const mx = distance ? dx * push / distance : push;
          const my = distance ? dy * push / distance : 0;
          a.x += mx;
          a.y += my;
          b.x -= mx;
          b.y -= my;
        }
      }
      for (const p of points) {
        p.x = Math.max(edge, Math.min(w - edge, p.x));
        p.y = Math.max(edge, Math.min(h - edge, p.y));
      }
      if (pass && maxOverlap < .1) break;
    }
  }

  // Keep dense labels apart at fit size. Each displaced number has a leader to
  // its actual photo coordinate. Recompute in screen pixels on resize and zoom.
  function layoutMap() {
    if (!panel.open || !viewport.clientWidth || !view.value) return;
    const { width, height } = data.views[view.value];
    const scale = Math.min(viewport.clientWidth / width, viewport.clientHeight / height) * zoom;
    const w = Math.max(300, width * scale);
    const h = w * height / width;
    map.style.width = w + 'px';
    map.style.height = h + 'px';
    const points = [];
    for (const { slot, marker, card } of entries) {
      if (slot.view !== view.value || card.hidden) continue;
      const px = slot.x * w / 100, py = slot.y * h / 100;
      points.push({ marker, px, py, x: px, y: py });
    }
    const spacing = Math.min(27, Math.sqrt(w * h / points.length) * .76);
    map.style.setProperty('--diameter', Math.floor(spacing - 1) + 'px');
    separate(points, w, h, spacing);
    for (const { marker, x, y, px, py } of points) {
      marker.style.left = x + 'px';
      marker.style.top = y + 'px';
      marker.style.setProperty('--length', Math.hypot(px - x, py - y) + 'px');
      marker.style.setProperty('--angle', Math.atan2(py - y, px - x) + 'rad');
    }
  }

  function changeView() {
    zoom = 1;
    get('map-out').disabled = true;
    get('map-in').disabled = false;
    const current = data.views[view.value];
    get('map-labels').disabled = !current;
    setNumbers(true);
    // Keep the same photo mounted during text filtering.
    if (map.dataset.view !== view.value) {
      map.dataset.view = view.value;
      map.replaceChildren();
      if (current) map.append(image(current.src, viewTitle(current)));
    }
    map.querySelectorAll('button').forEach(marker => marker.remove());
    if (current) {
      for (const entry of entries) {
        if (entry.slot.view !== view.value || entry.card.hidden) continue;
        entry.marker.tabIndex = map.childElementCount === 1 ? 0 : -1;
        map.append(entry.marker);
      }
      layoutMap();
    }
    viewport.scrollTo(0, 0);
  }

  function setNumbers(enabled) {
    get('map-labels').setAttribute('aria-pressed', enabled);
    map.classList.toggle('hide-numbers', !enabled);
  }

  function resizeMap(delta) {
    const cx = (viewport.scrollLeft + viewport.clientWidth / 2 - map.offsetLeft) / map.offsetWidth;
    const cy = (viewport.scrollTop + viewport.clientHeight / 2 - map.offsetTop) / map.offsetHeight;
    zoom += delta;
    get('map-out').disabled = zoom === 1;
    get('map-in').disabled = zoom === 3;
    layoutMap();
    if (active?.marker.isConnected) active.marker.scrollIntoView({ block: 'center', inline: 'center' });
    else viewport.scrollTo(cx * map.offsetWidth - viewport.clientWidth / 2, cy * map.offsetHeight - viewport.clientHeight / 2);
  }

  function update() {
    const query = search.value.trim().toLowerCase().split(/\s+/);
    const counts = new Map();
    let count = 0;
    for (const entry of entries) {
      const { slot, card, marker } = entry;
      card.hidden = !!((status && entry.state !== status) ||
        filters.some((filter, i) => filter.value && filter.value !== slot[fields[i]]) ||
        !query.every(word => entry.search.includes(word)));
      card.classList.remove('selected');
      marker.removeAttribute('aria-current');
      if (card.hidden) continue;
      counts.set(slot.view, (counts.get(slot.view) || 0) + 1);
      count++;
    }
    active = null;
    for (const button of get('slot-status').children) button.setAttribute('aria-pressed', button.dataset.status === status);
    cards.scrollTop = 0;
    get('slot-count').textContent = count ? `${count} / ${t('objectCount', entries.length)}` : t('empty');
    const previous = view.value;
    view.replaceChildren();
    for (const [key, entry] of Object.entries(data.views)) {
      if (counts.has(key)) view.add(new Option(viewTitle(entry) + ' · ' + counts.get(key), key));
    }
    if (counts.has(previous)) view.value = previous;
    view.disabled = view.options.length < 2;
    get('slot-toggle').disabled = !count;
    if (!count) switchPane(false);
    changeView();
    if (!count) get('map-in').disabled = true;
  }

  function reset() {
    search.value = status = view.value = '';
    filters.forEach(filter => { filter.value = ''; });
    update();
  }

  function show(item, collection) {
    data = collection;
    delete map.dataset.view;
    entries = data.slots.map(makeEntry);
    cards.replaceChildren(...entries.map(e => e.card));
    get('collection-heading').textContent = item.display_name;
    panel.querySelector('.close').ariaLabel = label('close');
    search.placeholder = search.ariaLabel = label('find');
    view.ariaLabel = label('map');
    get('map-labels').textContent = label('numbers');
    get('map-out').ariaLabel = label('reduce');
    get('map-in').ariaLabel = label('zoom');
    get('slot-reset').textContent = label('reset');
    filters.forEach((filter, i) => {
      const key = fields[i];
      const options = new Set(data.slots.map(slot => slot[key]).filter(Boolean));
      filter.hidden = !options.size;
      filter.ariaLabel = label(key);
      filter.replaceChildren(new Option(label(key), ''));
      for (const value of options) filter.add(new Option(locationLabel(value), value));
    });
    get('slot-status').replaceChildren(...['', 'verified', 'likely', 'unresolved', 'occluded'].map(key => {
      const count = entries.filter(e => !key || key === e.state).length;
      const button = makeButton(key ? label(key) : t('atlasAll'), () => {
        status = key;
        update();
      });
      button.append(' ', element('span', 'slot-total', String(count)));
      button.dataset.status = key;
      button.disabled = !count;
      return button;
    }));
    switchPane(false);
    panel.showModal();
    reset();
  }

  get('slot-toggle').onclick = () => switchPane(!panel.classList.contains('show-map'));
  // One tab stop for the whole photo, with arrow keys following catalog order.
  map.onkeydown = event => {
    const buttons = [...map.querySelectorAll('button')];
    const index = buttons.indexOf(event.target);
    if (index < 0) return;
    const targets = { ArrowLeft: index - 1, ArrowUp: index - 1, ArrowRight: index + 1,
      ArrowDown: index + 1, Home: 0, End: buttons.length - 1 };
    if (!Object.hasOwn(targets, event.key)) return;
    event.preventDefault();
    const target = buttons[(targets[event.key] + buttons.length) % buttons.length];
    event.target.tabIndex = -1;
    target.tabIndex = 0;
    target.focus();
  };
  get('map-labels').onclick = () => setNumbers(map.classList.contains('hide-numbers'));
  get('map-in').onclick = () => resizeMap(1);
  get('map-out').onclick = () => resizeMap(-1);
  get('slot-reset').onclick = reset;
  view.onchange = changeView;
  search.oninput = update;
  filters.forEach(filter => { filter.onchange = update; });
  new ResizeObserver(layoutMap).observe(viewport);
  panel.onclose = () => {
    if (panel.open) return;
    cards.replaceChildren();
    map.replaceChildren();
    delete map.dataset.view;
    entries = active = null;
  };
  return {
    attach,
    close() {
      request++;
      photo.close();
      panel.close();
    },
  };
})();

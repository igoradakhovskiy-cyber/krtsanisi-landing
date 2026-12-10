/* VR Krtsanisi landing: hero film, masterplan explorer with every lot, galleries, map, payment calculator, request popup and forms.
 * The forms post JSON to CONFIG.endpoint (a Cloudflare Pages Function that hands the lead to AmoCRM).
 * Success is shown only when the endpoint answers { ok: true }; anything else says plainly that nothing was sent. */
(() => {
  'use strict';

  const CONFIG = {
    endpoint: '/api/lead',
    pixelId: '1449195123950677', // Meta Pixel ID
    whatsapp: '',         // agency WhatsApp in international format without +, e.g. 995555000000
  };

  const LANG = (document.documentElement.lang || 'ru').slice(0, 2);
  const LOCALE = { ru: 'ru-RU', ka: 'ka-GE', en: 'en-US' }[LANG] || 'ru-RU';
  const LOCAL_HOST = location.protocol === 'file:' || /^(localhost|127\.0\.0\.1|\[::1\])$|\.localhost$/.test(location.hostname);

  const STR = {
    ru: {
      errName: 'Напишите, как к вам обращаться.',
      errPhone: 'Проверьте номер: нужен номер с кодом страны.',
      errEmail: 'Похоже, в адресе ошибка. Пример: name@mail.com.',
      sending: 'Отправляем…',
      failed: 'Заявка не отправлена: сервер не ответил. Попробуйте ещё раз через минуту или напишите нам в WhatsApp.',
      thanks: 'Спасибо, %n',
      done: 'Заявка у нас. Менеджер свяжется с вами в рабочее время по номеру %p.',
      month: (n) => n % 10 === 1 && n % 100 !== 11 ? 'месяц' : (n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? 'месяца' : 'месяцев'),
      perMonth: (n, w) => `в месяц, ${n} ${w} до сдачи`,
      ready: 'корпус сдан, оплата при сделке',
      sqm: 'м²',
      lot: (b, n) => (b === 'MFB' ? `Апартаменты № ${n}, MFB` : `Квартира № ${n}, корпус ${b}`),
      bed: { s: 'студия', 1: '1 спальня', 2: '2 спальни', 3: '3 спальни', 4: '4 спальни', ph: 'пентхаус' },
      bline: (b, n) => `${b === 'MFB' ? 'MFB' : 'Корпус ' + b}: ${n} ${n % 10 === 1 && n % 100 !== 11 ? 'квартира' : (n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? 'квартиры' : 'квартир')} в продаже`,
      ctx: {
        price: { title: 'Цены и план оплаты', sub: 'Пришлём прайс с остатками, планировки и условия рассрочки.', button: 'Получить прайс' },
        visit: { title: 'Просмотр сданных корпусов', sub: 'Договоримся о времени и покажем территорию, корпуса и квартиры. Можно по видеосвязи.', button: 'Записаться на просмотр' },
        unit: { title: '%u', sub: 'Пришлём планировку, точную цену и график оплаты, расскажем, что рядом с этой квартирой.', button: 'Запросить подробности' },
        renovation: { title: 'Стоимость ремонта', sub: 'Расскажем, сколько стоит ремонт под ключ для выбранной площади и сколько он займёт.', button: 'Узнать стоимость' },
        schedule: { title: 'Персональный расчёт', sub: 'Рассчитаем график для выбранной квартиры и корпуса, с первым взносом и датами.', button: 'Получить расчёт' },
      },
    },
    ka: {
      errName: 'მიუთითეთ, როგორ მოგმართოთ.',
      errPhone: 'შეამოწმეთ ნომერი: საჭიროა ქვეყნის კოდით.',
      errEmail: 'მისამართში შეცდომაა. მაგალითი: name@mail.com.',
      sending: 'იგზავნება…',
      failed: 'განაცხადი არ გაიგზავნა: სერვერმა არ უპასუხა. სცადეთ ერთ წუთში ან მოგვწერეთ WhatsApp-ში.',
      thanks: 'გმადლობთ, %n',
      done: 'განაცხადი მივიღეთ. მენეჯერი დაგიკავშირდებათ სამუშაო საათებში ნომერზე %p.',
      month: () => 'თვე',
      perMonth: (n) => `თვეში, ჩაბარებამდე ${n} თვე`,
      ready: 'კორპუსი ჩაბარებულია, გადახდა გარიგებისას',
      sqm: 'მ²',
      lot: (b, n) => (b === 'MFB' ? `აპარტამენტი № ${n}, MFB` : `ბინა № ${n}, კორპუსი ${b}`),
      bed: { s: 'სტუდიო', 1: '1 საძინებელი', 2: '2 საძინებელი', 3: '3 საძინებელი', 4: '4 საძინებელი', ph: 'პენტჰაუსი' },
      bline: (b, n) => `${b === 'MFB' ? 'MFB' : 'კორპუსი ' + b}: იყიდება ${n} ბინა`,
      ctx: {
        price: { title: 'ფასები და გადახდის გეგმა', sub: 'გამოგიგზავნით ფასებს, გეგმარებებს და განვადების პირობებს.', button: 'ფასების მიღება' },
        visit: { title: 'ჩაბარებული კორპუსების დათვალიერება', sub: 'შევთანხმდებით დროზე და გაჩვენებთ ტერიტორიას, კორპუსებს და ბინებს. შესაძლებელია ვიდეოზარითაც.', button: 'დათვალიერებაზე ჩაწერა' },
        unit: { title: '%u', sub: 'გამოგიგზავნით გეგმარებას, ზუსტ ფასს და გადახდის გრაფიკს, გეტყვით, რა არის ამ ბინის ახლოს.', button: 'დეტალების მოთხოვნა' },
        renovation: { title: 'რემონტის ღირებულება', sub: 'გეტყვით, რა ღირს გასაღებამდე რემონტი არჩეული ფართისთვის და რამდენ ხანს გაგრძელდება.', button: 'ღირებულების გაგება' },
        schedule: { title: 'პერსონალური გაანგარიშება', sub: 'გამოვთვლით გრაფიკს არჩეული ბინისა და კორპუსისთვის, პირველი შენატანით და თარიღებით.', button: 'გაანგარიშების მიღება' },
      },
    },
    en: {
      errName: 'Tell us how to address you.',
      errPhone: 'Check the number: it needs the country code.',
      errEmail: 'The address looks incomplete. Example: name@mail.com.',
      sending: 'Sending…',
      failed: 'Nothing was sent: the server did not answer. Try again in a minute or message us on WhatsApp.',
      thanks: 'Thank you, %n',
      done: 'We have your request. A manager will contact you during working hours at %p.',
      month: (n) => (n === 1 ? 'month' : 'months'),
      perMonth: (n, w) => `a month, ${n} ${w} to handover`,
      ready: 'building delivered, paid at the deal',
      sqm: 'm²',
      lot: (b, n) => (b === 'MFB' ? `Apartment No. ${n}, MFB` : `Apartment No. ${n}, building ${b}`),
      bed: { s: 'studio', 1: '1 bedroom', 2: '2 bedrooms', 3: '3 bedrooms', 4: '4 bedrooms', ph: 'penthouse' },
      bline: (b, n) => `${b === 'MFB' ? 'MFB' : 'Building ' + b}: ${n} ${n === 1 ? 'apartment' : 'apartments'} for sale`,
      ctx: {
        price: { title: 'Prices and payment plan', sub: 'We will send the price list with what is left, floor plans and the instalment terms.', button: 'Get the price list' },
        visit: { title: 'Visit the finished buildings', sub: 'We will agree on a time and show you the grounds, the buildings and the apartments. A video call works too.', button: 'Book a visit' },
        unit: { title: '%u', sub: 'We will send the floor plan, the exact price and the payment schedule, and tell you what is around this apartment.', button: 'Request details' },
        renovation: { title: 'Cost of the fit-out', sub: 'We will tell you what a turnkey fit-out costs for your floor area and how long it takes.', button: 'Get the cost' },
        schedule: { title: 'Your own calculation', sub: 'We will work out the schedule for your apartment and building, with the first payment and dates.', button: 'Get the calculation' },
      },
    },
  };
  const T = STR[LANG] || STR.ru;

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const store = {
    get: (k) => { try { return sessionStorage.getItem(k); } catch { return null; } },
    set: (k, v) => { try { sessionStorage.setItem(k, v); } catch { /* private mode */ } },
  };
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const money = (n) => '$' + Math.round(Number(n)).toLocaleString(LOCALE);
  const area = (n) => Number(n).toLocaleString(LOCALE, { maximumFractionDigits: 1 });
  const monthsTo = (ym) => { const [y, m] = ym.split('-').map(Number); const now = new Date(); return (y - now.getFullYear()) * 12 + (m - 1 - now.getMonth()); };

  /* ---------- first touch: UTM and click ids, kept for the session and carried to the other languages ---------- */
  const TOUCH_KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'fbclid'];
  const q = new URLSearchParams(location.search);
  if (TOUCH_KEYS.some((k) => q.get(k))) {
    const t = {}; TOUCH_KEYS.forEach((k) => { if (q.get(k)) t[k] = q.get(k); });
    t.landing = location.pathname; store.set('vrk_touch', JSON.stringify(t));
  }
  const touch = () => { try { return JSON.parse(store.get('vrk_touch') || '{}'); } catch { return {}; } };
  $$('a[data-keep-utm]').forEach((a) => {
    a.addEventListener('click', () => {
      const t = touch(); const u = new URL(a.href, location.href);
      TOUCH_KEYS.forEach((k) => { if (t[k] && !u.searchParams.has(k)) u.searchParams.set(k, t[k]); });
      a.href = u.toString();
    });
  });

  /* ---------- nav: the small-screen menu closes after a jump or a click outside ---------- */
  const menu = $('.nav__menu');
  if (menu) {
    $$('a', menu).forEach((a) => a.addEventListener('click', () => menu.removeAttribute('open')));
    document.addEventListener('click', (e) => { if (menu.open && !menu.contains(e.target)) menu.removeAttribute('open'); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && menu.open) { menu.removeAttribute('open'); $('summary', menu).focus(); } });
  }

  /* ---------- hero film: poster first, then the loop (HEVC where it plays, H.264 elsewhere), paused off screen ---------- */
  const film = $('.hero__video');
  const saveData = navigator.connection && navigator.connection.saveData;
  if (film && !reduced && !saveData) {
    const start = () => {
      const base = matchMedia('(max-width: 48rem)').matches ? film.dataset.mobile : film.dataset.desktop;
      const hevc = film.canPlayType('video/mp4; codecs="hvc1"');
      film.poster = base + '.webp';
      film.src = base + (hevc ? '.hevc.mp4' : '.mp4');
      film.addEventListener('error', () => { if (film.src.includes('.hevc.')) { film.src = base + '.mp4'; film.play().catch(() => {}); } }, { once: true });
      film.addEventListener('playing', () => film.classList.add('is-playing'), { once: true });
      film.play().catch(() => {});
      if ('IntersectionObserver' in window) {
        new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) film.play().catch(() => {}); else film.pause(); }), { threshold: 0.05 }).observe(film);
      }
    };
    if (document.readyState === 'complete') start(); else window.addEventListener('load', start, { once: true });
  }

  /* ---------- the explorer: phases, building pins, a camera over the masterplan and the list of lots ---------- */
  const ex = $('[data-explorer]');
  const lotRows = $$('.lot');
  const selectGroup = { fn: null };
  if (ex) {
    const frame = $('[data-frame]', ex); const layer = $('[data-layer]', ex);
    const phases = $$('.phase', ex); const pins = $$('.bpin', ex); const gpins = $$('.gpin', ex); const chips = $$('.chip', ex);
    const cards = $$('[data-card]', ex); const bline = $('[data-bline]', ex);
    const count = $('[data-count]', ex); const more = $('[data-more]', ex); const empty = $('[data-empty]', ex); const reset = $('[data-reset]', ex);
    const STEP = 10;
    const state = { g: 'all', b: null, bed: 'all', limit: STEP };
    const FOCUS = { all: [50, 50, 1], a: [44, 46, 2], b: [33, 50, 2.1], c: [41, 23, 2.3], d: [25.5, 44, 2.1], m: [83.5, 68, 2.4] };
    const pinAt = (b) => pins.find((p) => p.dataset.b === b);
    const xy = (p) => [parseFloat(p.style.getPropertyValue('--x')), parseFloat(p.style.getPropertyValue('--y'))];
    const scrolls = () => frame.scrollWidth > frame.clientWidth + 4;

    const camera = () => {
      let [fx, fy, z] = FOCUS[state.g] || FOCUS.all;
      if (state.b && pinAt(state.b)) { [fx, fy] = xy(pinAt(state.b)); z = Math.max(z, 2.6); }
      if (scrolls()) {
        layer.style.setProperty('--z', '1'); layer.style.setProperty('--tx', '0%'); layer.style.setProperty('--ty', '0%');
        const left = ((state.g === 'all' && !state.b ? 42 : fx) / 100) * layer.offsetWidth - frame.clientWidth / 2;
        frame.scrollTo({ left: Math.max(0, left), behavior: reduced ? 'auto' : 'smooth' });
        return;
      }
      const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
      layer.style.setProperty('--z', String(z));
      layer.style.setProperty('--tx', clamp(50 - z * fx, 100 - 100 * z, 0) + '%');
      layer.style.setProperty('--ty', clamp(50 - z * fy, 100 - 100 * z, 0) + '%');
    };

    const fits = (r, withBed) => (state.g === 'all' || r.dataset.g === state.g) && (!state.b || r.dataset.b === state.b) && (!withBed || state.bed === 'all' || r.dataset.bed === state.bed);
    const apply = (moveCamera = true) => {
      const hits = lotRows.filter((r) => fits(r, true));
      lotRows.forEach((r) => r.classList.toggle('is-out', !hits.includes(r)));
      hits.forEach((r, i) => r.classList.toggle('is-cut', i >= state.limit));
      count.textContent = String(hits.length);
      more.parentElement.hidden = hits.length <= state.limit;
      empty.hidden = hits.length > 0;
      reset.hidden = state.g === 'all' && !state.b && state.bed === 'all';
      const pool = lotRows.filter((r) => fits(r, false));
      chips.forEach((c) => {
        const on = c.dataset.bed === state.bed;
        c.setAttribute('aria-pressed', String(on));
        c.disabled = !on && c.dataset.bed !== 'all' && !pool.some((r) => r.dataset.bed === c.dataset.bed);
      });
      ex.dataset.g = state.g;
      phases.forEach((p) => p.setAttribute('aria-pressed', String(p.dataset.g === state.g)));
      pins.forEach((p) => {
        const inGroup = state.g === 'all' || p.dataset.g === state.g;
        p.classList.toggle('is-dim', !inGroup);
        p.classList.toggle('is-on', state.g !== 'all' && inGroup && !state.b);
        p.setAttribute('aria-pressed', String(p.dataset.b === state.b));
      });
      cards.forEach((c) => { c.hidden = c.dataset.card !== state.g; });
      if (state.b) { bline.textContent = T.bline(state.b, pool.length); bline.hidden = false; } else bline.hidden = true;
      if (moveCamera) camera();
    };
    const pick = (g, b = null) => { state.g = g; state.b = b; state.limit = STEP; if (b) state.bed = 'all'; apply(); };
    selectGroup.fn = pick;

    phases.forEach((p) => p.addEventListener('click', () => pick(p.dataset.g)));
    gpins.forEach((p) => p.addEventListener('click', () => pick(p.dataset.g)));
    pins.forEach((p) => p.addEventListener('click', () => {
      if (state.b === p.dataset.b) pick(p.dataset.g); else pick(p.dataset.g, p.dataset.b);
    }));
    chips.forEach((c) => c.addEventListener('click', () => { state.bed = c.dataset.bed; state.limit = STEP; apply(false); }));
    reset.addEventListener('click', () => { state.bed = 'all'; pick('all'); });
    more.addEventListener('click', () => { state.limit += 20; apply(false); });
    window.addEventListener('resize', () => camera(), { passive: true });
    apply(false);
    // on a phone the plan pans: open it on the built middle of the village
    const centre = () => { if (scrolls() && state.g === 'all') frame.scrollLeft = layer.offsetWidth * 0.42 - frame.clientWidth / 2; };
    centre(); window.addEventListener('load', centre, { once: true });
  }
  $$('[data-pick]').forEach((a) => a.addEventListener('click', () => { if (selectGroup.fn) selectGroup.fn(a.dataset.pick); }));

  /* ---------- one lot opened: its photographs and the monthly payment to its handover ---------- */
  lotRows.forEach((lot) => {
    lot.addEventListener('toggle', () => {
      if (!lot.open) return;
      const shots = $('[data-shots]', lot);
      if (shots && !shots.childElementCount) {
        const tpl = document.getElementById('shots-' + shots.dataset.shots);
        if (tpl) shots.append(tpl.content.cloneNode(true));
      }
      const m = $('[data-month]', lot);
      if (m) {
        const n = monthsTo(m.dataset.month);
        if (n > 0) { $('dt', m).textContent = T.perMonth(n, T.month(n)); $('dd', m).textContent = money(Number(m.dataset.rest) / n); m.hidden = false; }
      }
    });
  });

  /* ---------- photo viewer: every link marked data-lightbox, grouped by the nearest data-lb-set ---------- */
  const lb = $('#lightbox');
  if (lb && typeof lb.showModal === 'function') {
    const img = $('[data-lb-img]', lb); const cap = $('[data-lb-cap]', lb);
    let set = []; let cur = 0;
    const text = (a) => a.dataset.caption || ($('figcaption', a) || {}).textContent || ($('img', a) || {}).alt || '';
    const show = (i) => {
      cur = (i + set.length) % set.length;
      const a = set[cur];
      img.removeAttribute('srcset'); img.src = a.href; img.alt = text(a);
      cap.textContent = set.length > 1 ? `${text(a)}. ${cur + 1} / ${set.length}` : text(a);
    };
    document.addEventListener('click', (e) => {
      const a = e.target.closest('a[data-lightbox]');
      if (!a) return;
      e.preventDefault();
      const box = a.closest('[data-lb-set]');
      set = box ? $$('a[data-lightbox]', box) : [a];
      show(set.indexOf(a)); lb.showModal(); document.body.classList.add('is-modal');
    });
    lb.addEventListener('click', (e) => {
      const b = e.target.closest('[data-lb]');
      if (b) { if (b.dataset.lb === 'prev') show(cur - 1); else if (b.dataset.lb === 'next') show(cur + 1); else lb.close(); return; }
      if (e.target === lb) lb.close();
    });
    lb.addEventListener('keydown', (e) => { if (e.key === 'ArrowLeft') show(cur - 1); if (e.key === 'ArrowRight') show(cur + 1); });
    lb.addEventListener('close', () => document.body.classList.remove('is-modal'));
  }

  /* ---------- the gallery rail: arrows scroll it a screen at a time ---------- */
  const rail = $('[data-rail]');
  if (rail) {
    const go = $$('[data-rail-go]');
    const sync = () => {
      go[0].disabled = rail.scrollLeft < 8;
      go[1].disabled = rail.scrollLeft + rail.clientWidth > rail.scrollWidth - 8;
    };
    go.forEach((b) => b.addEventListener('click', () => rail.scrollBy({ left: Number(b.dataset.railGo) * rail.clientWidth * 0.8, behavior: reduced ? 'auto' : 'smooth' })));
    rail.addEventListener('scroll', sync, { passive: true }); sync();
  }

  /* ---------- map tabs: the chosen category shows its points ---------- */
  $$('[role="tablist"]').forEach((list) => {
    const tabs = $$('[role="tab"]', list);
    const host = list.closest('[data-lmap]');
    const select = (tab, focus) => {
      tabs.forEach((t) => {
        const on = t === tab;
        t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1;
        const panel = document.getElementById(t.getAttribute('aria-controls'));
        if (panel) panel.hidden = !on;
      });
      if (host && tab.dataset.cat) host.dataset.active = tab.dataset.cat;
      if (focus) tab.focus();
    };
    tabs.forEach((t, n) => {
      t.addEventListener('click', () => select(t));
      t.addEventListener('keydown', (e) => {
        if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
        e.preventDefault();
        select(tabs[(n + (e.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length], true);
      });
    });
  });

  /* ---------- payment calculator: months counted to the real handover date of the chosen block ---------- */
  const calc = $('.calc');
  if (calc) {
    const type = $('#c-type', calc); const block = $('#c-block', calc);
    const out = (k) => $(`[data-out="${k}"]`, calc);
    const run = () => {
      const price = Number(type.value) || 0;
      const months = monthsTo(block.value);
      const first = price * 0.2; const rest = price - first;
      out('first').textContent = money(first);
      out('rest').textContent = money(rest);
      if (months > 0) {
        out('month').textContent = money(rest / months);
        out('months-label').textContent = T.perMonth(months, T.month(months));
      } else {
        out('month').textContent = money(rest);
        out('months-label').textContent = T.ready;
      }
    };
    [type, block].forEach((el) => el.addEventListener('change', run));
    run();
  }

  /* ---------- phone: flag, dial code and mask (intl-tel-input), country found by IP, as on Liguria Hills ---------- */
  const PHONE = { fallback: 'ge', order: ['ge', 'ru', 'il', 'ua', 'kz', 'am', 'az', 'by', 'tr', 'us', 'gb', 'de'] };
  const GEO = [
    { url: 'https://api.country.is/', pick: (d) => d.country },
    { url: 'https://ipwho.is/', pick: (d) => d.country_code },
    { url: 'https://get.geojs.io/v1/ip/country.json', pick: (d) => d.country },
    { url: 'https://ipapi.co/json/', pick: (d) => d.country_code },
  ];
  const fetchJson = (url, ms) => {
    const ctrl = new AbortController(); const t = setTimeout(() => ctrl.abort(), ms);
    return fetch(url, { signal: ctrl.signal }).then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.json(); }).finally(() => clearTimeout(t));
  };
  let geoPromise;
  const lookupCountry = () => {
    if (geoPromise) return geoPromise;
    const cached = store.get('vrk_iso');
    if (cached) return (geoPromise = Promise.resolve(cached));
    geoPromise = (async () => {
      for (const p of GEO) {
        try { const cc = p.pick(await fetchJson(p.url, 3500)); if (cc && /^[a-z]{2}$/i.test(cc)) { store.set('vrk_iso', cc.toLowerCase()); return cc.toLowerCase(); } } catch { /* next provider */ }
      }
      return PHONE.fallback;
    })();
    return geoPromise;
  };
  const itiI18n = LANG === 'en' ? Promise.resolve(null) : Promise.race([
    import(`https://cdn.jsdelivr.net/npm/intl-tel-input@25.3.1/build/js/i18n/${LANG}/index.js`).then((m) => m.default).catch(() => null),
    new Promise((r) => setTimeout(() => r(null), 2500)),
  ]);
  const itis = new Map();
  async function initPhone(input) {
    if (!input || itis.has(input)) return;
    if (!window.intlTelInput) { window.addEventListener('load', () => initPhone(input), { once: true }); return; }
    itis.set(input, null);
    const i18n = await itiI18n;
    itis.set(input, window.intlTelInput(input, {
      initialCountry: 'auto',
      geoIpLookup: (ok) => { lookupCountry().then(ok); },
      strictMode: true,
      countrySearch: true,
      separateDialCode: true,
      useFullscreenPopup: false,
      countryOrder: PHONE.order,
      ...(i18n ? { i18n } : {}),
    }));
  }
  function phoneE164(input) {
    const iti = itis.get(input); const raw = input.value.trim();
    if (iti) return raw && iti.isValidNumber() ? iti.getNumber() : null;
    const d = raw.replace(/\D/g, '');
    if ((raw.startsWith('+') || raw.startsWith('00')) && d.length >= 8 && d.length <= 15) return '+' + d.replace(/^00/, '');
    return null;
  }
  const prettyPhone = (e164) => {
    const u = window.intlTelInput && window.intlTelInput.utils;
    try { return (u && u.formatNumber(e164, null, u.numberFormat.INTERNATIONAL)) || e164; } catch { return e164; }
  };

  /* ---------- Meta pixel (only when an ID is set, never on a local copy) ---------- */
  function loadPixel() {
    if (!CONFIG.pixelId || LOCAL_HOST || window.fbq) return;
    /* eslint-disable */
    !function (f, b, e, v, n, t, s) { if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); }; if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = '2.0'; n.queue = []; t = b.createElement(e); t.async = !0; t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s); }(window, document, 'script', 'https://connect.facebook.net/en_US/fbevents.js');
    /* eslint-enable */
    window.fbq('init', CONFIG.pixelId); window.fbq('track', 'PageView');
  }
  if (document.readyState === 'complete') loadPixel(); else window.addEventListener('load', loadPixel, { once: true });
  const readCookie = (n) => { const m = document.cookie.match(new RegExp('(?:^|; )' + n + '=([^;]*)')); return m ? decodeURIComponent(m[1]) : ''; };
  const newId = () => (window.crypto && crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2, 10));

  /* ---------- the forms ---------- */
  function setHelp(input, text) {
    const help = document.getElementById(input.id + '-help');
    input.setAttribute('aria-invalid', text ? 'true' : 'false');
    if (help) { help.textContent = text || ''; if (text) input.setAttribute('aria-describedby', help.id); else input.removeAttribute('aria-describedby'); }
  }
  function resetForm(form) {
    form.reset();
    $$('[aria-invalid]', form).forEach((el) => setHelp(el, ''));
    const st = $('[data-status]', form); if (st) { st.textContent = ''; st.classList.remove('is-error'); }
    $('.leadcard__body', form).hidden = false; $('[data-done]', form).hidden = true;
  }

  $$('form.leadcard').forEach((form) => {
    const tel = $('input[type="tel"]', form);
    // the phone library and the IP lookup start once the visitor heads for a form, not on page load
    const warm = () => initPhone(tel);
    form.addEventListener('focusin', warm, { once: true });
    if ('IntersectionObserver' in window) new IntersectionObserver((es, io) => { if (es.some((e) => e.isIntersecting)) { warm(); io.disconnect(); } }, { rootMargin: '400px' }).observe(form);

    const btn = $('[data-submit]', form); const status = $('[data-status]', form);
    const say = (t, err) => { status.textContent = t; status.classList.toggle('is-error', Boolean(err)); };

    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const name = $('input[name="name"]', form); const email = $('input[name="email"]', form);
      let first = null;
      const fail = (el, msg) => { setHelp(el, msg); if (!first) first = el; };
      [name, tel, email].forEach((el) => setHelp(el, '')); say('');
      if (!name.value.trim()) fail(name, T.errName);
      const phone = phoneE164(tel);
      if (!phone) fail(tel, T.errPhone);
      if (email.value.trim() && !email.checkValidity()) fail(email, T.errEmail);
      if (first) { first.focus(); return; }

      const pick = $('select[name="unit_choice"]', form);
      const unit = ($('[data-f="unit"]', form).value || (pick && pick.value) || '').trim();
      const t = touch();
      const lead = {
        lead_id: newId(), name: name.value.trim(), phone, email: email.value.trim(),
        unit, intent: $('[data-f="intent"]', form).value || 'price', source: $('[data-f="source"]', form).value || form.dataset.source || '',
        lang: LANG, page: location.href.split('#')[0], referrer: document.referrer || '',
        utm_source: t.utm_source || q.get('utm_source') || '', utm_medium: t.utm_medium || q.get('utm_medium') || '',
        utm_campaign: t.utm_campaign || q.get('utm_campaign') || '', utm_content: t.utm_content || q.get('utm_content') || '',
        utm_term: t.utm_term || q.get('utm_term') || '', fbclid: t.fbclid || q.get('fbclid') || '',
        fbp: readCookie('_fbp'), fbc: readCookie('_fbc'),
      };

      // Lead fires on every valid submit, before the server answers (GitHub Pages has no /api/lead);
      // eventID lets the Conversions API deduplicate it once the server side is live.
      if (window.fbq) window.fbq('track', 'Lead', { content_name: unit || lead.intent, content_category: 'VR Krtsanisi' }, { eventID: 'lead_' + lead.lead_id });

      btn.disabled = true; btn.setAttribute('aria-busy', 'true');
      const slow = setTimeout(() => say(T.sending), 300);
      let ok = false;
      try {
        const r = await fetch(form.dataset.endpoint || CONFIG.endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(lead) });
        const data = await r.json().catch(() => ({}));
        ok = r.ok && data && data.ok === true;
      } catch { ok = false; }
      clearTimeout(slow);
      btn.disabled = false; btn.removeAttribute('aria-busy');
      if (!ok) { say(T.failed, true); return; }

      say('');
      $('[data-done-title]', form).textContent = T.thanks.replace('%n', lead.name.split(/\s+/)[0]);
      $('[data-done-text]', form).textContent = T.done.replace('%p', prettyPhone(phone));
      $('.leadcard__body', form).hidden = true; $('[data-done]', form).hidden = false;
      $('[data-done-title]', form).focus({ preventScroll: false });
    });
  });

  /* ---------- the popup: one form, filled for the button that opened it ---------- */
  const modal = $('#lead-modal'); const mform = modal && $('form', modal);
  function openLead(a) {
    if (!modal || typeof modal.showModal !== 'function') return false;
    const kind = a.dataset.lead || 'price';
    let unit = a.dataset.unit || ''; let sum = a.dataset.unitSum || '';
    const lot = a.closest('.lot');
    if (lot) {
      unit = T.lot(lot.dataset.b, lot.dataset.n);
      sum = `${T.bed[lot.dataset.bed] || ''}, ${area(lot.dataset.area)} ${T.sqm}, ${money(lot.dataset.price)}`;
    }
    const ctx = T.ctx[kind] || T.ctx.price;
    resetForm(mform);
    $('[data-f="title"]', mform).textContent = kind === 'unit' && !unit ? T.ctx.price.title : ctx.title.replace(/%u/g, unit);
    $('[data-f="sub"]', mform).textContent = ctx.sub;
    $('[data-f="button"]', mform).textContent = ctx.button;
    $('[data-f="unit"]', mform).value = unit + (sum ? ` (${sum})` : '');
    $('[data-f="intent"]', mform).value = kind;
    $('[data-f="source"]', mform).value = a.dataset.source || kind;
    const line = $('[data-f="unitline"]', mform);
    if (sum) { line.textContent = sum; line.hidden = false; } else line.hidden = true;
    if (menu) menu.removeAttribute('open');
    initPhone($('input[type="tel"]', mform));
    modal.showModal(); document.body.classList.add('is-modal');
    setTimeout(() => { const n = $('input[name="name"]', mform); if (n) n.focus(); }, 60);
    return true;
  }
  if (modal) {
    document.addEventListener('click', (e) => {
      const a = e.target.closest('a[data-lead]');
      if (a && openLead(a)) e.preventDefault();
    });
    $$('a[data-lead]').forEach((a) => a.addEventListener('pointerenter', () => initPhone($('input[type="tel"]', mform)), { once: true }));
    modal.addEventListener('click', (e) => { if (e.target.closest('[data-close]') || e.target === modal) modal.close(); });
    modal.addEventListener('close', () => document.body.classList.remove('is-modal'));
  }

  /* ---------- mobile bar: hidden over the hero and while a form is on screen ---------- */
  const bar = $('[data-mbar]');
  if (bar && 'IntersectionObserver' in window) {
    const seen = new Set();
    const sync = () => bar.classList.toggle('is-hidden', seen.size > 0);
    const io = new IntersectionObserver((es) => { es.forEach((e) => (e.isIntersecting ? seen.add(e.target) : seen.delete(e.target))); sync(); }, { threshold: 0.15 });
    [$('.hero'), ...$$('form.leadcard:not(#lead-form-modal)')].filter(Boolean).forEach((el) => io.observe(el));
  }

  /* contacts the owner has not given yet stay hidden instead of pointing nowhere */
  if (CONFIG.whatsapp) {
    $$('[data-wa]').forEach((a) => { a.href = 'https://wa.me/' + CONFIG.whatsapp; a.hidden = false; });
  }
})();

/* Cloudflare Pages Function: POST /api/lead → AmoCRM (API v4, leads/complex + a note with every detail).
 *
 * Variables and secrets in Cloudflare (Pages project → Settings → Variables and secrets):
 *   AMO_DOMAIN          the account host, e.g. agency.amocrm.ru or agency.kommo.com       (required)
 *   AMO_TOKEN           a long-lived token of a private AmoCRM integration, as a Secret   (required)
 *   AMO_PIPELINE_ID     the funnel for new leads                                          (optional)
 *   AMO_STATUS_ID       the stage inside that funnel                                      (optional)
 *   AMO_RESPONSIBLE_ID  the user who gets the lead                                        (optional)
 *
 * The site shows "thank you" only when this answers { ok: true }. Without AMO_DOMAIN and AMO_TOKEN it answers 503,
 * so the form says plainly that nothing was sent. */

const LANG_NAME = { ru: 'RU', ka: 'GE', en: 'EN' };
const UTM = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'];

const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status,
  headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' },
});
const clip = (v, n = 300) => String(v == null ? '' : v).trim().slice(0, n);

export async function onRequestPost({ request, env }) {
  if (!env.AMO_DOMAIN || !env.AMO_TOKEN) return json({ ok: false, error: 'crm_not_configured' }, 503);

  let d;
  try { d = await request.json(); } catch { return json({ ok: false, error: 'bad_json' }, 400); }
  const name = clip(d.name, 120);
  const phone = clip(d.phone, 20);
  if (!name || !/^\+\d{8,15}$/.test(phone)) return json({ ok: false, error: 'name_or_phone' }, 422);

  const email = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(clip(d.email, 200)) ? clip(d.email, 200) : '';
  const unit = clip(d.unit, 80);
  const lang = LANG_NAME[clip(d.lang, 5)] || clip(d.lang, 5).toUpperCase();
  const ip = request.headers.get('CF-Connecting-IP') || '';
  const geo = request.cf ? [request.cf.country, request.cf.city].filter(Boolean).join(', ') : '';

  const contact = {
    first_name: name,
    custom_fields_values: [
      { field_code: 'PHONE', values: [{ value: phone, enum_code: 'MOB' }] },
      ...(email ? [{ field_code: 'EMAIL', values: [{ value: email, enum_code: 'WORK' }] }] : []),
    ],
  };
  const tags = [{ name: 'VR Krtsanisi' }, { name: 'Сайт ' + lang }];
  if (unit) tags.push({ name: unit });

  const lead = {
    name: `VR Krtsanisi: ${unit || 'заявка с сайта'} (${lang})`,
    ...(env.AMO_PIPELINE_ID ? { pipeline_id: Number(env.AMO_PIPELINE_ID) } : {}),
    ...(env.AMO_STATUS_ID ? { status_id: Number(env.AMO_STATUS_ID) } : {}),
    ...(env.AMO_RESPONSIBLE_ID ? { responsible_user_id: Number(env.AMO_RESPONSIBLE_ID) } : {}),
    _embedded: { contacts: [contact], tags },
  };
  // UTM go into AmoCRM's own tracking fields (field codes UTM_SOURCE and so on) when the account has them
  const utmFields = UTM.filter((k) => clip(d[k])).map((k) => ({ field_code: k.toUpperCase(), values: [{ value: clip(d[k], 250) }] }));
  if (clip(d.fbclid)) utmFields.push({ field_code: 'FBCLID', values: [{ value: clip(d.fbclid, 250) }] });

  const api = `https://${env.AMO_DOMAIN.replace(/^https?:\/\//, '').replace(/\/.*$/, '')}/api/v4`;
  const headers = { Authorization: `Bearer ${env.AMO_TOKEN}`, 'Content-Type': 'application/json' };
  const post = (path, body) => fetch(api + path, { method: 'POST', headers, body: JSON.stringify(body) });

  let res = await post('/leads/complex', [{ ...lead, ...(utmFields.length ? { custom_fields_values: utmFields } : {}) }]);
  if (res.status === 400 && utmFields.length) {
    // the account has no such tracking fields: send the lead without them, the note below still carries every UTM
    res = await post('/leads/complex', [lead]);
  }
  if (!res.ok) {
    const text = await res.text().catch(() => '');
    console.log('amo leads/complex', res.status, text.slice(0, 500));
    return json({ ok: false, error: 'crm_rejected', status: res.status }, 502);
  }
  const created = await res.json().catch(() => []);
  const leadId = Array.isArray(created) && created[0] ? created[0].id : null;

  if (leadId) {
    const lines = [
      `Квартира: ${unit || 'не выбрана'}`,
      `Кнопка: ${clip(d.intent, 40)} / ${clip(d.source, 60)}`,
      `Язык страницы: ${lang}`,
      `Телефон: ${phone}`,
      email && `Email: ${email}`,
      ...UTM.map((k) => clip(d[k]) && `${k}: ${clip(d[k], 250)}`),
      clip(d.fbclid) && `fbclid: ${clip(d.fbclid, 250)}`,
      `Страница: ${clip(d.page, 400)}`,
      clip(d.referrer) && `Откуда пришёл: ${clip(d.referrer, 400)}`,
      ip && `IP: ${ip}${geo ? ' (' + geo + ')' : ''}`,
      `ID заявки на сайте: ${clip(d.lead_id, 60)}`,
    ].filter(Boolean);
    await post(`/leads/${leadId}/notes`, [{ note_type: 'common', params: { text: lines.join('\n') } }]).catch(() => {});
  }
  return json({ ok: true, id: leadId });
}

export function onRequest() {
  return json({ ok: false, error: 'method' }, 405);
}

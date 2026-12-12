// URL だけの段落（`<https://...>` や URL を1行ずつ並べたもの）をリンクカードにする。
// ビルド時にページの OGP（タイトル・説明・画像）を取得し、src/link-card-cache.json に保存する。
// 取得に失敗した URL は普通のリンクのまま残す。キャッシュを消せば取り直す。
import fs from 'node:fs';
import path from 'node:path';

const CACHE_FILE = path.resolve('src/link-card-cache.json');
const TIMEOUT_MS = 8000;

let cache;
function loadCache() {
  if (!cache) {
    try { cache = JSON.parse(fs.readFileSync(CACHE_FILE, 'utf8')); } catch { cache = {}; }
  }
  return cache;
}
function saveCache() {
  const sorted = Object.fromEntries(Object.entries(cache).sort(([a], [b]) => a.localeCompare(b)));
  fs.writeFileSync(CACHE_FILE, JSON.stringify(sorted, null, 2) + '\n');
}

const ENTITIES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', hellip: '…', mdash: '—', ndash: '–' };
function decode(s) {
  // &amp;hellip; のような二重エスケープもあるので2回ほどく
  for (let i = 0; i < 2; i++) {
    s = s.replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (m, e) => {
      if (e[0] === '#') return String.fromCodePoint(e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10));
      return ENTITIES[e.toLowerCase()] ?? m;
    });
  }
  return s.trim();
}
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function meta(html, keys) {
  for (const key of keys) {
    for (const tag of html.match(/<meta\b[^>]*>/gi) ?? []) {
      const name = tag.match(/\b(?:property|name)\s*=\s*["']([^"']+)["']/i)?.[1];
      if (name?.toLowerCase().split(/\s+/).includes(key)) {
        const content = tag.match(/\bcontent\s*=\s*"([^"]*)"|\bcontent\s*=\s*'([^']*)'/i);
        const v = content?.[1] ?? content?.[2];
        if (v) return decode(v);
      }
    }
  }
}

// YouTube のページは OGP が取れないことがあるので、公式の oEmbed から取る
async function fetchYouTube(url) {
  const res = await fetch(`https://www.youtube.com/oembed?format=json&url=${encodeURIComponent(url)}`, {
    signal: AbortSignal.timeout(TIMEOUT_MS),
  });
  if (!res.ok) throw new Error(`oEmbed HTTP ${res.status}`);
  const o = await res.json();
  return { title: o.title, description: o.author_name ? `YouTube · ${o.author_name}` : '', image: o.thumbnail_url ?? '' };
}

async function fetchOgp(url) {
  if (/^https?:\/\/(www\.|m\.)?(youtube\.com|youtu\.be)\//.test(url)) return fetchYouTube(url);
  const res = await fetch(url, {
    headers: { 'user-agent': 'Mozilla/5.0 (compatible; link-card/1.0)', accept: 'text/html' },
    redirect: 'follow',
    signal: AbortSignal.timeout(TIMEOUT_MS),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const html = (await res.text()).slice(0, 500_000);
  const title = meta(html, ['og:title', 'twitter:title']) ?? decode(html.match(/<title[^>]*>([^<]*)<\/title>/i)?.[1] ?? '');
  if (!title) throw new Error('no title');
  let image = meta(html, ['og:image', 'twitter:image', 'twitter:image:src']);
  if (image) image = new URL(image, res.url).href;
  return { title, description: meta(html, ['og:description', 'twitter:description', 'description']) ?? '', image: image ?? '' };
}

function card(url, o) {
  const site = new URL(url).hostname.replace(/^www\./, '');
  return `<a class="linkcard" href="${esc(url)}">`
    + (o.image ? `<img src="${esc(o.image)}" alt="" loading="lazy">` : '')
    + '<span class="linkcard-body">'
    + `<span class="linkcard-title">${esc(o.title)}</span>`
    + (o.description ? `<span class="linkcard-desc">${esc(o.description)}</span>` : '')
    + `<span class="linkcard-site">${esc(site)}</span>`
    + '</span></a>';
}

// 段落の中身が「テキストが URL そのもののリンク」と改行・空白だけなら、その URL の一覧を返す
function soleUrls(node) {
  const urls = [];
  for (const c of node.children) {
    if (c.type === 'text' && !c.value.trim()) continue;
    if (c.type === 'break') continue;
    if (c.type === 'link' && /^https?:\/\//.test(c.url) && c.children.length === 1
      && c.children[0].type === 'text' && c.children[0].value === c.url) { urls.push(c.url); continue; }
    return null;
  }
  return urls.length ? urls : null;
}

function collect(node, out) {
  for (const [i, c] of (node.children ?? []).entries()) {
    if (c.type === 'paragraph') {
      const urls = soleUrls(c);
      if (urls) out.push({ parent: node, index: i, urls });
    } else collect(c, out);
  }
}

export default function remarkLinkCard() {
  return async (tree, file) => {
    const found = [];
    collect(tree, found);
    if (!found.length) return;
    const c = loadCache();
    let changed = false;
    await Promise.all([...new Set(found.flatMap((f) => f.urls))].filter((u) => !c[u]).map(async (u) => {
      try { c[u] = await fetchOgp(u); changed = true; } catch (e) {
        console.warn(`[link-card] ${u}: ${e.message}（普通のリンクのまま）`);
      }
    }));
    if (changed) saveCache();
    // 後ろから置き換えると index がずれない
    // 取れなかった URL はその URL だけの段落（普通のリンク）にする
    for (const { parent, index, urls } of found.reverse()) {
      if (!urls.some((u) => c[u])) continue;
      parent.children.splice(index, 1, ...urls.map((u) => (c[u]
        ? { type: 'html', value: card(u, c[u]) }
        : { type: 'paragraph', children: [{ type: 'link', url: u, children: [{ type: 'text', value: u }] }] })));
    }
  };
}

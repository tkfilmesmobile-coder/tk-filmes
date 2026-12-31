// O Safari do iPhone só toca vídeo se o servidor entregar o arquivo em partes
// (pedido "Range: bytes=..." → resposta 206). Os arquivos estáticos do Cloudflare
// devolvem sempre o arquivo inteiro (200), então aqui a gente recorta.
export default {
  async fetch(req, env) {
    const range = req.headers.get('Range');
    const semRange = new Request(req.url, { method: req.method, headers: filtrar(req.headers) });
    const res = await env.ASSETS.fetch(semRange);
    if (!range || res.status !== 200) return comCabecalhos(res);

    const corpo = await res.arrayBuffer();
    const total = corpo.byteLength;
    const m = /^bytes=(\d*)-(\d*)$/.exec(range.trim());
    if (!m || (m[1] === '' && m[2] === '')) return comCabecalhos(new Response(corpo, res));
    let ini, fim;
    if (m[1] === '') { ini = Math.max(0, total - Number(m[2])); fim = total - 1; }      // últimos N bytes
    else { ini = Number(m[1]); fim = m[2] === '' ? total - 1 : Math.min(Number(m[2]), total - 1); }
    if (ini >= total || ini > fim) {
      return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${total}` } });
    }
    const h = new Headers(res.headers);
    h.set('Content-Range', `bytes ${ini}-${fim}/${total}`);
    h.set('Content-Length', String(fim - ini + 1));
    h.set('Accept-Ranges', 'bytes');
    return new Response(req.method === 'HEAD' ? null : corpo.slice(ini, fim + 1), { status: 206, headers: h });
  }
};
function filtrar(headers) {
  const h = new Headers(headers);
  h.delete('Range'); h.delete('If-Range');
  return h;
}
function comCabecalhos(res) {
  const r = new Response(res.body, res);
  r.headers.set('Accept-Ranges', 'bytes');
  return r;
}

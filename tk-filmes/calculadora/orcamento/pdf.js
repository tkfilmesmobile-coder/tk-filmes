// Desenha o orçamento em PDF, com a marca da TK (mesmo visual dos orçamentos enviados por proposta).
// Roda no navegador do cliente: nada sai do aparelho dele. Sem biblioteca de fora.
import { TRILHAS, calcular, reais } from '../calculo.js';

const CORES = { fundo: 'FAF6F3', circulo: 'F3E7DC', caramelo: 'CD9365', tinta: '5A3A2E', cinza: '7D6B60', linha: 'EADDD2', card: 'FFFFFF', destaque: 'FBEFE4' };
const L = 595.28, A = 841.89, M = 54; // A4 em pontos e a margem
const n = (v) => +v.toFixed(2);
const rgb = (c) => [0, 2, 4].map((i) => n(parseInt(CORES[c].slice(i, i + 2), 16) / 255)).join(' ');

// letras fora do alfabeto ocidental (emoji, por exemplo) não existem na fonte: saem do texto
const EXTRAS = { '€': 128, '‚': 130, '„': 132, '…': 133, '‘': 145, '’': 146, '“': 147, '”': 148, '•': 149, '–': 150, '—': 151 };
const codigos = (s) => [...String(s).normalize('NFC')].map((ch) => EXTRAS[ch] ?? ch.codePointAt(0)).filter((c) => (c >= 32 && c < 127) || (c >= 160 && c < 256) || Object.values(EXTRAS).includes(c));

let marca, fontes;
async function carregar() {
  const pegar = async (arq) => { const r = await fetch(new URL(arq, import.meta.url)); if (!r.ok) throw new Error(`${arq}: ${r.status}`); return r; };
  marca ??= await (await pegar('marca.json')).json();
  fontes ??= Object.fromEntries(await Promise.all(Object.keys(marca.fontes).map(async (p) => [p, new Uint8Array(await (await pegar(`montserrat-${p}.ttf`)).arrayBuffer())])));
}

function pagina() {
  const o = [];
  const largura = (s, tam, peso, esp = 0) => { const c = codigos(s); return c.reduce((x, k) => x + marca.fontes[peso].larguras[k - 32], 0) * tam / 1000 + esp * Math.max(0, c.length - 1); };
  return {
    largura,
    cru: (s) => o.push(s),
    // y conta de cima pra baixo, até a linha de base da letra
    texto(s, x, y, { tam = 10, peso = 400, cor = 'tinta', esp = 0, fim = false } = {}) {
      if (fim) x -= largura(s, tam, peso, esp);
      const hex = codigos(s).map((c) => c.toString(16).padStart(2, '0')).join('');
      o.push(`BT /F${peso} ${tam} Tf ${rgb(cor)} rg ${esp} Tc ${n(x)} ${n(A - y)} Td <${hex}> Tj ET`);
    },
    fio: (x1, y, x2, cor = 'linha', esp = 0.75) => o.push(`${rgb(cor)} RG ${esp} w ${n(x1)} ${n(A - y)} m ${n(x2)} ${n(A - y)} l S`),
    caixa(x, y, w, h, r, cor, borda) {
      const k = r * 0.5523, b = A - y - h, t = A - y, f = x + w;
      o.push(`${rgb(cor)} rg ${rgb(borda)} RG 0.75 w ${[
        `${n(x + r)} ${n(b)} m`, `${n(f - r)} ${n(b)} l`, `${n(f - r + k)} ${n(b)} ${n(f)} ${n(b + r - k)} ${n(f)} ${n(b + r)} c`,
        `${n(f)} ${n(t - r)} l`, `${n(f)} ${n(t - r + k)} ${n(f - r + k)} ${n(t)} ${n(f - r)} ${n(t)} c`,
        `${n(x + r)} ${n(t)} l`, `${n(x + r - k)} ${n(t)} ${n(x)} ${n(t - r + k)} ${n(x)} ${n(t - r)} c`,
        `${n(x)} ${n(b + r)} l`, `${n(x)} ${n(b + r - k)} ${n(x + r - k)} ${n(b)} ${n(x + r)} ${n(b)} c`].join(' ')} b`);
    },
    circulo(x, y, r, cor) {
      const k = r * 0.5523, c = A - y;
      o.push(`${rgb(cor)} rg ${n(x - r)} ${n(c)} m ${n(x - r)} ${n(c + k)} ${n(x - k)} ${n(c + r)} ${n(x)} ${n(c + r)} c ${n(x + k)} ${n(c + r)} ${n(x + r)} ${n(c + k)} ${n(x + r)} ${n(c)} c ${n(x + r)} ${n(c - k)} ${n(x + k)} ${n(c - r)} ${n(x)} ${n(c - r)} c ${n(x - k)} ${n(c - r)} ${n(x - r)} ${n(c - k)} ${n(x - r)} ${n(c)} c f`);
    },
    fim: () => o.join('\n'),
  };
}

function desenhar(trilha, r, data) {
  const p = pagina(), dir = L - M, nome = TRILHAS[trilha].nome;
  p.cru(`${rgb('fundo')} rg 0 0 ${L} ${A} re f`);
  p.circulo(465, 0, 187, 'circulo');

  const alt = 44, k = alt / marca.logo.altura;
  p.cru(`q ${n(k * 1000) / 1000} 0 0 ${n(k * 1000) / 1000} ${M} ${n(A - 52 - alt)} cm ${marca.logo.desenho} Q`);
  p.texto('Orçamento de serviços', dir, 66, { tam: 8.6, cor: 'cinza', fim: true });
  p.texto('Simulação pelo site', dir, 80, { tam: 8.6, peso: 600, fim: true });
  p.texto(data.toLocaleDateString('pt-BR', { day: 'numeric', month: 'long', year: 'numeric' }), dir, 94, { tam: 8.6, cor: 'cinza', fim: true });
  p.fio(M, 120, dir);

  p.texto('ORÇAMENTO ESTIMADO', M, 154, { tam: 7.6, peso: 600, cor: 'caramelo', esp: 2.4 });
  p.texto(nome, M, 190, { tam: 29, esp: -0.3 });
  p.texto('O que você escolheu na calculadora da TK Filmes.', M, 214, { tam: 10.5, cor: 'cinza' });

  // tabela
  let y = 240;
  const alturaLinha = Math.min(44, 300 / r.linhas.length);
  p.caixa(M, y, dir - M, 28 + r.linhas.length * alturaLinha, 8, 'card', 'linha');
  p.texto('SERVIÇO', M + 16, y + 18, { tam: 6.8, peso: 600, cor: 'cinza', esp: 1.6 });
  p.texto('QUANTIDADE', dir - 16, y + 18, { tam: 6.8, peso: 600, cor: 'cinza', esp: 1.6, fim: true });
  y += 28;
  for (const [servico, detalhe, quantidade] of r.linhas) {
    const meio = y + alturaLinha / 2;
    p.fio(M, y, dir);
    p.texto(servico, M + 16, detalhe ? meio - 1.5 : meio + 3.5, { tam: 10.2, peso: 600 });
    if (detalhe) p.texto(detalhe, M + 16, meio + 11.5, { tam: 8.4, cor: 'cinza' });
    p.texto(quantidade, dir - 16, meio + 3.8, { tam: 10.6, peso: 600, fim: true });
    y += alturaLinha;
  }

  // valor
  y += 22;
  const alto = 104;
  p.caixa(M, y, dir - M, alto, 8, 'destaque', 'caramelo');
  p.texto(r.porMes ? 'VALOR ESTIMADO POR MÊS' : 'VALOR ESTIMADO', M + 20, y + 27, { tam: 7.4, peso: 600, cor: 'caramelo', esp: 2.2 });
  let x = M + 20;
  for (const [s, tam, peso, cor] of [[reais(r.de), 31, 500, 'tinta'], ['a', 14, 400, 'cinza'], [reais(r.ate), 31, 500, 'tinta']]) {
    p.texto(s, x, y + 63, { tam, peso, cor });
    x += p.largura(s, tam, peso) + 10;
  }
  const nota = r.locomocao ? 'Mais a taxa de locomoção, que depende do local da gravação.'
    : r.porEdicao ? 'O valor muda conforme a edição: da mais simples à mais elaborada.'
      : r.descontoPct ? 'Com o desconto pela quantidade já aplicado.' : 'Média calculada a partir do que você escolheu.';
  p.texto(nota, M + 20, y + 86, { tam: 9, cor: 'cinza' });
  y += alto + 26;

  // próximo passo
  p.cru(`${rgb('caramelo')} rg ${M} ${n(A - y - 34)} 1.5 34 re f`);
  p.texto('Esta é uma estimativa.', M + 14, y + 12, { tam: 10, peso: 600 });
  p.texto('Fale com nossa equipe para ter um orçamento mais preciso: (82) 9 9120-2604.', M + 14, y + 28, { tam: 9.4, cor: 'cinza' });

  p.fio(M, A - 62, dir);
  p.texto('TK MOVIES · Produção Audiovisual e Criativa · CNPJ: 62.942.423/0001-88', M, A - 44, { tam: 8, cor: 'cinza' });
  p.texto('Email: tkfilmesmobile@gmail.com · Telefone: (82) 9 9120-2604', M, A - 31, { tam: 8, cor: 'cinza' });
  return p.fim();
}

// junta os pedaços no formato de arquivo PDF
function montar(conteudo, titulo) {
  const txt = new TextEncoder(), partes = [], inicio = [];
  let tam = 0;
  const por = (b) => { if (typeof b === 'string') b = txt.encode(b); partes.push(b); tam += b.length; };
  const obj = (i, dic, dados) => {
    inicio[i] = tam;
    if (dados === undefined) return por(`${i} 0 obj\n${dic}\nendobj\n`);
    const b = typeof dados === 'string' ? txt.encode(dados) : dados;
    por(`${i} 0 obj\n<< ${dic} /Length ${b.length} >>\nstream\n`); por(b); por('\nendstream\nendobj\n');
  };
  const utf16 = (s) => `<FEFF${[...Array(s.length).keys()].map((i) => s.charCodeAt(i).toString(16).padStart(4, '0')).join('')}>`;
  const pesos = Object.keys(marca.fontes);
  por('%PDF-1.5\n'); por(new Uint8Array([37, 226, 227, 207, 211, 10]));
  obj(1, '<< /Type /Catalog /Pages 2 0 R /Lang (pt-BR) /ViewerPreferences << /DisplayDocTitle true >> >>');
  obj(2, '<< /Type /Pages /Kids [3 0 R] /Count 1 >>');
  obj(3, `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${L} ${A}] /Contents 4 0 R /Resources << /Font << ${pesos.map((p, i) => `/F${p} ${6 + i * 3} 0 R`).join(' ')} >> >> >>`);
  obj(4, '', conteudo);
  obj(5, `<< /Title ${utf16(titulo)} /Author (TK Filmes) >>`);
  pesos.forEach((p, i) => {
    const f = marca.fontes[p], id = 6 + i * 3, nome = `TKFILM+Montserrat-${p}`;
    obj(id, `<< /Type /Font /Subtype /TrueType /BaseFont /${nome} /Encoding /WinAnsiEncoding /FirstChar 32 /LastChar 255 /Widths [${f.larguras.join(' ')}] /FontDescriptor ${id + 1} 0 R >>`);
    obj(id + 1, `<< /Type /FontDescriptor /FontName /${nome} /Flags 32 /FontBBox [${f.caixa.join(' ')}] /ItalicAngle 0 /Ascent ${f.sobe} /Descent ${f.desce} /CapHeight ${f.maiuscula} /StemV 80 /FontFile2 ${id + 2} 0 R >>`);
    obj(id + 2, `/Length1 ${fontes[p].length}`, fontes[p]);
  });
  const xref = tam;
  por(`xref\n0 ${inicio.length}\n0000000000 65535 f \n${inicio.slice(1).map((v) => `${String(v).padStart(10, '0')} 00000 n \n`).join('')}trailer\n<< /Size ${inicio.length} /Root 1 0 R /Info 5 0 R >>\nstartxref\n${xref}\n%%EOF\n`);
  return new Blob(partes, { type: 'application/pdf' });
}

// data: 'AAAA-MM-DD' de quando o cliente fez a simulação
export async function gerarPdf(cfg, trilha, escolhas, data) {
  await carregar();
  const nome = `Orçamento TK Filmes - ${TRILHAS[trilha].nome}`;
  return { blob: montar(desenhar(trilha, calcular(cfg, trilha, escolhas), new Date(`${data}T12:00:00`)), nome), arquivo: `${nome}.pdf` };
}

export function baixar({ blob, arquivo }) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob); a.download = arquivo;
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 60000);
}

export const hoje = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };

// Confere a conta contra os preços reais já praticados. Rodar: node testes.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { calcular, escolhasIniciais, precoHoras, precoGravacao, pctDesconto, escreverPedido, lerPedido, TRILHAS } from './calculo.js';

// valores fixos aqui, pra mudar preço no painel não quebrar o teste
const cfg = {
  whatsapp: '0', minimo: 250, faixa: { menos: 5, mais: 10 },
  descontos: [{ acima: 8, pct: 5 }, { acima: 15, pct: 10 }],
  captacao: { hora: 100, diaria4h: 300 },
  avulso: { ativo: true, video: 100, arte: 50, primeiraHora: 45, edicaoDe: 100, edicaoAte: 100 },
  evento: { ativo: true, video: 100, stories: 50, deslocamento: 50 },
  mensal: { ativo: true, video: 60, arte: 30, diaria: 100, gestao: 0 },
  extras: [{ id: 'u', nome: 'Urgência', preco: 80, trilhas: ['avulso'], ativo: true }],
};
const total = (t, e) => calcular(cfg, t, { ...escolhasIniciais(cfg, t), ...e }).total;

// orçamento do casamento da Cris (valor normal de cada pacote): 800, 900 e 1.200
assert.equal(total('evento', { servico: 0, horas: 4, videos: 5 }), 800);
assert.equal(total('evento', { servico: 0, horas: 4, videos: 6 }), 900);
assert.equal(total('evento', { servico: 0, horas: 6, videos: 7 }), 1200);
// Alexia Torres: cobertura de 2 horas por 200
assert.equal(precoHoras(cfg, 2), 200);
// casamento da Edilene: 3 horas, stories ao vivo e 1 vídeo do feed por 450
assert.equal(total('evento', { servico: 2, horas: 3, videos: 1 }), 450);
// só Story Maker: paga as horas, e os vídeos escondidos não contam
assert.equal(total('evento', { servico: 1, horas: 2, videos: 9 }), 200);
// evento só libera depois de escolher o serviço
assert.equal(calcular(cfg, 'evento', escolhasIniciais(cfg, 'evento')).liberado, false);
// o endereço do PDF leva e traz o mesmo pedido, e não aceita número fora da barra
for (const [t, e] of [['avulso', { videos: 2, gravar: 1, horas: 3, local: 'Murici & região' }], ['evento', { servico: 2, horas: 5, videos: 3, fora: 1 }], ['mensal', { videos: 12, artes: 0, diarias: 2 }]]) {
  const ida = { ...escolhasIniciais(cfg, t), ...e }, volta = lerPedido(cfg, escreverPedido(cfg, t, ida, '2026-12-12'));
  assert.deepEqual([volta.trilha, volta.e, volta.data], [t, ida, '2026-12-12']);
}
assert.equal(lerPedido(cfg, 't=avulso&videos=999&artes=-5').e.videos, 20);
assert.equal(lerPedido(cfg, 't=constructor'), null);
// horas: nunca diminui quando aumenta
for (let h = 3; h <= 12; h++) assert.ok(precoHoras(cfg, h) >= precoHoras(cfg, h - 1));

// gravação avulsa: 1 hora pelo valor da primeira, 4 horas pela diária, e sempre subindo
assert.deepEqual([1, 2, 3, 4, 5].map((h) => precoGravacao(cfg, h)), [45, 130, 215, 300, 400]);
// o exemplo da Talyta (12/12/2026): 2 vídeos + 1 hora de gravação, no máximo 150, com a locomoção à parte
{
  const real = JSON.parse(readFileSync(new URL('./precos.json', import.meta.url), 'utf8'));
  const x = calcular(real, 'avulso', { videos: 2, artes: 0, gravar: 1, horas: 1, local: 'Murici' });
  console.log(`2 vídeos + 1 hora, com os preços de hoje: ${x.de} a ${x.ate} (liberado: ${x.liberado}, locomoção à parte: ${x.locomocao})`);
  const dela = { ...cfg, minimo: 120, avulso: { ativo: true, video: 45, arte: 45, primeiraHora: 45, edicaoDe: 50, edicaoAte: 100 } };
  const y = calcular(dela, 'avulso', { videos: 2, artes: 0, gravar: 1, horas: 1 });
  assert.ok(y.liberado && y.ate === 150 && y.locomocao);
  // e 2 vídeos com os arquivos do cliente: de 100 (edição tranquila) a 200
  const z = calcular(dela, 'avulso', { videos: 2, artes: 0, gravar: 0 });
  assert.deepEqual([z.de, z.ate, z.porEdicao], [100, 200, true]);
}

// desconto: só acima de 8 e acima de 15
assert.deepEqual([8, 9, 15, 16].map((n) => pctDesconto(cfg, n)), [0, 5, 5, 10]);
assert.equal(total('avulso', { videos: 10 }), 950);
// hora de gravação não entra no desconto
assert.equal(total('avulso', { videos: 10, gravar: 1, horas: 4 }), 1250);
// horas escolhidas não contam com a gravação desligada
assert.equal(total('avulso', { videos: 3, gravar: 0, horas: 8 }), 300);

// pedido mínimo: só segura gravação sozinha. Com 1 vídeo ou 1 arte, sempre libera
const lib = (e) => calcular(cfg, 'avulso', { ...escolhasIniciais(cfg, 'avulso'), ...e }).liberado;
assert.equal(lib({}), false);
for (let n = 1; n <= 20; n++) for (const gravar of [0, 1]) assert.ok(lib({ videos: n, gravar }) && lib({ artes: n, gravar }));
assert.equal(lib({ gravar: 1, horas: 1 }), false);
assert.equal(lib({ gravar: 1, horas: 4 }), true);

// faixa: -5% e +10%, na dezena
const r = calcular(cfg, 'evento', { ...escolhasIniciais(cfg, 'evento'), servico: 0, horas: 4, videos: 5 });
assert.deepEqual([r.de, r.ate], [760, 880]);

// deslocamento e extra
assert.equal(total('evento', { servico: 0, fora: 1 }) - total('evento', { servico: 0, fora: 0 }), 50);
assert.equal(total('avulso', { videos: 3, extra_u: 1 }), 380);

// arrastar pra cima nunca barateia, em nenhuma barra
for (const t of Object.keys(TRILHAS)) for (const c of TRILHAS[t].controles.filter((c) => c.tipo === 'barra')) {
  let antes = -1;
  for (let v = c.min; v <= c.max; v += c.passo) {
    const x = total(t, { gravar: 1, servico: 2, [c.id]: v });
    assert.ok(x >= antes, `${t}.${c.id}=${v} ficou mais barato`);
    antes = x;
  }
}
console.log('Conta certa: todos os testes passaram.');

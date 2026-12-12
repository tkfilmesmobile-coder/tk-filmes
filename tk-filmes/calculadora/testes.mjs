// Confere a conta contra os preços reais já praticados. Rodar: node testes.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { calcular, escolhasIniciais, precoHoras, precoGravacao, pctDesconto, TRILHAS } from './calculo.js';

// valores fixos aqui, pra mudar preço no painel não quebrar o teste
const cfg = {
  whatsapp: '0', minimo: 250, faixa: { menos: 5, mais: 10 },
  descontos: [{ acima: 8, pct: 5 }, { acima: 15, pct: 10 }],
  captacao: { hora: 100, diaria4h: 300 },
  avulso: { ativo: true, video: 100, arte: 50, primeiraHora: 45 },
  evento: { ativo: true, video: 100, deslocamento: 50 },
  mensal: { ativo: true, video: 60, arte: 30, diaria: 100, gestao: 0 },
  extras: [{ id: 'u', nome: 'Urgência', preco: 80, trilhas: ['avulso'], ativo: true }],
};
const total = (t, e) => calcular(cfg, t, { ...escolhasIniciais(cfg, t), ...e }).total;

// orçamento do casamento da Cris (valor normal de cada pacote): 800, 900 e 1.200
assert.equal(total('evento', { horas: 4, videos: 5 }), 800);
assert.equal(total('evento', { horas: 4, videos: 6 }), 900);
assert.equal(total('evento', { horas: 6, videos: 7 }), 1200);
// Alexia Torres: cobertura de 2 horas por 200
assert.equal(precoHoras(cfg, 2), 200);
// horas: nunca diminui quando aumenta
for (let h = 3; h <= 12; h++) assert.ok(precoHoras(cfg, h) >= precoHoras(cfg, h - 1));

// gravação avulsa: 1 hora pelo valor da primeira, 4 horas pela diária, e sempre subindo
assert.deepEqual([1, 2, 3, 4, 5].map((h) => precoGravacao(cfg, h)), [45, 130, 215, 300, 400]);
// o exemplo da Talyta (12/12/2026): 2 vídeos + 1 hora de gravação, no máximo 150, com a locomoção à parte
{
  const real = JSON.parse(readFileSync(new URL('./precos.json', import.meta.url), 'utf8'));
  const x = calcular(real, 'avulso', { videos: 2, artes: 0, gravar: 1, horas: 1, local: 'Murici' });
  console.log(`2 vídeos + 1 hora, com os preços de hoje: ${x.de} a ${x.ate} (liberado: ${x.liberado}, locomoção à parte: ${x.locomocao})`);
  const dela = { ...cfg, minimo: 120, avulso: { ativo: true, video: 45, arte: 45, primeiraHora: 45 } };
  const y = calcular(dela, 'avulso', { videos: 2, artes: 0, gravar: 1, horas: 1 });
  assert.ok(y.liberado && y.ate === 150 && y.locomocao);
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
const r = calcular(cfg, 'evento', { ...escolhasIniciais(cfg, 'evento'), horas: 4, videos: 5 });
assert.deepEqual([r.de, r.ate], [760, 880]);

// deslocamento e extra
assert.equal(total('evento', { fora: 1 }) - total('evento', { fora: 0 }), 50);
assert.equal(total('avulso', { videos: 3, extra_u: 1 }), 380);

// arrastar pra cima nunca barateia, em nenhuma barra
for (const t of Object.keys(TRILHAS)) for (const c of TRILHAS[t].controles.filter((c) => c.tipo === 'barra')) {
  let antes = -1;
  for (let v = c.min; v <= c.max; v += c.passo) {
    const x = total(t, { gravar: 1, [c.id]: v });
    assert.ok(x >= antes, `${t}.${c.id}=${v} ficou mais barato`);
    antes = x;
  }
}
console.log('Conta certa: todos os testes passaram.');

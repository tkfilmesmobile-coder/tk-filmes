# Convite digital · Família Kumy Brandão

Site estático (HTML, CSS, JS, vídeo MP4 e imagens WebP; GSAP 3.13 + ScrollTrigger vêm do cdnjs). Não precisa de build nem de servidor especial.
Estética: Manual de Direção de Arte v1.0 (`Manual_Direcao_de_Arte_Site_Convite.pdf`) — tokens de cor e fonte no topo de `css/base.css`.

## Mudar textos, data, local, WhatsApp e lista
Tudo em **`js/config.js`**. Campo vazio vira "em breve" ou some sozinho:
- `evento.data`: `'AAAA-MM-DDTHH:MM'` (ex.: `'2027-05-15T19:00'`)
- `local.nome`, `local.endereco`, `local.cidade`, `local.mapa` (link exato do Google Maps, opcional)
- `whatsapp.numero`: só dígitos, com 55 + DDD (também recebe as confirmações de presença)
- `confirmacao`: texto do botão, mensagem pronta (`{nome}` vira o nome digitado) e destino (`porWhatsapp: true` hoje; `endereco` se um dia houver lista online)
- `som`: arquivos da música (`refrao`, `instrumental`) e `efeitos: true/false`; tirar `refrao` desliga a tela "toque para começar"
- `presentes.ambientes`: incluir, tirar ou renomear ambientes e itens
- `presentes.inspiracoes[].imagem`: foto recortada (PNG/WebP com fundo transparente) no lugar do desenho
- Link personalizado por convidado: `index.html?para=Maria` → "Para Maria" acima dos nomes, na abertura

## Testar no computador
`python -m http.server 5520 --directory clientes/kumy-brandao/convite` e abrir http://localhost:5520
(ou, no Claude Code, a configuração "convite-kumy-brandao" do `.claude/launch.json`).

## Camadas (index.html)
fundo (cinza-quente do vídeo, fixo) · folha (papel + ornamentos + conteúdo) · envelope (o vídeo) · controles.
Só o conteúdo muda com a rolagem; papel, aquarelas, papel sobreposto e moldura ficam parados.
Com música, a introdução começa parada em "toque para começar" (o celular só libera som após um toque).
Estados: carregando → introducao → fechado → desatando → abrindo → revelando → ativo (`html[data-estado]`).

| arquivo | o que faz |
|---|---|
| `js/config.js` | todos os dados editáveis |
| `js/ornamentos.js` | utilitários e ícones de traço fino |
| `js/abertura.js` | introdução ("toque para começar" com música, senão toca sozinha; depois qualquer toque pula pro envelope fechado), vídeo do envelope ao toque, cartão do vídeo vira a folha |
| `js/cenas.js` | partes do convite e a rolagem (GSAP ScrollTrigger) |
| `js/som.js` | música (refrão na abertura → instrumental em loop ao rolar e na lista, mesmo elemento de áudio), efeitos do laço e dos botões, botão de som no canto |
| `js/confirmar.js` | botão "Confirmar presença" → janela com nome completo → WhatsApp com a mensagem pronta |
| `js/main.js` | estados, "pular animação", volta da lista no mesmo ponto |
| `js/ilustracoes.js` + `js/presentes.js` | lista de presentes (`presentes/index.html`) |

## Arquivos gráficos (manual, seção 09) e como refazer
| arquivo | o que é | de onde veio |
|---|---|---|
| `video/introducao.mp4` (+ `introducao-inicio.webp`) | introdução do casal (castelo, alianças, beijo, entregam o envelope), 18,4 s, sem som; termina no mesmo quadro do envelope fechado | vídeo da Talyta (`_fonte/brutos/introducao-whatsapp.mp4`, 26,6 s): cortado em 18,35 s, o ponto que bate com o pôster da abertura |
| `video/abertura.mp4` (+ `abertura-inicio.webp`, `abertura-fim.webp`) | envelope perolado com laço de cetim champanhe se desfazendo e abrindo ao meio, 3,9 s | vídeo gerado pela cliente no Gemini (`_fonte/brutos/abertura-gemini.mp4`, 10 s): cortado de 1,7 s a 7,6 s e acelerado (1,35× no laço, 1,8× nas abas) |
| `audio/refrao.mp3` | refrão cantado de "Chegaste", 26 s, na abertura | `_fonte/musica.py` (de `_fonte/brutos/musica-refrao-original.mp4`, 27,05–53,05 s) |
| `audio/instrumental.mp3` | parte romântica do karaokê (segunda estrofe), 49 s, em loop na rolagem | `_fonte/musica.py` (de `_fonte/brutos/chegaste-karaoke.mp4`, 1:27–2:16; opções A e C em `_fonte/audio/`) |
| `audio/laco.mp3`, `audio/toque.mp3` | cetim + abas do envelope; toque grave dos botões | `_fonte/sons.py` (som do vídeo do Gemini; toque sintetizado) |
| `img/papel.webp` | papel marfim com fibras, ladrilho | `_fonte/papel.py` (copia o papel do cartão do vídeo) |
| `img/canto-a.webp`, `canto-b.webp`, `guirlanda.webp`, `raminho.webp` | aquarelas de oliveira, eucalipto e rosas brancas | FLUX.1 no Hugging Face + `_fonte/aquarela.py` (tira o fundo, suaviza miolos) |
| `img/rasgo-*.webp`, `img/canto-papel.webp` | bordas de papel rasgado com fibras; papel sobreposto do convite | `_fonte/rasgado.py` |

Se o cartão final do vídeo mudar de lugar (vídeo novo), ajustar `CARTAO` no topo de `js/abertura.js`.
O envelope desenhado em SVG da v1 está guardado em `_fonte/arquivo/envelope-desenhado.js`.

Volume da música e dos efeitos fica gravado nos arquivos (o iPhone ignora volume ajustado pelo site): "médio pra baixo", ~-26 dBFS.
Música com direitos autorais: uso privado por escolha do casal.

## Antes de publicar (checklist do relatório v1.1)
- [x] Diagnóstico retirado (2026-12-11)
- [ ] Data, local, endereço e mapa confirmados e testados
- [x] Número de WhatsApp (2026-12-10); falta testar no app de verdade
- [ ] Itens, cores e fotos reais da lista
- [ ] Imagem de prévia (Open Graph) em PNG 1200×630 e `og:image` no `index.html`
- [ ] Teste em iPhone (Safari) e Android (Chrome), inclusive aberto pelo Instagram/WhatsApp
- [ ] Hospedagem com HTTPS (ex.: Cloudflare Pages) e domínio

## Publicado no Cloudflare (2026-12-11)
Worker `misty-brook-cfab` (conta tkfilmesmobile): https://misty-brook-cfab.tkfilmesmobile.workers.dev
Para atualizar: copiar os arquivos públicos para `../entregas/site-convite/` e, em `../publicacao/`, rodar `npx wrangler deploy`.
O código de `publicacao/src/index.js` entrega vídeo e áudio em partes (206): sem isso o iPhone não toca o vídeo.

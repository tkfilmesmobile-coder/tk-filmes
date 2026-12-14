# Calculadora de orçamento da TK

O cliente escolhe o serviço, arrasta as barras e vê uma faixa de preço, sem precisar chamar a Talyta.
No fim, um botão abre o WhatsApp com o pedido já escrito. Projeto da Talyta, feito em 12/12/2026.

**Abrir neste computador:** dois cliques em `abrir.cmd`. A calculadora abre em http://localhost:8124 e o painel em http://localhost:8124/painel/.

## Arquivos

| arquivo | o que é |
|---|---|
| `index.html` | a página do cliente |
| `painel/index.html` | a página da Talyta, pra mudar preços e ligar ou desligar serviços |
| `precos.json` | todos os preços, descontos e regras |
| `orcamento/` | o PDF do orçamento (`pdf.js` desenha, com a fonte e a logo da marca) e a página que o link da mensagem abre |
| `calculo.js` | a conta e as barras de cada serviço (mínimo, máximo, passo) |
| `testes.mjs` | confere a conta: `node testes.mjs` |
| `servidor.py` | abre tudo no computador e salva o que o painel muda |

## Como a conta é feita

- Gravação avulsa: a primeira hora tem preço próprio e o valor sobe por igual até a diária de 4 horas; depois, soma por hora. A locomoção não entra na conta: o resultado mostra "mais a taxa de locomoção" e o local vai no pedido.
- Vídeo com arquivos do cliente: a faixa é própria, da edição simples à elaborada (R$ 50 a R$ 100 cada), sem os -5% e +10%.
- Evento: o cliente escolhe só vídeo pro feed, só Story Maker ou os dois. Sozinho, o Story Maker custa as horas de cobertura; com o vídeo, soma R$ 50.
- Evento: até 4 horas, vale o menor entre hora a hora e a diária; depois da quarta, soma por hora.
- Desconto: 5% acima de 8 e 10% acima de 15, separado pra vídeos e pra artes. Hora, visita e deslocamento não têm desconto.
- O botão "Ver orçamento" abre com 1 vídeo ou 1 arte, seja qual for o valor. O pedido mínimo (R$ 120) só segura gravação sozinha, sem nada pra editar.
- A faixa vai de 5% abaixo a 10% acima do valor, arredondada pra dezena.

## De onde vieram os preços iniciais

| preço | base |
|---|---|
| avulso: vídeo R$ 45, primeira hora R$ 45 | exemplo da Talyta (12/12/2026): 2 vídeos com 1 hora de gravação, no máximo R$ 150, mais locomoção. O fim da faixa (+10%) dá esse máximo |
| evento: vídeo R$ 100, hora R$ 100; diária de 4 horas R$ 300 (evento e avulso) | valor normal nos orçamentos da Alexia (11/2026) e do casamento da Cris (12/2026) |
| mensal: vídeo R$ 60, visita R$ 100 | chega perto dos planos da AM Moda Praia (R$ 400, R$ 600 e R$ 800) |
| artes: mesmo valor do vídeo (R$ 45 avulsa, R$ 60 no mês) | definido pela Talyta em 12/12/2026 |
| vídeo com arquivos do cliente, R$ 50 a R$ 100 | Talyta, 12/12/2026: 2 vídeos por R$ 100 (edição tranquila) até R$ 200 |
| Story Maker junto com o vídeo, + R$ 50 | calculado pelo contrato da Edilene: 3 horas, stories e 1 vídeo por R$ 450. Ainda a confirmar |
| deslocamento R$ 50, urgência R$ 100 | **estimativa, sem orçamento antigo pra comparar.** O painel marca como "Valor provisório" |

## Pra pôr no ar

**2026-12-12:** o `../bio/publicar.py` monta a calculadora sem o painel, junto com a bio e o portfólio. Preço novo só aparece no ar depois de rodar ele e enviar o zip de novo. A lista abaixo vale pro dia em que o painel for pro ar.

O plano do site é o Cloudflare (`_contexto/agora.md`). Falta:

1. Confirmar os valores provisórios.
2. **Login do painel.** Hoje ele só funciona dentro do computador, então não tem senha. No ar, sugestão: Cloudflare Access na pasta
   `/painel` e no endereço `/salvar` (entra só o email da Talyta, com código), e os preços guardados no Cloudflare KV.
   Nunca pôr senha dentro da página: qualquer pessoa consegue ler. Nunca publicar o `/salvar` sem esse login.
3. O PDF vai como **link** na mensagem: o WhatsApp não deixa um site anexar arquivo sozinho. O link só abre em outro aparelho com o site no ar.
4. O botão "Conheça nossos trabalhos" abre `portfolio/` (aqui, o `servidor.py` mostra o `site-prototipo-dez`). No ar, publicar o site novo nesse endereço ou trocar o link no `index.html`.
5. Não publicar `servidor.py`, `testes.mjs`, `package.json`, `abrir.cmd` nem este arquivo.
6. Tirar a linha `noindex` do `index.html` e ligar a calculadora ao site novo e à bio.

O `precos.json` fica legível pra quem souber procurar: o preço de cada item não é segredo, só não aparece na tela.

# TK Filmes · andamento

## Onde está (2026-11-04)
A publicação da TK passou pra Post for Me (Instagram + TikTok). V10 saiu em 03/11 e "Um dia na TK" em 04/11. Calendário mesclado por estilo agendado até 12/12 (reels falados Tempo/Viralizar/Barulho, 4 Bastidor, 2 carrosséis, 3 posts editoriais, 6 artes de outubro e 17 posts feitos das referências), tudo também no TikTok, mais o que já saiu no Instagram às 19h. Tabela em `posts/2026-11/agenda/agendados.md`. O site (`site/`) segue pronto e fora do ar.

## Entregue
- 2026-09-29 · Instagram da TK conectado ao sistema (`--conta TK_FILMES`), @ trocado pra @tk.filmes, nome e bio novos no app.
- 2026-09-29 · Estratégia out/2026–mar/2027 com base semiótica e filtro de publicação (`estrategia.md`; resumo no `contexto.md`).
- 2026-09-29 · Linha visual "B" e 4 formatos (frase, tweet, conversa, bastidor); gerador `modelos/pecas.py`; 10 fotos tratadas em `fotos/`.
- 2026-09-29 · Calendário de outubro v3, 20 posts; 11 artes em `posts/2026-10/`, agendadas (`modelos/publicar-agendado.ps1`).
- 2026-10-07 · Tweet "semana que vem" publicado às 12h06.
- 2026-10-08 · OODA aplicado aos vídeos: lista final de 8 reels falados, falas no calendário (versão 2026-10-08).
- 2026-10-08 · Referência conferida das regras de publicidade (CFM, CFO, OAB) em `referencias/publicidade-conselhos.md`, com checagem de 2026.
- 2026-10-08 · Reels "Voltei" editado no Remotion (`videos/remotion/`, composição `Voltei`): cor H, figuras de vidro seguindo o rosto, pulsos na fala, sons por sentido. Final em `posts/2026-10/2026-10-06-reels-voltei.mp4`, agendado pra 09/10 às 14h.

- 2026-10-09 · Manifesto (9h09) e "Chegou agora?" (13h44) publicados. DNA da linguagem (`_contexto/marca/dna-linguagem.md`), persona corrigida e princípio "ensina, não vende".
- 2026-10-10 · Reels "Pode ou não pode?" editado no Remotion (composição `PodeOuNaoPode`) e agendado pra 14/10 14h.
- 2026-10-10 · 5 stories em imagem + 2 em vídeo publicados pela API (`posts/2026-10/stories-aula-ia/`); gerador `modelos/stories.py`; trilha de ação `videos/remotion/scripts/trilha-acao.py`.
- 2026-10-27 · V10 "A virada não foi sorte" editado (composição `Eleicao`, v2) e no Drive (raiz) com a legenda; aprovado pra postar.
- 2026-10-28 · Site: tema marrom, abertura com a Talyta recortada e o K atrás, retrato do "Quem dirige" que olha pro mouse em 4 direções (detalhes no `site/LEIA-ME.md`).
- 2026-10-29 · Reels "Um dia na TK" (b-roll, 16 s; composição `UmDia`, cortes em `videos/remotion/scripts/cortar-dia.ps1`) e legenda no Drive (raiz) pra aprovação.
- 2026-10-30 · Quadro "Bastidor TK" (`quadros/bastidor/`): 4 reels (Start e Anna Líbya, nos formatos "Sem direção × Com direção" e "Pós-produção × Resultado final") + legendas na raiz do Drive, esperando aprovação e autorização dos clientes.
- 2026-12-12 · Calculadora de orçamento (`calculadora/`): 3 serviços com barras, desconto por quantidade, pedido mínimo, faixa de preço, pedido pelo WhatsApp e painel de preços. Só no computador por enquanto.
- 2026-12-12 · Página do link da bio (`bio/`), terceira versão: título na frente da foto da Talyta, 4 botões grandes com imagem atrás (orçamento, trabalhos, quem somos, WhatsApp) sobre a foto e todos na primeira tela, luz girando no toque, Quem somos, dúvidas e convite. Ajustada no mesmo dia: frase do topo em Montserrat com complemento, botões menores com sombra, brilho sutil, fotos novas em tamanho maior e fundo marrom contínuo. Abre com `python bio/servidor.py` (http://localhost:8125). Aprovada em 12/12; pacote pronto pra Cloudflare (`bio/publicar.py`, zip no Drive em `TK FILMES/SITE`).

## Em aberto
- Página da bio: link do TikTok no rodapé; no ar em https://tkfilme.com.br desde 12/12, falta www, desligar o workers.dev e Always Use HTTPS; portfólio novo pronto em 16/12 (609 entregas em 10 corredores, ver `portfolio-acervo/LEIA-ME.md`): falta enviar o zip de 923 MB e ligar a rotina de aviso. (2026-12-16)
- Republicar o reels "Voltei" (sugestão: sex 16/10, 14h).
- Gravar os 6 vídeos: 13, 15, 20, 22, 27 e 29/10 (roteiros de 15 a 29 ainda sem o "ok").
- Trocar os exemplos de iniciante nas legendas de 09, 12 e 21/10 e reler todas pelo DNA.
- Stories de 10/10 com rótulo "Sexta · 22h" errado: apagar e repostar, ou deixar.
- Arte de 30/10 (Dra. Tamara): fotos do dia e autorização. Autorização do cliente do "Travou? Destrava" (20/10).
- Fixar o manifesto (e depois 09 e 23/10) no perfil; conferir os logs de publicação a cada data.
- Atualizar o @ antigo em papel timbrado, assinaturas e material impresso.
- Token da TK invalidado (erro 190, 27/10): gerar um novo no Meta for Developers; sem ele não sai o V10 nem a publicação automática. Reconferir a referência dos conselhos antes de cada "Pode ou não pode?".
- "Um dia na TK": aprovado em 29/10 (já com os sons reais); postar quando houver token novo, ou pelo app. (2026-10-29)
- Site: preencher os colchetes do "Quem dirige" (anos, como começou, números); vídeo de boas-vindas da abertura (prompts dados); apagar à mão `site/assets/img/olhar`; publicar no Cloudflare. (2026-10-28)

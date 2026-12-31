# TK Filmes · andamento

## Onde está (2026-12-31)
CRM da TK construído em `crm/app` (React, dados de exemplo, sem servidor; abre pela entrada crm-tk ou `npm run dev`), com visual aprovado. Documentação no Drive em TK FILMES › 01 DOCUMENTAÇÃO. Site no ar em https://tkfilme.com.br desde 12/12 (bio, calculadora e portfólio, montados por `bio/publicar.py`). Em 16/12 saiu o portfólio v2 (paredão 3D curvo, portais em carrossel, corredor legível, botões do fim do corredor consertados) e o Quem somos da bio foi refeito no celular (foto menor à direita, todo o texto ao lado, cabe numa tela). Enviado e conferido no ar no mesmo dia (797 arquivos: capas em pacotes por causa do limite de 1.000 do painel). A publicação da TK segue pela Post for Me (Instagram + TikTok), tabela em `posts/2026-11/agenda/agendados.md`.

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
- 2026-12-16 · Portfólio novo (`portfolio-site/` + `portfolio-acervo/`): 609 entregas do Drive em 10 corredores (geral, artes e 8 nichos), WhatsApp com mensagem por corredor.
- 2026-12-16 · Portfólio v2: parede curva de telas em 3D com chão espelhado, frase "+600 entregas" em destaque, portais de vidro em carrossel (3 opções → 8 nichos) com entrada no portal; corredor com título e legenda no alto em placa escura; fechar e WhatsApp do fim consertados.
- 2026-12-16 · Bio, Quem somos v3 no celular: foto menor à direita com a moldura dourada, todo o texto ao lado, cabe numa tela (tamanhos pela altura da tela); só a frase grande encosta no cabelo.
- 2026-12-31 · CRM: Kit Técnico V4.1 no papel timbrado, protótipo com a marca, pacote .txt pro Google AI Studio (`crm/ai-studio/`), Drive 01 DOCUMENTAÇÃO organizado e o app em `crm/app` (todas as áreas + portal do cliente, 16 testes de regra).

## Em aberto
- CRM: servidor real (login, banco, cofre criptografado das senhas); até lá, sem senhas reais na demonstração. (2026-12-31)
- Site (no ar em https://tkfilme.com.br): link do TikTok no rodapé; www, desligar o workers.dev, Always Use HTTPS; testar num celular de verdade; ligar (só com o sim dela) a verificação diária do Drive com aviso a cada 10 entregas (`portfolio-acervo/LEIA-ME.md`); confirmar as pessoas em dúvida no portfólio (corredor nº 117, mulher de blusa lilás, vendedora de gorro de Natal) e se o nicho fica "Marca pessoal"; confirmar os 3 preços provisórios da calculadora. (2026-12-16)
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

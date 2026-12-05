# 1130 · Diária de 2026-11-24 · pontos pra conferir

11 clipes (IMG_2180 a IMG_2202) subidos na raiz da pasta do cliente no Drive em 30/11. Edição de 2026-12-05.
Transcrição: faster-whisper large-v3 + medium no clipe inteiro e de novo em cada trecho cortado. Cortes pelo detector de
voz e pelo espectrograma (`voz.py`, `espectro.py`). Por que cada fala entrou ou ficou de fora: `trechos.py`.

## Os 6 vídeos
1. `lanche-simples` · o Burguer Galeguinho: "parece ser simples, mas na verdade não é" + a prova + a maionese de cenoura.
2. `cliente-dificil` · "qual é mais difícil de atender: o cliente que já sabe ou o que está na dúvida?"
3. `segredo` · "qual o segredo pra um hambúrguer tão perfeito?" (cada lanche testado umas 20 vezes; o The Noite, feito
   com a esposa; o chapeiro treinado).
4. `chapinha` · "eu tinha uma chapinha pequenininha em casa": o Galeguinho testado 12 ou 14 vezes até virar receita.
5. `duvidas` · chamada da série de perguntas, com imagem da visita ao Açougue Diniz.
6. `montagem` · sem fala: o pedido "aparece" na mesa (o truque do cardápio tocado ao contrário) e os lanches de perto.

## Leituras a confirmar no ouvido
- `lanche-simples`, começo: "**Aqui** no Passaporte Galeguinho" (antes dele vem "Pessoal, servido/vocês viram?", que não
  se confirma e ficou de fora). O fim do clipe corta o "pra você comer": a fala termina em "muito sabor".
- `chapinha`: "Esse **galegão** aqui" (o large ouve "galegão" duas vezes, o medium "galerão"); "uma **chapinha pequena**"
  (no clipe inteiro os dois modelos ouvem assim; no trecho cortado, "uma chapa de pequeno"); "eu **selei o pão**" (o large
  ouve "pano", o medium "pão"); "agora vamos **pro outro**" (o large ouve "pra o de novo"); "eu disse: **cara, é isso aqui**".
- `segredo`: "**The Noite**, esse aí que eu desenvolvi com a minha esposa" (os dois modelos ouvem "The Noites"; o cardápio
  diz BURGUER THE NOITE); "parece que o lanche fica mais gostoso ainda **quando... Rapaz**, qual o segredo" (a frase dela
  fica no ar).
- `cliente-dificil`: "Ah, **mulher**" (ele responde pra quem pergunta); "assim que você vai **chegar**: Galeguinho, eu
  quero aquele lá" (no clipe inteiro os dois modelos ouvem "dizer"; no trecho cortado, com e sem trilha, "chegar").

## Curadoria feita (scripts/1130/curadoria.py, um vídeo por vez)
- Legenda × fala escolhida: 0 diferenças nos 5 vídeos com fala.
- A trilha a 0,08 sob a fala trocava palavra ("bacon" virou "beijo", "The Noite" virou "de noite", "escrevi tudo" virou
  "a gente olha"); com a voz sozinha o Whisper ouve certo. Desceu pra 0,055 (a voz desta diária é mais baixa que a da
  visita ao Diniz). As outras diferenças aparecem também com a voz sozinha (leitura do modelo, não da edição).
- B-roll repetido no fechamento (`lanche-simples` e `chapinha`, o mesmo close usado 2 s antes): trocado.
- Manchete em cima do lanche (closes, a prova, a mordida e o "derretendo" da montagem): o texto sobe pro alto nos closes,
  desce pros molhos na prova e vai pra metade direita no `cliente-dificil`.

## Pra confirmar com o cliente
- Quem é a **Fernanda** (a moça de óculos que pergunta o segredo, de costas no vídeo)? Se for influenciadora, o padrão
  manda abrir com o card de perfil e as visualizações dela, e o vídeo pode sair em colaboração.
- Quem faz a pergunta do `cliente-dificil` (voz de mulher, fora do quadro)?
- O lanche "simples" é o **Burguer Galeguinho** do cardápio (pão brioche, blend 160 g e queijo; ele fala "maionese base,
  blend de 160 e o queijo"). O vídeo não diz o nome em letreiro; dá pra pôr se confirmar.

## B-roll da diária (o que serve depois)
Ver a lista no fim, depois da aprovação: vai pra `BRUTO/B-ROLL/2026-11-24 · noite na casa/` no Drive do cliente.

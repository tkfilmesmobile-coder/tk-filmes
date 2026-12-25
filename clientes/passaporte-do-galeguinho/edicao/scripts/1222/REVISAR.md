# 1222 · Gravação de 2026-12-22 (Natal, recesso, Ano Novo) · edição de 2026-12-25

14 clipes (IMG_3481 a IMG_3495) que chegaram na pasta errada do Drive (`MERCADO`, de outro cliente).
Cortes e o que ficou de fora: `trechos.py`. Medição de cada ponto: `pontos.py` (volume e espectrograma) e `ouvir.py`.

## Vídeos (composição `Fim2026-<vid>`, `src/Edicao1222.tsx`)
1. `natal` · 1 min 22 s · gratidão ao cliente e à equipe, "Feliz Natal". Trilha própria: "Noite Feliz" (domínio público) em
   caixinha de música (`scripts/gerar-trilha-natal.py`), sem pancada nas headlines (`som="suave"` em `Legendas.tsx`).
2. `recesso` · 38 s (v2) · calendário na tela quando ele diz a data e quadro final com as três datas.
3. `ano-novo` · 56 s · tirado de 2 min 30 s de fala.

## v2 (pedido da Talyta, 2026-12-25)
- `recesso`: saiu "com novidade, tá? Aguarda."; no "dia 30" entra a contagem (folhinha vira de 29/12 a 15/01, trilha de dias até 20/01).
- Imagens de apoio de todo o Drive do cliente, não só da última gravação. Levantamento: `banco.py` (folha de quadros) e `janela.py`
  (trecho de perto). Cópias em `bruto/banco/`: IMG_2790 a 2800 ("Pasta sem nome", em HDR, convertidos por `hlg.py`) e vídeos prontos de
  maio a setembro, só nos trechos sem texto gravado por cima.
- `ano-novo`: trilha própria de piano e cordas (`scripts/gerar-trilha-emocao.py`), que cresce no "Feliz 2027"; headlines sem pancada.

- Antes de entregar, rodar `trocas.py <vid> <mp4> <saida.jpg>`: mostra 3 quadros antes e depois de cada troca de imagem. Pegou legenda
  sobrando na testa (39 s) e um quadro de outra cena piscando (20 s).

- v3 do `ano-novo`: trilha mais baixa sob a fala (a Talyta achou que atrapalhava a voz). Medida que passou: voz cerca de 15 dB acima da
  trilha em todos os trechos. Só o som mudou: renderizar com `--codec=wav` e juntar com a imagem já pronta leva cerca de 2 min.
- O alerta da curadoria em "momento" (13,7 s) é o limitador segurando a voz, não efeito sonoro.

## Leituras a confirmar no ouvido
- `natal`: "um Natal **próximo**" (os dois modelos ouvem assim nas 4 vezes; pode ser "próspero" mal articulado);
  "você que nos **dará** a oportunidade" (o large sempre, o medium às vezes ouve "dá").
- `ano-novo`: na segunda vez (35 s do vídeo), "um 2027 cheio de paz" sai embolado e o programa ouve "2007"; o "Feliz 2027" está claro.
- `recesso`: os "né?" e "tá?" soltos entram na legenda.

## Datas do recesso (faladas em 22/12)
Aberto até terça 29/12; recesso a partir de quarta 30/12; volta entre 15 e 20/01. A parte "até amanhã, dia 24" saiu por ter vencido.
Ele também diz que trabalha na segunda (28/12), dia em que a casa normalmente não abre: não está na tela, confirmar.
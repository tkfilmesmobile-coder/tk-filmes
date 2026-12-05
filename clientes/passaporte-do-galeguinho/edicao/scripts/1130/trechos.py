"""Diária de 2026-11-24 no Passaporte do Galeguinho (11 clipes IMG_2180 a IMG_2202, subidos no Drive em 30/11;
edição de 2026-12-05). Uma noite na casa: o dono responde perguntas sentado à mesa, come os lanches, e há imagens de
apoio dos hambúrgueres, do cardápio e um truque de mesa com o cardápio.

Dela saem 6 vídeos (VIDEOS abaixo). Cada início e fim saiu do detector de voz (voz.py) e, onde a fala emenda, do
espectrograma (espectro.py); nunca do tempo de palavra da transcrição, que aqui vem 0,3 a 0,5 s adiantado.

FICOU DE FORA, e por quê:
- IMG_2180 e IMG_2181 (áudio): conversa de bastidor sobre o freezer de outro lugar ("as carnes não tinham etiqueta, não
  tinha data de validade"). Falar mal de outro estabelecimento não entra; das duas fica só a imagem (B-roll).
- IMG_2185 "Você nunca reuniu pra ver o que está acontecendo?": bastidor.
- IMG_2186 e IMG_2188 (áudio): orientação de quem grava o truque ("1, 2, 3, abaixa, pode tirar, joga"). Fica a imagem.
- IMG_2191: tentativa ("vai, pode ir... peraí, se não ficou bom o que eu falei").
- IMG_2189 "que tá aí no Facebook, convido você a ir lá e olhar": a palavra do meio não se confirma (o large ouve
  "Facebook" com 15% de certeza, o medium "Cipotex") e o vídeo vai pro Instagram. A frase sai inteira (vem num bloco
  só de voz, de 15,52 a 22,50).
- IMG_2190 "Pessoal, servido/vocês viram?": a primeira palavra depois de "Pessoal" não se confirma; a fala começa em
  "No Passaporte Galeguinho..." (pausa de 0,8 s antes do "no").
- IMG_2192 84,3–97,5 ("esse aqui mesmo, o Galeguinho, é um... como eu falei... transmite muita, ó"): tropeça e repete
  o que o IMG_2190 diz melhor. 102,6 "Mostra pra câmera" (quem grava). 136–141 "então é isso, vou... dar mais uma
  mordida" (a pausa no meio do "vou dar" não deixa cortar limpo) e 147,6 "Não já disse pra você. Ó aqui, ó."
- IMG_2201 0–15 ("É, Fernanda! Rapaz, eu tava com fome, pelo amor de Deus"): a pergunta começa melhor em "Parece que o
  lanche fica mais gostoso ainda". 32,3–34,8: 2,5 s de silêncio no meio de "pra você ter noção" (ele mastiga); o
  silêncio sai e a emenda fica coberta por imagem do lanche.
- IMG_2202 0–1,6 ("Mais de 20 vezes": fim da fala anterior); 13,6–15,4 ("Cara, não. Eu comecei no 5": o "5" não se
  confirma); 24,1–27,6 ("Como eu falei, o Smash foi produzido mais de 20 vezes": repete o vídeo do segredo); 63,4–65,3
  ("Aí pronto, eu fui lá, abri o popô": palavra que não se confirma). Cada emenda fica coberta por imagem do lanche.

Imagem: ("v", clipe, início, duração) ou ("r", ...) pra tocar ao contrário; duração None = o que sobrar do trecho.
Clipe que não está em bruto/ vem do bruto da visita ao Açougue Diniz (../1105/bruto).
Trecho com "dur" e sem "som" é respiro sem fala (a trilha sobe).
"""

FECHO = dict(id="fecho", dur=3.6)  # selo da casa + horário por cima de uma imagem do lanche

VIDEOS = {
    # 1 · O Burguer Galeguinho: "parece simples, mas não é" + a prova
    "lanche-simples": [
        # o "aqui" está colado no "no" (2,4); a fala acaba em "muito sabor" (33,6): o "pra você comer" é cortado pelo fim da gravação. O "o, o queijo" é gaguejo e fica "o queijo" na legenda
        dict(id="apresenta", txt="Aqui no Passaporte Galeguinho, a gente tem um lanche que parece ser simples, mas na verdade não é. É um lanche que é apenas a maionese base, o blend de 160 e o queijo. Mas é um lanche que traz muita identidade, sabe? Porque é um lanche que com ele traz um sabor que, cara, é incomparável, sabe? Ele é simples, mas é um lanche bem montado, é um lanche estratégico e que transmite muito sabor.",
             som=("IMG_2190", 2.35, 33.62),
             img=[("v", "IMG_2190", 2.35, 9.0), ("v", "IMG_2181", 9.0, 2.6), ("v", "IMG_2190", 13.95, None)]),
        # a mordida, sem fala (o "mostra pra câmera" de quem grava fica de fora)
        dict(id="mordida", dur=3.2, img=[("v", "IMG_2192", 98.3, None)]),
        # voz de 111,26 a 135,55 ("cara"; o "então" começa no vale de 135,6)
        dict(id="prova", txt="É um lanche simples, mas aqui eu consigo identificar o quê? O sabor da maionese na base. A carne, ó lá, olha a cor dessa carne por dentro, olha a cor disso, ou seja, suculência, a crostazinha embaixo, né, e o sabor do queijo mais a base da maionese cobrindo o queijo. Ou seja, um lanche simples, mas que transmite muito sabor, cara.",
             som=("IMG_2192", 110.70, 135.58), img=[("v", "IMG_2192", 110.70, None)]),
        # "aqui" começa depois do "e" (141,44); "pô" acaba em 147,55
        dict(id="cenoura", txt="Aqui, ó, que não pode faltar essa maionese, cara. Você não vai encontrar em lugar nenhum essa maionese de cenoura, pô.",
             som=("IMG_2192", 141.44, 147.58), img=[("v", "IMG_2192", 141.44, None)]),
        dict(FECHO, img=[("v", "IMG_2180", 4.0, None)]),
    ],
    # 2 · "Qual é mais difícil de atender: o cliente que já sabe ou o que tá na dúvida?"
    "cliente-dificil": [
        # a pergunta (de quem grava) começa em 0,6; a resposta vai até "indicou" (84,27, colado no "Então")
        dict(id="resposta", txt="A gente quer saber qual é mais difícil de atender: o cliente que já sabe, já tem seu pedido favorito, ou aquele que está na dúvida do que escolher? Ah, mulher, foi difícil, mas vamos lá, ó. O que já sabe. Pra mim, eu acho que é o mais difícil. O porquê? Quem sabe, ele conhece muito bem o produto que está consumindo. Ou seja, cada mordida ele vai conseguir identificar cada item que tem ali no lanche. Cara, se a carne foi mal passada, se foi sal a mais, se o bacon tá crocante, se não tá, se tem cebola caramelizada a mais, se não tem. Ou seja, é um cara que ele conhece do pão a... enfim, todos os ingredientes. Ou seja, a gente não pode errar de maneira alguma com esse cliente. Aí sim é que cai o mais difícil, que é esse que conhece o lanche. Já o que não conhece, eu não estou falando que não é difícil, mas também a responsabilidade é igual a que eu tenho a entregar com quem já conhece. Só que como você não conhece, a gente vai indicar o melhor lanche, o lanche que a gente mais tem confiança, o lanche mais prático que tem, pra poder atingir o nível de satisfação, assim que você vai chegar: Galeguinho, eu quero aquele lá que você me indicou.",
             som=("IMG_2192", 0.55, 84.27),
             img=[("v", "IMG_2192", 0.55, 35.6), ("v", "IMG_2181", 4.0, 3.4), ("v", "IMG_2192", 39.55, 29.3),
                  ("v", "IMG_2186", 6.0, 3.6), ("v", "IMG_2192", 72.45, None)]),
        dict(FECHO, img=[("v", "IMG_2180", 6.0, None)]),
    ],
    # 3 · "Qual o segredo pra um hambúrguer tão perfeito?" (a Fernanda pergunta comendo)
    "segredo": [
        # "Parece" começa em 15,84 (silêncio de 15,2 a 15,8); "perfeito?" acaba em 20,96
        dict(id="pergunta", txt="Parece que o lanche fica mais gostoso ainda quando... Rapaz, qual o segredo pra um hambúrguer tão perfeito?",
             som=("IMG_2201", 15.70, 21.10), img=[("v", "IMG_2201", 15.70, None)]),
        # "Fernanda" em 24,96; o "Porque" acaba em 32,26 e o "Só pra você ter noção" volta em 34,94 (o silêncio sai)
        dict(id="resposta1", txt="Fernanda, não sei se é difícil ou é fácil de responder. Porque...",
             som=("IMG_2201", 24.85, 32.35), img=[("v", "IMG_2201", 24.85, None)]),
        dict(id="resposta2", txt="Só pra você ter noção, cada lanche desse aqui parece ser simples pros olhos de muitos, mas pra eu que criei, inclusive esse aí é o The Noite, esse aí que eu desenvolvi com a minha esposa, então cada lanche desse, Fernanda, acho que ele foi produzido em média aí umas 20 vezes. Eu tô colocando em média. Teve lanche, acho que o Smash mesmo foi produzido mais de 20 vezes. Tipo de queijo, tipo de cebola, em que posição a cebola ia ficar, o ponto da carne, o pão chapeado, pão não chapeado, a textura do pão, quantos dias o pão tá bom. Enfim, cada lanche desse aqui, é por isso que você consegue identificar o nível de qualidade na primeira mordida que você dá. É justamente por isso, a preocupação da gente em desenvolver um lanche. E aí vai a técnica quando chega na cozinha, do chapeiro aplicar cada técnica que eu aperfeiçoei em casa. Eu passei pra ele, a gente treinou junto e ele aplica isso aqui. É justamente que consegue passar esse nível de qualidade pra vocês. Então, cara, é isso, seja feliz.",
             som=("IMG_2201", 34.80, 113.90),
             img=[("v", "IMG_2181", 5.5, 1.8), ("v", "IMG_2201", 36.60, 24.4), ("v", "IMG_2180", 8.0, 3.2),
                  ("v", "IMG_2201", 64.20, 3.6), ("v", "IMG_2181", 12.5, 3.0), ("v", "IMG_2201", 70.80, None)]),
        dict(FECHO, img=[("v", "IMG_2185", 0.2, None)]),
    ],
    # 4 · "Eu comecei numa chapinha de 30 por 25": como o Galeguinho foi testado
    "chapinha": [
        # voz de 1,73 a "o material bom" (12,03; pausa até 12,38). O "o equipamento bom" vem colado no "Cara, não"
        dict(id="chapinha1", txt="Eu tinha uma chapinha pequenininha em casa. E aí acaba aquela questão: às vezes você espera fazer a coisa certa só quando você tiver o material bom.",
             som=("IMG_2202", 1.62, 12.20), img=[("v", "IMG_2202", 1.62, None)]),
        # "(Uma) chapinha pequena" depois do silêncio de 15,3–15,55; "Eu juro a você" acaba no vale de 24,1
        dict(id="chapinha2", txt="Uma chapinha pequena, acho que 30 por 25. Bem fininha ali, mas eu fui testando. Testando, testando, testando. Eu juro a você.",
             som=("IMG_2202", 15.42, 24.12), img=[("v", "IMG_2180", 1.0, 1.6), ("v", "IMG_2202", 17.02, None)]),
        # "Esse galegão aqui" (27,97) até "é isso aqui" (63,40; o "Aí pronto" vem depois)
        dict(id="testes", txt="Esse galegão aqui, ele parece ser simples, mas esse lanche aqui eu fiz ele, acho que umas 12 ou 14 vezes, porque aí eu testei altura de carne, diâmetro de carne, se ia casar com pão, qual era a hora certa de eu virar essa carne lá em cima da chapa, maionese na base, maionese não, maionese na parte superior do pão, não. Enfim, eu saí testando de todas as formas. E aí quando eu mordia, eu dizia não, aí eu mudava. Aí teve uma vez que eu mordi, eu disse: cara, é isso aqui.",
             som=("IMG_2202", 27.85, 63.44),
             img=[("v", "IMG_2181", 7.0, 1.8), ("v", "IMG_2202", 29.65, 19.0), ("v", "IMG_2180", 10.0, 3.0),
                  ("v", "IMG_2202", 51.65, None)]),
        # "O que foi que eu fiz?" depois do vale de 65,28 até "cardápio" (82,85)
        dict(id="receita", txt="O que foi que eu fiz? Ah, eu selei o pão, eu deixei a carne nesse ponto aqui, eu botei esse queijo, eu botei essa maionese. Então é isso aqui. Aí fui lá pro papel, escrevi tudo e pronto, o Galeguinho, ele tá montado. Agora vamos pro outro. E aí eu fui fazendo isso com todos os lanches que a gente tem no cardápio.",
             som=("IMG_2202", 65.28, 82.95),
             img=[("v", "IMG_2181", 13.5, 1.6), ("v", "IMG_2202", 66.88, 11.0), ("v", "IMG_2186", 7.0, 2.8),
                  ("v", "IMG_2202", 80.68, None)]),
        dict(FECHO, img=[("v", "IMG_2181", 0.5, None)]),
    ],
    # 5 · Chamada da série de dúvidas (abre os vídeos de pergunta e resposta)
    "duvidas": [
        # "E aqui" em 0,22 até "produto?" (15,26)
        dict(id="abre", txt="E aqui estamos pra tirar mais dúvidas. Eu sei que antes a produção da carne, eu queria mostrar e vocês também queriam saber. Porque quem é que não tem curiosidade de saber de onde é que está saindo o principal produto?",
             som=("IMG_2189", 0.05, 15.40),
             img=[("v", "IMG_2189", 0.05, 5.5), ("v", "IMG_1329", 230.5, 2.6), ("v", "IMG_1332", 244.0, 2.6),
                  ("v", "IMG_2189", 10.75, None)]),
        # "Surgiram" em 22,85 até o fim (27,97)
        dict(id="fecha", txt="Surgiram com isso outras dúvidas que vou estar tirando agora pra vocês.",
             som=("IMG_2189", 22.70, 28.20), img=[("v", "IMG_2189", 22.70, None)]),
        dict(FECHO, img=[("v", "IMG_2181", 2.0, None)]),
    ],
    # 6 · Montagem sem fala: o pedido "aparece" na mesa (truque do cardápio ao contrário) e os lanches de perto
    "montagem": [
        # IMG_2188 de 10,8 a 1,4 s, ao contrário: mesa vazia, o cardápio sobe, desce e o pedido está lá (aos ~7,2 s)
        dict(id="truque", dur=9.4, img=[("r", "IMG_2188", 1.4, 9.4)]),
        dict(id="lanches", dur=14.0, img=[("v", "IMG_2180", 0.2, 3.0), ("v", "IMG_2181", 6.0, 2.6),
                                         ("v", "IMG_2181", 11.0, 2.4), ("v", "IMG_2191", 2.2, 2.4),
                                         ("v", "IMG_2192", 98.6, None)]),
        dict(id="cardapio", dur=3.0, img=[("v", "IMG_2186", 6.5, None)]),
        dict(FECHO, img=[("v", "IMG_2185", 0.2, None)]),
    ],
}

TRECHOS = [dict(t, id=f"{v}:{t['id']}") for v, ts in VIDEOS.items() for t in ts]

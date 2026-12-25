"""Gravação de 2026-12-22 no Passaporte do Galeguinho (14 clipes IMG_3481 a IMG_3495), edição de 2026-12-25.
O dono fala pra câmera: Natal, recesso e Ano Novo. Início e fim de cada fala medidos no volume e no espectrograma (pontos.py).

NATAL, o que ficou de fora e por quê:
- IMG_3486 depois de "sendo finalizado" ("e tudo isso aqui tem um único objetivo"): pergunta e responde a si mesmo, esfria.
- IMG_3488 (termina em "Não, cara"), 3483, 3484, 3485, 3487, 3491, 3494: tentativas.
- IMG_3489 "Natal chegou" (repete a abertura) e, do 31,3 em diante, "a gente é imensamente grato" (repete a gratidão).
- IMG_3490 0–8,2 ("pra falar em gratidão..."): repete o agradecimento ao cliente; a fala da equipe começa em "Mas para o nosso produto".
- IMG_3482: só imagem (equipe no balcão), sem o som.

RECESSO (IMG_3481), o que ficou de fora:
- 14,0–19,3 ("deixar a galera de São José da Laje atualizada"): emenda no "é o seguinte" sem pausa.
- 19,4–40,0 ("só vai trabalhar até amanhã, dia 24... dia 25 trabalha normalmente, emenda sexta, sábado, domingo, segunda...
  dia 29 ou dia 30"): já venceu em 25/12 (o vídeo é de 22/12) e hesita na data; logo depois ele diz a data certa.

ANO NOVO (IMG_3495, 150 s), o que ficou: abertura, desafio vencido, dificuldade que fortalece, São José da Laje, votos.
Fora: 15–50 (alimentação, "leva felicidade", tropeços), 59–70,6 (repete "trazer coisas boas"; o nome da casa sai embolado),
76–112 (repete saudade e desafio), 121–130 ("alguma coisa boa a gente vai ter que tirar disso", pausa de 1,3 s).
"""
VIDEOS = {
    "natal": [
        dict(id="abre", txt="Mais um Natal chegou, mais um ano está sendo finalizado.",
             som=("IMG_3486", 2.52, 6.18), img=[("v", "IMG_3486", 2.52, None)]),
        dict(id="gratidao", txt="É uma data de muito significado e dentro deles existe um, que é a gratidão. E eu, como proprietário do Passaporte Galeguinho, dentro de mim existe muita gratidão a você, você que confia no nosso trabalho, você que nos dará a oportunidade de entregar cada produto, de a gente poder trabalhar em cima de cada produto e levar para a sua casa, de poder receber vocês aqui.",
             som=("IMG_3489", 1.66, 31.10),
             img=[("v", "IMG_3489", 1.66, 19.84), ("v", "IMG_2181", 10.0, 2.9), ("v", "IMG_2180", 4.6, 3.4), ("v", "IMG_3489", 27.80, None)]),
        dict(id="equipe", txt="Mas para o nosso produto chegar até a sua casa, primeiro passa por cada colaborador aqui. Cada colaborador deixa a sua família em casa para vir aqui prestar um ótimo serviço, para levar um bom produto até a sua família também. Então, jamais eu poderia deixar de ser grato por cada pessoa que forma a nossa equipe para levar o melhor para vocês.",
             som=("IMG_3490", 8.46, 32.84),
             img=[("v", "IMG_3490", 8.46, 3.7), ("v", "IMG_3482", 8.2, 3.6), ("v", "IMG_3490", 15.76, 3.9),
                  ("v", "IMG_3482", 19.6, 3.9), ("v", "IMG_3490", 23.56, 4.8), ("v", "IMG_3482", 27.0, None)]),
        dict(id="feliz", txt="E da família do Passaporte do Galeguinho, para a sua família, o nosso muito obrigado por você ter confiado todo esse ano nos nossos trabalhos. Então, um Feliz Natal para você, seja um Natal abençoado, um Natal próximo, um Natal com muita saúde, para que você possa estar bem com a sua família.",
             som=("IMG_3492", 0.40, 21.20), img=[("v", "IMG_3492", 0.40, None)]),
        dict(id="fecho", dur=3.5, img=[("v", "IMG_3482", 23.5, None)]),
    ],
    # v2 (Talyta, 2026-12-25): sai "com novidade, tá? Aguarda." (53,06 a 55,70) e entram imagens de outras gravações (bruto/banco)
    "recesso": [
        dict(id="abre", txt="Fala galera, beleza? Tudo bem com vocês? Olha, eu tô passando aqui pra deixar a programação agora do nosso final de ano, tá? Como que vai ser, pra você não vir aqui pra nossa lanchonete, principalmente você que é de outras cidades, pra não vir dar viagem perdida.",
             som=("IMG_3481", 0.50, 13.74), img=[("v", "IMG_3481", 0.50, 7.2), ("v", "IMG_2794", 11.2, 3.1), ("v", "comer-marketing", 17.0, 1.3), ("v", "IMG_3481", 12.1, None)]),
        dict(id="datas", txt="A gente só vai trabalhar até o dia 29. Dia 30 a gente encerra as atividades, né? Já vou ficar com saudade de vocês, mas enfim, a gente tem que parar pra descansar. Repor as energias, voltar com muito gás.",
             som=("IMG_3481", 40.25, 53.06), img=[("v", "cozinha-maos", 22.5, 1.1), ("v", "IMG_3481", 41.35, 8.56), ("v", "IMG_2800", 11.8, 1.5), ("v", "IMG_2791", 5.9, None)]),
        dict(id="volta", txt="E acho que a gente volta, pessoal, lá para o dia 15, entre dia 15 e dia 20 de janeiro, tá?",
             som=("IMG_3481", 55.70, 62.60), img=[("v", "IMG_3481", 55.70, None)]),
        dict(id="fecho", dur=5.0, img=[("v", "montagem-b", 37.5, None)]),
    ],
    "ano-novo": [
        dict(id="abre", txt="E aí, galera, e mais um ano se passou, né? Passou, acho que tão rápido que não deu nem tempo da gente perceber os detalhes direito, mas aqui no Passaporte Galeguinho a gente curtiu cada detalhe, a gente viveu cada momento.",
             som=("IMG_3495", 0.36, 14.86), img=[("v", "IMG_3495", 0.36, 2.3), ("v", "IMG_2793", 1.6, 1.0), ("v", "cozinha-maos", 40.0, 0.88), ("v", "favorito", 18.7, 1.62),
                  ("v", "IMG_3495", 6.16, 4.2), ("v", "montagem-a", 19.0, 2.38), ("v", "corre-comer", 104.4, None)]),
        dict(id="desafio", txt="Então foi um ano de bastante desafio. Pra mim, graças a Deus, venci os desafios.",
             som=("IMG_3495", 51.68, 57.60), img=[("v", "IMG_3495", 51.68, None)]),
        dict(id="forca", txt="As dificuldades, elas vêm não para nos prejudicar, mas sim para nos fortalecer, nos deixar mais experientes.",
             som=("IMG_3495", 113.16, 121.30), img=[("v", "cozinha-maos", 1.15, 2.3), ("v", "IMG_3495", 115.46, 1.9), ("v", "defendendo", 5.4, 2.2), ("v", "IMG_2796", 2.0, None)]),
        dict(id="cidade", txt="Eu sou natural São José da Laje, então eu sempre vou torcer pelo melhor da minha cidade.",
             som=("IMG_3495", 70.68, 75.52), img=[("v", "IMG_3495", 70.68, 0.9), ("v", "IMG_2795", 3.4, 2.2), ("v", "IMG_3495", 73.78, None)]),
        dict(id="feliz", txt="Feliz 2027, um 2027 cheio de paz, cheio de alegria, cheio de realizações e muita saúde pra você, que o Papai do Céu abençoe cada família, que ele entre no seu lar, que ele cuide da sua casa, cuide da sua empresa. Enfim, cara, que Deus abençoe cada um de vocês.",
             som=("IMG_3495", 130.24, 149.34), img=[("v", "IMG_3495", 130.24, 3.0), ("v", "IMG_2790", 5.5, 3.36), ("v", "IMG_3495", 136.60, 7.4),
                  ("v", "IMG_2799", 15.6, 1.76), ("v", "IMG_3495", 145.76, None)]),
        dict(id="fecho", dur=3.8, img=[("v", "IMG_3482", 14.2, None)]),
    ],
}
"""Reels do recesso da Dra. Camilla (14/12/2026 a 14/01/2027), agendados em 2026-12-10 a pedido da Talyta.

Pra cada reel: copia o final pro Drive (VÍDEOS EDITADOS/2026-12), monta publicacao/<AAAA-MM-DD>/ com video.mp4,
story-01.jpg (capa), legenda.md e fonte.txt. Vídeo com criança ou paciente leva aguarda-termo.txt: o robô
(modelos/publicar-agendado.ps1) não publica enquanto o arquivo existir. Termo assinado chegou? Apaga o arquivo.
As artes de Natal (25/12) e Réveillon (31/12) já estavam montadas; os vídeos dessas datas foram pro dia seguinte
(regra: vídeo que cai em data comemorativa anda um dia).
Uso: python prepara_publicacao_recesso.py
"""
import os, shutil
import cv2

AQUI = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.dirname(AQUI)
PUB = os.path.join(CLI, "publicacao")
OUT = os.path.join(CLI, "edicao", "perfil-video", "out", "2026-12-03")
ZAP = r"C:\Users\kumyt\AppData\Local\Temp\claude\02f910aab59cf3d7\8f6e757c-8f8a-4541-8a7c-43ddc6547b47\scratchpad\zip-2026-12-10"
DRIVE = r"H:\Meu Drive\Dra. Camilla Wanderlley\VÍDEOS EDITADOS"
ASSINA = "\n\nDra. Camilla Wanderley · Clínica Geral e Endodontia · às quintas na CIP, União dos Palmares"

REELS = [
    ("2026-12-11", os.path.join(OUT, "natal-antes-do-recesso.mp4"), "2026-12-03 · Final de ano · marque antes do recesso.mp4", False, 1.6,
     "Final de ano chegou, e os dentistas também têm recesso. 🎄\n\nNinguém merece passar o Réveillon com dor de dente. A limpeza e a avaliação que ficaram pra depois podem ser as primeiras do ano novo.\n\nEu entro de recesso agora e volto a atender em 14 de janeiro. Me chama no direct pra deixar a sua consulta encaminhada. 🤍\n\n#natal #recesso #saudebucal #uniaodospalmares"),
    ("2026-12-13", os.path.join(OUT, "arrancar-nao-e-a-unica-saida.mp4"), "2026-12-03 · Arrancar não é a única saída.mp4", False, 1.6,
     "Arrancar já foi a única saída. Não é mais.\n\nQuando o dente dói muito, a vontade é resolver de uma vez. Mas, na maioria dos casos, o tratamento de canal salva o dente, e a radiografia mostra se ele tem jeito. Perder um dente afeta a fala e a mastigação e, pra repor, pede um tratamento bem mais complexo.\n\nNão tome essa decisão no desespero: procure uma avaliação. Me chama no direct. 🤍\n\n#canal #endodontia #saudebucal #uniaodospalmares"),
    ("2026-12-15", os.path.join(OUT, "dente-parou-de-doer.mp4"), "2026-12-03 · O dente que parou de doer.mp4", False, 1.6,
     "Aquele dente que doía e parou de doer de repente merece atenção.\n\nÀs vezes é só uma sensibilidade que melhora com o tempo. Mas também pode ser necrose, quando o nervo do dente perde a vitalidade. Os sinais: abscesso, inchaço ou aquela espinhazinha na gengiva, a fístula.\n\nDor que some não é sinal de cura. Me chama no direct. 🤍\n\n#endodontia #canal #dordedente #uniaodospalmares"),
    ("2026-12-17", os.path.join(OUT, "vlog-2026-11-19.mp4"), "2026-11-19 · Vlog · uma quinta de novembro na CIP.mp4", True, 2.8,
     "Uma quinta de novembro aqui na CIP. 🤍\n\nDa paramentação à última orientação: cada consulta começa na conversa, e o cuidado continua em casa.\n\nObrigada a cada paciente que confia no meu trabalho. Me chama no direct.\n\n#bastidores #dentista #cip #uniaodospalmares"),
    ("2026-12-19", os.path.join(DRIVE, "2026-10", "2026-10-22 · Clareamento caseiro · o erro que zera tudo.mp4"), None, False, 1.6,
     "Clareamento caseiro tem uma regra de ouro: não pular dia.\n\nQuando você esquece a placa, a saliva fecha o caminho do gel, e o dente perde parte do que já tinha clareado. É a constância que faz o clareamento funcionar.\n\nQuer clarear o sorriso com acompanhamento? Me chama no direct. 🤍\n\n#clareamentodental #clareamentocaseiro #sorriso #uniaodospalmares"),
    ("2026-12-21", os.path.join(ZAP, "WhatsApp Video 2026-12-10 at 10.46.32.mp4"), "Feriados · Doce de Natal e a cárie.mp4", False, 0.8,
     "Rabanada, panetone, brigadeiro, mousse… 🎄\n\nNinguém precisa deixar de comer os doces de Natal pra proteger os dentes. O problema é o hábito de beliscar o dia inteiro e esquecer da escova. Nessa época o açúcar aumenta, então o cuidado com a escovação também precisa aumentar.\n\nAproveite as delícias. E cuide do seu sorriso. 🤍\n\n#natal #carie #saudebucal #uniaodospalmares"),
    ("2026-12-23", os.path.join(ZAP, "WhatsApp Video 2026-12-10 at 10.46.29.mp4"), "Feriados · A ceia e os dentes.mp4", False, 1.6,
     "Dicas pra sua ceia de Natal. 🎄\n\nCastanha e outros alimentos duros: nada de morder com força, principalmente se você tem algum dente fragilizado ou restaurado. E depois da ceia, por mais cansaço que bata, não pule a escovação.\n\nAproveite muito a sua noite e celebre com a sua família. 🤍\n\n#natal #ceiadenatal #saudebucal #uniaodospalmares"),
    ("2026-12-26", os.path.join(ZAP, "WhatsApp Video 2026-12-10 at 10.46.31.mp4"), "Feriados · Feliz Natal · obrigada por 2026.mp4", False, 1.6,
     "Obrigada por cada sorriso de 2026. 🤍\n\nCada paciente, cada tratamento, cada consulta fez parte da minha caminhada este ano. Que o Natal de vocês tenha amor, paz e muitos sorrisos ao lado de quem vocês amam.\n\nFeliz Natal!\n\n#natal #gratidao #uniaodospalmares"),
    ("2026-12-28", os.path.join(OUT, "vlog-2026-12-03.mp4"), "2026-12-03 · Vlog · perdendo o medo.mp4", True, 1.6,
     "O medo de dentista quase sempre começa na infância. E dá pra fazer diferente. 🤍\n\nNesta consulta, a conversa veio antes de tudo: a vacina como referência, o \"pode chorar, não tem problema\" e um abraço no fim. Criança que se sente segura volta sem medo.\n\nMe chama no direct.\n\n#medodedentista #criancas #consulta #uniaodospalmares"),
    ("2026-12-30", os.path.join(OUT, "anestesia-infantil.mp4"), "2026-12-03 · Anestesia na criança.mp4", True, 1.6,
     "Anestesia na criança, sem trauma. 🤍\n\nEu comparo com a vacina, que ela já conhece: a picadinha da tia dói menos. Antes vem uma pomadinha que adormece a gengiva, e o dentinho vai \"dormir\" enquanto a gente trata. Explicar antes tira o medo.\n\nMe chama no direct.\n\n#anestesia #criancas #medodedentista #uniaodospalmares"),
    ("2027-01-01", os.path.join(ZAP, "WhatsApp Video 2026-12-10 at 10.46.32 (1).mp4"), "Feriados · Feliz 2027.mp4", False, 1.6,
     "Feliz 2027! ✨\n\nObrigada por fazer parte da minha história este ano. Que 2027 venha com saúde, paz, realizações e muitos motivos pra sorrir. Podem contar comigo pra cuidar desse sorriso. 🤍\n\n#anonovo #2027 #uniaodospalmares"),
    ("2027-01-03", os.path.join(OUT, "comunicacao-crianca.mp4"), "2026-12-03 · Comunicação que acalma.mp4", True, 1.6,
     "Falar baixinho, acolher o medo, fazer da criança uma parceira. 🤍\n\nComunicação também é cuidado: quando a criança se sente segura, a consulta fica tranquila. Obrigada à equipe da CIP por esse carinho em cada atendimento.\n\n#medodedentista #acolhimento #criancas #uniaodospalmares"),
    ("2027-01-05", os.path.join(ZAP, "WhatsApp Video 2026-12-10 at 10.46.33.mp4"), "Feriados · Metas de 2027.mp4", False, 1.6,
     "A meta que quase ninguém escreve: cuidar da saúde bucal. 📝\n\nDentes e gengiva também entram na lista de 2027. Não espere a dor pra procurar o dentista.\n\nVolto a atender em 14 de janeiro, na CIP, em União dos Palmares. Me chama no direct pra deixar a sua consulta marcada. 🤍\n\n#metas2027 #saudebucal #uniaodospalmares"),
    ("2027-01-12", os.path.join(ZAP, "WhatsApp Video 2026-12-10 at 10.46.34.mp4"), "Feriados · Primeira consulta do ano.mp4", False, 1.6,
     "A sua primeira consulta do ano já está marcada? 🗓️\n\nDepois dela, se estiver tudo certinho, a gente só se vê de 6 em 6 meses: duas consultas no ano pra manter a saúde bucal em dia.\n\nVolto na quinta, 14 de janeiro, na CIP. Me chama no direct. 🤍\n\n#consulta #prevencao #saudebucal #uniaodospalmares"),
]

os.makedirs(os.path.join(DRIVE, "2026-12"), exist_ok=True)
for data, src, nome_drive, termo, t_capa, legenda in REELS:
    pasta = os.path.join(PUB, data)
    os.makedirs(pasta, exist_ok=True)
    if nome_drive:
        dst = os.path.join(DRIVE, "2026-12", nome_drive)
        if not os.path.exists(dst):
            shutil.copy2(src, dst)
        fonte = f"Drive: VÍDEOS EDITADOS/2026-12/{nome_drive}"
    else:
        fonte = "Drive: VÍDEOS EDITADOS/2026-10/" + os.path.basename(src)
    shutil.copy2(src, os.path.join(pasta, "video.mp4"))
    cap = cv2.VideoCapture(src); cap.set(cv2.CAP_PROP_POS_MSEC, t_capa * 1000); ok, fr = cap.read(); cap.release()
    if ok:
        cv2.imwrite(os.path.join(pasta, "story-01.jpg"), cv2.resize(fr, (1080, 1920)), [cv2.IMWRITE_JPEG_QUALITY, 92])
    open(os.path.join(pasta, "legenda.md"), "w", encoding="utf-8").write(legenda + ASSINA + "\n")
    open(os.path.join(pasta, "fonte.txt"), "w", encoding="utf-8").write(f"reels · {os.path.splitext(nome_drive or os.path.basename(src))[0]}\n{fonte}\n")
    av = os.path.join(pasta, "aguarda-termo.txt")
    if termo:
        open(av, "w", encoding="utf-8").write("Vídeo com criança ou paciente: só publica com o termo de autorização de imagem assinado.\nTermo chegou? Apague este arquivo.\n")
    elif os.path.exists(av):
        os.remove(av)
    print(data, "ok", "(aguarda termo)" if termo else "", flush=True)

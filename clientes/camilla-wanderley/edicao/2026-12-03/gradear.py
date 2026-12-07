"""Aplica o color grade fixo da Camilla (look CAMILLA) só nos trechos usados em cortes.json, 4 de cada vez.
Trechos do mesmo clipe com menos de 10 s de distância viram uma janela só. Cada janela vira um arquivo
grade/<IMG>_<início>.mp4 (sem som) e o índice grade/janelas.json, que o montar.py usa pra apontar o vídeo.
Cada janela roda num processo próprio (o pool do multiprocessing travava no detector de rosto do OpenCV)."""
import json, os, subprocess, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
PV = os.path.normpath(os.path.join(AQUI, "..", "perfil-video"))
SDR = os.path.join(PV, "public", "midia", "2026-12-03", "sdr")
GRADE = os.path.join(PV, "public", "midia", "2026-12-03", "grade")
SCRIPT = os.path.join(PV, "scripts", "grade.py")


def janelas(cfg):
    por_arq = {}
    for v in cfg["videos"]:
        for t in v["trechos"]:
            por_arq.setdefault(t["arq"], []).append((max(0.0, t["de"] - 1.0), t["ate"] + 1.0))
    out = {}
    for arq, rs in por_arq.items():
        rs.sort()
        js = [list(rs[0])]
        for a, b in rs[1:]:
            if a - js[-1][1] < 10:
                js[-1][1] = max(js[-1][1], b)
            else:
                js.append([a, b])
        # nome com o intervalo exato: janela que mudou de tamanho vira arquivo novo (antes, o mesmo nome com início
        # diferente reaproveitava o arquivo velho e desalinhava o vídeo)
        out[arq] = [[round(a, 2), round(b, 2), f"{arq}_{int(round(a * 10)):05d}_{int(round(b * 10)):05d}.mp4"] for a, b in js]
    return out


def prontas_v1():
    """Janelas já tratadas da versão 1 (cortes-v1.json, nome antigo <IMG>_<início inteiro>.mp4). O início exato vem
    do cortes-v1; o fim, da duração do arquivo (o nome antigo não mudava quando a janela crescia)."""
    import cv2
    v1 = os.path.join(AQUI, "cortes-v1.json")
    if not os.path.exists(v1):
        return {}
    out = {}
    for v in json.load(open(v1, encoding="utf-8"))["videos"]:
        for t in v["trechos"]:
            out.setdefault(t["arq"], []).append((max(0.0, t["de"] - 1.0), t["ate"] + 1.0))
    prontas = {}
    for arq, rs in out.items():
        rs.sort()
        js = [list(rs[0])]
        for a, b in rs[1:]:
            if a - js[-1][1] < 10:
                js[-1][1] = max(js[-1][1], b)
            else:
                js.append([a, b])
        for a, _ in js:
            nome = f"{arq}_{int(a):03d}.mp4"
            cam = os.path.join(GRADE, nome)
            if os.path.exists(cam):
                cap = cv2.VideoCapture(cam)
                dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / (cap.get(cv2.CAP_PROP_FPS) or 30)
                cap.release()
                prontas.setdefault(arq, []).append([round(a, 2), round(a + dur - 0.1, 2), nome])
    return prontas


if __name__ == "__main__":
    os.makedirs(GRADE, exist_ok=True)
    cfg = json.load(open(os.path.join(AQUI, "cortes.json"), encoding="utf-8"))
    # reaproveita o que a v1 já tratou: só vira janela nova o trecho que nenhuma janela pronta cobre
    v1 = prontas_v1()
    falta_cfg = {"videos": [{"trechos": [t for t in v["trechos"] if not any(
        a <= max(0.0, t["de"] - 0.3) and t["ate"] + 0.3 <= b for a, b, _ in v1.get(t["arq"], []))]} for v in cfg["videos"]]}
    js = janelas(falta_cfg)
    for arq, l in v1.items():
        js.setdefault(arq, []).extend(l)
    json.dump(js, open(os.path.join(GRADE, "janelas.json"), "w", encoding="utf-8"), indent=1)
    refazer = "--refazer" in sys.argv
    falta = [(arq, a, b, nome) for arq, l in js.items() for a, b, nome in l if refazer or not os.path.exists(os.path.join(GRADE, nome))]
    falta.sort(key=lambda x: -(x[2] - x[1]))  # longas primeiro
    print(f"{len(falta)} janelas, {sum(b - a for _, a, b, _ in falta):.0f} s de vídeo", flush=True)
    rodando = {}
    while falta or rodando:
        while falta and len(rodando) < 4:
            arq, a, b, nome = falta.pop(0)
            rodando[nome] = (subprocess.Popen([sys.executable, SCRIPT, "clipe", "CAMILLA", os.path.join(SDR, arq + ".mp4"),
                                               os.path.join(GRADE, nome), str(a), str(b)], stdout=subprocess.DEVNULL,
                                              stderr=subprocess.DEVNULL), time.time())
        for nome, (p, t0) in list(rodando.items()):
            if p.poll() is not None:
                print(f"{nome} {'ok' if p.returncode == 0 else 'FALHOU'} {time.time() - t0:.0f}s", flush=True)
                del rodando[nome]
        time.sleep(2)
    print("fim", flush=True)

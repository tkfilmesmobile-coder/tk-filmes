"""Confere o enquadramento do vídeo final a cada meio segundo (criado em 2026-12-13: o reel "Arrancar não é a única
saída" foi ao ar com a doutora cortada na borda de 11 a 15 s; a conferência antiga olhava só 10 quadros do vídeo).

Aponta: rosto cortado na borda da tela, rosto principal muito fora do centro (vídeo falado) e trechos sem rosto.
Sempre gera a folha com um quadro por segundo, pra olhar o vídeo inteiro com os olhos.
Uso: python enquadramento.py <pasta de saída das folhas> video1.mp4 [video2.mp4 ...] [--vlog]   (--vlog: só rosto cortado)
"""
import os, sys
import cv2, numpy as np

YUNET = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "modelos", "yunet.onnx")


def trechos(ts, passo):
    out = []
    for t in ts:
        if out and t - out[-1][1] <= passo * 1.5:
            out[-1][1] = t
        else:
            out.append([t, t])
    return ", ".join(f"{a:.1f}-{b + passo:.1f}s" for a, b in out)


def main():
    args = [a for a in sys.argv[1:] if a and not a.startswith("--")]
    vlog = "--vlog" in sys.argv
    saida, videos = args[0], args[1:]
    os.makedirs(saida, exist_ok=True)
    for v in videos:
        nome = os.path.basename(os.path.dirname(v)) if os.path.basename(v) == "video.mp4" else os.path.splitext(os.path.basename(v))[0]
        cap = cv2.VideoCapture(v); fps = cap.get(cv2.CAP_PROP_FPS) or 30; n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        det = cv2.FaceDetectorYN.create(YUNET, "", (540, 960), 0.6, 0.3, 5000)
        cortado, fora, sem, quadros = [], [], [], []
        passo, prox, f = 0.5, 0.25, 0
        while True:
            ok, im = cap.read()
            if not ok:
                break
            t = f / fps; f += 1
            if t + 1e-6 < prox:
                continue
            prox += passo
            p = cv2.resize(im, (540, 960))
            _, fs = det.detect(p)
            marca = None
            if fs is None or not len(fs):
                sem.append(t)
            else:
                x, y, w, h = max(fs, key=lambda r: r[2] * r[3])[:4]  # o maior rosto é o principal
                cx = (x + w / 2) / 540
                if x < -0.06 * w or x + w > 540 + 0.06 * w or y < -0.12 * h:
                    cortado.append(t); marca = (0, 0, 255)
                elif not vlog and not 0.28 <= cx <= 0.72:
                    fora.append(t); marca = (0, 140, 255)
            if int(t * 2) % 2 == 0:
                q = cv2.resize(im, (144, 256))
                if marca:
                    cv2.rectangle(q, (1, 1), (142, 254), marca, 3)
                cv2.putText(q, f"{t:.1f}", (4, 16), 0, 0.45, (0, 255, 255), 1); quadros.append(q)
        cap.release()
        while len(quadros) % 12:
            quadros.append(np.zeros_like(quadros[0]))
        cv2.imwrite(os.path.join(saida, f"{nome}-quadros.jpg"), np.vstack([np.hstack(quadros[i:i + 12]) for i in range(0, len(quadros), 12)]),
                    [cv2.IMWRITE_JPEG_QUALITY, 85])
        prob = []
        if cortado: prob.append("ROSTO CORTADO " + trechos(cortado, passo))
        if fora: prob.append("fora do centro " + trechos(fora, passo))
        if sem and not vlog: prob.append("sem rosto " + trechos(sem, passo))
        print(f"{nome} ({n / fps:.0f}s): " + ("; ".join(prob) if prob else "enquadramento ok"), flush=True)


if __name__ == "__main__":
    main()

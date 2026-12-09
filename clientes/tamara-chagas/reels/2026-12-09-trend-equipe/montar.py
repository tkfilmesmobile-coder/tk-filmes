"""Trend de homenagem à equipe ("Eles pensavam que estavam sendo gravados para uma trend de dancinha...") — pedido da Talyta,
09/12/2026, a partir da referência baixada. Só pessoas da equipe (sem a Tamara), sem texto na tela no material de origem,
sem a maquiagem de hematoma do 25/11, sem tela de computador legível e sem quem não é da equipe.
Gera trend-equipe-com-audio-ref.mp4 (com a música da referência) e trend-equipe-sem-audio.mp4."""
import subprocess, pathlib, imageio_ffmpeg
from playwright.sync_api import sync_playwright
f = imageio_ffmpeg.get_ffmpeg_exe(); A = pathlib.Path(__file__).parent; Q = A / "_q"; Q.mkdir(exist_ok=True)
G = "G:/Meu Drive/Tamara Chagas/CONTEÚDO/B-ROLL/"; C = "../2026-11-25-contra-violencia/edicao/public/c/"; I = "../2026-11-27-institucionais/edicao/public/"
DUR = 3.4
CENAS = [  # (vídeo, início, frase) — uma pessoa por cena, sem repetir; sem a moça de camisa azul (Talyta, 09/12)
    (G + "04_EQUIPE-FALANDO/FALA_branco_entrada_horario_05.MOV", 0.2, "Eles pensavam que estavam sendo gravados para um vídeo como outro qualquer"),
    (G + "04_EQUIPE-FALANDO/FALA_moca_mesa_bom-dia-incompleto_07.MOV", 0.3, "Mas a verdade é que a gente queria dizer uma coisa…"),
    (G + "02_EQUIPE-TRABALHANDO/EQUIPE_recepcao-parede-do-logo_03_usar-ate-9s.MOV", 2.7, "A gente sabe o quanto vocês se dedicam todos os dias"),
    (I + "v1.mp4", 0.6, "Tem os que recebem todo mundo com alegria"),
    (I + "v2.mp4", 20.0, "Tem os que explicam tudo com paciência"),
    (C + "f00.mp4", 0.1, "Tem os que se tornaram família"),
    (C + "f04.mp4", 0.0, "Cada um com a sua história"),
    (C + "f03.mp4", 0.1, "Lado a lado com a gente"),
]
# telas escuras antes do agradecimento (as frases que antes iam em pessoas repetidas)
CARTOES = ["Um escritório não é feito só de processos.<br>Somos feitos de <b>gente</b>.", "E sem vocês, a gente jamais<br>chegaria até aqui."]
FIM = 3.2
CSS = """html,body{margin:0;background:transparent;width:1080px;height:1920px}
.t{position:absolute;left:110px;right:110px;top:1080px;text-align:center;font:700 56px/1.18 Inter,sans-serif;color:#fff;
text-shadow:0 2px 8px rgba(0,0,0,.6),0 0 3px rgba(0,0,0,.7)}.t b{font-weight:800;font-size:1.25em}"""
LINK = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;700;800&display=swap" rel="stylesheet">'
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for i, (_, _, txt) in enumerate(CENAS):
        topo = {2: 1420}.get(i, 1080)  # cena 2 (dupla na recepção): o rosto da moça fica na altura do texto, então o texto desce
        h = Q / f"t{i:02d}.html"; h.write_text(f'<!doctype html><meta charset="utf-8">{LINK}<style>{CSS}</style><div class="t" style="top:{topo}px">{txt}</div>', encoding="utf-8")
        pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(150)
        pg.screenshot(path=str(Q / f"t{i:02d}.png"), omit_background=True)
    logo = (A.parent.parent / "marca" / "logo-claro-recortado.png").as_uri()
    h = Q / "fim.html"
    h.write_text(f'<!doctype html><meta charset="utf-8">{LINK}<style>html,body{{margin:0;width:1080px;height:1920px;background:#0d0d0d;font-family:Inter}}'
                 f'.c{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;text-align:center}}'
                 f'.a{{font-size:74px;font-weight:300;letter-spacing:-.02em}}.a b{{font-weight:800}}.l{{margin-top:70px;width:220px}}</style>'
                 f'<div class="c"><div class="a">Obrigada,<br><b>equipe.</b> 🤎</div><img class="l" src="{logo}"></div>', encoding="utf-8")
    pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(Q / "fim.png"))
    for k, txt in enumerate(CARTOES):
        h = Q / f"c{k}.html"
        h.write_text(f'<!doctype html><meta charset="utf-8">{LINK}<style>html,body{{margin:0;width:1080px;height:1920px;background:#0d0d0d;font-family:Inter}}'
                     f'.c{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:#fff;text-align:center;padding:0 110px}}'
                     f'.a{{font-size:62px;line-height:1.22;font-weight:300;letter-spacing:-.02em}}.a b{{font-weight:800}}</style><div class="c"><div class="a">{txt}</div></div>', encoding="utf-8")
        pg.goto(h.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
        pg.screenshot(path=str(Q / f"c{k}.png"))
    b.close()

HDR = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,"
partes = []
for i, (v, ini, _) in enumerate(CENAS):
    e = subprocess.run([f, "-i", v], capture_output=True, text=True, errors="replace").stderr
    tm = HDR if "arib-std-b67" in e or "smpte2084" in e else ""
    o = Q / f"p{i:02d}.mp4"
    subprocess.run([f, "-y", "-loglevel", "error", "-ss", f"{ini:.2f}", "-i", v, "-i", str(Q / f"t{i:02d}.png"), "-t", f"{DUR:.3f}", "-an",
                    "-filter_complex", f"[0:v]{tm}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p[b];[b][1:v]overlay=0:0,"
                    f"fade=t=in:st=0:d=0.12,format=yuv420p[v]", "-map", "[v]", "-c:v", "libx264", "-crf", "17", "-preset", "medium", str(o)], check=True)
    partes.append(o)
for k in range(len(CARTOES)):
    o = Q / f"pc{k}.mp4"
    subprocess.run([f, "-y", "-loglevel", "error", "-loop", "1", "-i", str(Q / f"c{k}.png"), "-t", f"{FIM}", "-vf", "fps=30,fade=t=in:st=0:d=0.35,format=yuv420p",
                    "-c:v", "libx264", "-crf", "17", str(o)], check=True)
    partes.append(o)
o = Q / "pfim.mp4"
subprocess.run([f, "-y", "-loglevel", "error", "-loop", "1", "-i", str(Q / "fim.png"), "-t", f"{FIM}", "-vf", "fps=30,fade=t=in:st=0:d=0.4,format=yuv420p",
                "-c:v", "libx264", "-crf", "17", str(o)], check=True)
partes.append(o)
(Q / "lista.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in partes), encoding="utf-8")
tot = DUR * len(CENAS) + FIM * (len(CARTOES) + 1)
subprocess.run([f, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(Q / "lista.txt"), "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                "-r", "30", "-movflags", "+faststart", str(A / "trend-equipe-sem-audio.mp4")], check=True)
subprocess.run([f, "-y", "-loglevel", "error", "-i", str(A / "trend-equipe-sem-audio.mp4"), "-i", str(Q / "referencia.mp4"), "-map", "0:v", "-map", "1:a",
                "-af", f"afade=t=out:st={tot - 2.0:.2f}:d=2.0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{tot:.2f}", "-movflags", "+faststart",
                str(A / "trend-equipe-com-audio-ref.mp4")], check=True)
subprocess.run([f, "-y", "-loglevel", "error", "-i", str(A / "trend-equipe-sem-audio.mp4"), "-vf", f"fps={30/tot:.4f},scale=180:-1,tile=10x3", "-frames:v", "1", str(Q / "folha.jpg")])
print("ok", round(tot, 1))

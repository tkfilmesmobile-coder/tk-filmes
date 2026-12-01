"""Monta o projeto Remotion a partir do padrão de 2026-11-27-institucionais + comp.tsx.txt e converte os brutos."""
import re, shutil, pathlib, subprocess, imageio_ffmpeg
A = pathlib.Path("../2026-11-27-institucionais/edicao"); E = pathlib.Path("edicao")
(E / "src").mkdir(parents=True, exist_ok=True); (E / "public").mkdir(exist_ok=True)
for f in ("package.json", "remotion.config.ts", "tsconfig.json", "src/index.ts", "public/logo.png", "public/piano.mp3"):
    shutil.copy(A / f, E / f)
a = (A / "src/Edicao.tsx").read_text(encoding="utf-8")
b = a[:a.index("/* =================== v1")]
b = re.sub(r"^//.*\n", "", b, flags=re.M).replace('Record<"v1" | "v2", Video>', "Record<string, Video>")
b = b.replace("top: 1010, fontFamily", "top: topo, fontFamily").replace("fonte?: string }> =\n  ({ dur,", "fonte?: string; topo?: number }> =\n  ({ dur, topo = 1010,")
b = b.replace("{chips.map(([c, t], i) => {", "{chips.map(([c, t], i) => { if (i > 0 && f < fr(t)) return null; /* sem vazio reservado */")
assert "vazio reservado" in b
assert "top: topo" in b and "topo = 1010" in b
(E / "src/Edicao.tsx").write_text("// Tamara Chagas · golpe da falsa central + 3 perguntas rápidas (01/12/2026)\n" + b + pathlib.Path("comp.tsx.txt").read_text(encoding="utf-8"), encoding="utf-8")
(E / "src/Root.tsx").write_text("""import { Composition } from "remotion";
import { Golpe, DURG, Nasce, Braco, Manicure, durP, FPS } from "./Edicao";
const c = { fps: FPS, width: 1080, height: 1920 };
export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Golpe" component={Golpe} durationInFrames={DURG} {...c} />
    <Composition id="Nasce" component={Nasce} durationInFrames={durP("nasce")} {...c} />
    <Composition id="Braco" component={Braco} durationInFrames={durP("braco")} {...c} />
    <Composition id="Manicure" component={Manicure} durationInFrames={durP("manicure")} {...c} />
  </>
);
""", encoding="utf-8")
f = imageio_ffmpeg.get_ffmpeg_exe()
B = "../2026-12-01-miniserie-ep1/bruto/"
for n, v in [("golpe", "copy_74C1E6F1-21BE-4306-A842-82F50BD6BCB9.mov"), ("nasce", "3A5B1796-879A-4FF5-A28E-03D2252C2607.mov"), ("braco", "9F1C5BED-A13C-472A-AF2E-9D16CE01624D.mov"), ("manicure", "F44B5C1C-F02B-471F-A645-F0A7FAA6300C.mov")]:
    if not (E / f"public/{n}.mp4").exists():
        r = subprocess.run([f, "-y", "-loglevel", "error", "-i", B + v, "-vf", "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-g", "15", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(E / f"public/{n}.mp4")], capture_output=True, text=True)
        print(n, r.returncode, r.stderr[-200:])

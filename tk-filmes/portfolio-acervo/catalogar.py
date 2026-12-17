# Cataloga as entregas da TK no Google Drive (H:\Meu Drive) pro portfólio do site.
# Uso: python catalogar.py            (retoma de onde parou; só processa arquivo novo ou mudado)
# Saída: catalogo.json (um item por entrega) e folhas/<id>.jpg (6 quadros de cada vídeo, pra revisão).
# Não sobe pro site sozinho: quem decide o que entra é revisar.py / publicar.py.
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import time

DRIVE = pathlib.Path(r"H:\Meu Drive")
AQUI = pathlib.Path(__file__).resolve().parent
CAT, FOLHAS = AQUI / "catalogo.json", AQUI / "folhas"
FFMPEG = pathlib.Path.home() / "AppData/Local/Programs/Edvid/ffmpeg.exe"
FFPROBE = FFMPEG.with_name("ffprobe.exe")
VIDEO, ARTE = {".mp4", ".mov", ".m4v"}, {".jpg", ".jpeg", ".png", ".webp"}

# o que nunca é entrega
FORA = re.compile(r"BRUTO|B-ROLL|_ARQUIVO|PARA EDITAR|TAKES|DOCUMENTA|Comprovante|gravados|Claude Code|REFER.NCIAS|versoes|"
                  r"DUPLICAD|IDENTIDADE VISUAL|FOTOS|Feedbacks|Clube VIP|^Pasta sem nome|Video_imovel|Meus doces|KB Centro|"
                  r"^MERCADO\\|Priscilla|ANTES DO PERFIL|Anna Waleska|BANCO DE B-ROLL|Pernambucana", re.I)
CAMERA = re.compile(r"^(IMG|VID|PXL|MVI|DJI|C\d{4}|GX|GH|DSC)?[_-]?\d{3,}\.", re.I)  # nome de câmera = bruto
EDITADO = re.compile(r"EDITAD|PORTF.LIO", re.I)

# nicho pela pasta do cliente (a primeira regra que bater vence)
NICHOS = [
    (r"^Amanda Brasileiro\\CASAMENTO", "Casamento e eventos"),
    (r"^HELENA|^Marielly|^GESSYLAINE", "Casamento e eventos"),
    (r"^PASSAPORTE DO GALEGUINHO", "Gastronomia"),
    (r"^Dra\. Camilla|^Dra\. Annalibya|^Dra\. Eduarda|Bastidor TK - Anna", "Saúde"),
    (r"^Ary Magalh|^Dra\. Alana", "Beleza e estética"),
    (r"^Start Fitnes|^FOR.A E VIGOR|Bastidor TK - Start", "Fitness"),
    (r"^Tamara Chagas|TK FILMES\\03 CLIENTES\\03 Tamara", "Advocacia"),
    (r"^MERCADINHO|^DIMITRI|^Pingo de Gente|Bastidor TK - Pingo|^Amanda Brasileiro", "Varejo e moda"),
    (r"^TK FILMES|EDITADO\.mp4$|^Post TK|^Carrossel TK|^Um dia na TK", "Conteúdo da TK"),
]


def nicho(rel):
    for pad, n in NICHOS:
        if re.search(pad, rel, re.I):
            return n
    return "?"


def candidato(rel, ext):
    nome = os.path.basename(rel)
    if FORA.search(rel):
        return False
    if ext in VIDEO and CAMERA.match(nome) and not EDITADO.search(rel):
        return False
    return True


def sonda(p):
    r = subprocess.run([str(FFPROBE), "-v", "error", "-print_format", "json", "-show_entries",
                        "format=duration:stream=codec_type,width,height:stream_tags=rotate:stream_side_data=rotation", str(p)],
                       capture_output=True, text=True, timeout=600)
    j = json.loads(r.stdout or "{}")
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
    w, h = v.get("width", 0), v.get("height", 0)
    rot = abs(int(float(v.get("tags", {}).get("rotate", 0) or next((d.get("rotation", 0) for d in v.get("side_data_list", [])), 0) or 0)))
    if rot in (90, 270):
        w, h = h, w
    return float(j.get("format", {}).get("duration", 0) or 0), w, h, any(s.get("codec_type") == "audio" for s in j.get("streams", []))


def folha(p, dur, destino):
    """6 quadros lado a lado (160 px de largura cada) pra revisar o vídeo sem abrir."""
    pontos = [dur * k / 7 for k in range(1, 7)]
    entradas, filtros = [], []
    for i, t in enumerate(pontos):
        entradas += ["-ss", f"{t:.2f}", "-i", str(p)]
        filtros.append(f"[{i}:v]scale=160:-2,setsar=1,pad=160:284:(ow-iw)/2:(oh-ih)/2[q{i}]")
    filtros.append("".join(f"[q{i}]" for i in range(6)) + "hstack=6")
    subprocess.run([str(FFMPEG), "-v", "error", "-y", *entradas, "-filter_complex", ";".join(filtros), "-frames:v", "1", "-q:v", "5", str(destino)],
                   check=True, timeout=900)


def main():
    FOLHAS.mkdir(parents=True, exist_ok=True)
    cat = json.loads(CAT.read_text(encoding="utf-8")) if CAT.exists() else {}
    achados = []
    for raiz, dirs, arqs in os.walk(DRIVE):
        dirs[:] = [d for d in dirs if not d.startswith((".", "$"))]
        for a in arqs:
            ext = os.path.splitext(a)[1].lower()
            if ext in VIDEO | ARTE:
                rel = os.path.relpath(os.path.join(raiz, a), DRIVE)
                if candidato(rel, ext):
                    achados.append((rel, ext))
    print(f"{len(achados)} candidatos", flush=True)
    t0, feitos = time.time(), 0
    for n, (rel, ext) in enumerate(sorted(achados), 1):
        p = DRIVE / rel
        try:
            st = p.stat()
        except OSError:
            continue
        chave = hashlib.sha1(rel.encode("utf-8")).hexdigest()[:12]
        assinatura = f"{st.st_size}-{int(st.st_mtime)}"
        if cat.get(chave, {}).get("assinatura") == assinatura:
            continue
        item = {"id": chave, "caminho": rel, "tipo": "video" if ext in VIDEO else "arte", "cliente": rel.split(os.sep)[0],
                "nicho": nicho(rel), "bytes": st.st_size, "assinatura": assinatura, "visto": time.strftime("%Y-%m-%d")}
        try:
            if ext in VIDEO:
                item["duracao"], item["w"], item["h"], item["audio"] = sonda(p)
                if item["duracao"] > 0:
                    folha(p, item["duracao"], FOLHAS / f"{chave}.jpg")
            else:
                subprocess.run([str(FFMPEG), "-v", "error", "-y", "-i", str(p), "-vf", "scale=320:-2", "-frames:v", "1", "-q:v", "5",
                                str(FOLHAS / f"{chave}.jpg")], check=True, timeout=300)
                r = subprocess.run([str(FFPROBE), "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(p)],
                                   capture_output=True, text=True)
                w, h = (r.stdout.strip().split(",") + ["0", "0"])[:2]
                item["w"], item["h"] = int(w or 0), int(h or 0)
        except Exception as e:  # arquivo corrompido ou que o Drive não baixou: anota e segue
            item["erro"] = str(e)[:200]
        cat[chave] = item
        feitos += 1
        if feitos % 10 == 0:
            CAT.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"{n}/{len(achados)} · {feitos} novos · {time.time() - t0:.0f}s", flush=True)
    CAT.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"fim: {feitos} novos, catálogo com {len(cat)} itens", flush=True)


if __name__ == "__main__":
    sys.exit(main())

# Abre a calculadora e o painel de preços NESTE computador (ninguém de fora acessa).
# Uso: python servidor.py [porta]     Calculadora: http://localhost:8124     Painel: http://localhost:8124/painel/
# Serve só pra trabalhar aqui. No ar, quem guarda os preços é o servidor do site, com login (ver LEIA-ME.md).
import functools
import http.server
import json
import os
import pathlib
import re
import shutil
import sys

PASTA = pathlib.Path(__file__).resolve().parent
PRECOS = PASTA / "precos.json"
PORTFOLIO = PASTA.parent / "site-prototipo-dez"  # o botão "Conheça nossos trabalhos" abre este site em /portfolio/
PORTA = int(sys.argv[1]) if len(sys.argv) > 1 else 8124
LOCAIS = {f"localhost:{PORTA}", f"127.0.0.1:{PORTA}"}


def numeros_ok(x):
    """Nenhum preço negativo nem texto no lugar de número."""
    if isinstance(x, dict):
        return all(numeros_ok(v) for v in x.values())
    if isinstance(x, list):
        return all(numeros_ok(v) for v in x)
    if isinstance(x, (int, float)) and not isinstance(x, bool):
        return 0 <= x < 1_000_000
    return isinstance(x, (str, bool))


class Servidor(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".js": "text/javascript", ".json": "application/json", ".svg": "image/svg+xml"}

    def translate_path(self, path):
        if re.match(r"/portfolio(/|$|[?#])", path):
            self.directory, antes = str(PORTFOLIO), self.directory
            try:
                return super().translate_path(path[len("/portfolio"):] or "/")
            finally:
                self.directory = antes
        return super().translate_path(path)

    def do_GET(self):
        # vídeo do portfólio: o navegador pede por pedaços (Range)
        faixa = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        caminho = self.translate_path(self.path)
        if not faixa or not os.path.isfile(caminho):
            return super().do_GET()
        total = os.path.getsize(caminho)
        ini, fim = int(faixa[1]), min(int(faixa[2] or total - 1), total - 1)
        if ini > fim:
            return self.send_error(416)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(caminho))
        self.send_header("Content-Range", f"bytes {ini}-{fim}/{total}")
        self.send_header("Content-Length", str(fim - ini + 1))
        self.end_headers()
        with open(caminho, "rb") as f:
            f.seek(ini)
            falta = fim - ini + 1
            while falta > 0 and (bloco := f.read(min(65536, falta))):
                try:
                    self.wfile.write(bloco)
                except ConnectionError:
                    return
                falta -= len(bloco)

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def responder(self, codigo, texto):
        corpo = json.dumps({"mensagem": texto}, ensure_ascii=False).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_POST(self):
        # só aceita pedido vindo do próprio painel: outro site aberto no navegador não consegue mudar preço
        origem = (self.headers.get("Origin") or "").removeprefix("http://")
        if self.path != "/salvar" or self.headers.get("Host") not in LOCAIS or origem not in LOCAIS:
            return self.responder(403, "Pedido recusado.")
        try:
            tamanho = int(self.headers.get("Content-Length", 0))
            if not 0 < tamanho < 100_000:
                raise ValueError
            dados = json.loads(self.rfile.read(tamanho))
            atuais = json.loads(PRECOS.read_text(encoding="utf-8"))
            if not isinstance(dados, dict) or set(dados) != set(atuais) or not numeros_ok(dados):
                raise ValueError
        except ValueError:
            return self.responder(400, "Algum valor não é válido. Nada foi alterado.")
        shutil.copyfile(PRECOS, PASTA / "precos.anterior.json")
        novo = PASTA / "precos.novo.json"
        novo.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        novo.replace(PRECOS)
        self.responder(200, "Preços salvos.")


if __name__ == "__main__":
    print(f"Calculadora: http://localhost:{PORTA}   Painel: http://localhost:{PORTA}/painel/")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORTA), functools.partial(Servidor, directory=str(PASTA))).serve_forever()

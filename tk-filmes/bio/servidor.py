# Abre a página da bio NESTE computador (ninguém de fora acessa), com a calculadora e o portfólio nos mesmos
# endereços que vão ter no ar: /calculadora/ e /portfolio/.
# Uso: python servidor.py [porta]     Página: http://localhost:8125
import functools
import http.server
import pathlib
import re
import sys

PASTA = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(PASTA.parent / "calculadora"))
import servidor as calculadora  # reaproveita o servidor da calculadora (vídeo por pedaços, sem cache)

PORTA = int(sys.argv[1]) if len(sys.argv) > 1 else 8125


class Bio(calculadora.Servidor):
    def translate_path(self, path):
        dentro = re.match(r"/calculadora(?=/|$|[?#])", path)
        if not dentro:
            return super().translate_path(path)
        self.directory, antes = str(calculadora.PASTA), self.directory
        try:
            return super().translate_path(path[dentro.end():] or "/")
        finally:
            self.directory = antes

    def do_POST(self):  # preço só muda pelo painel da calculadora
        self.responder(403, "Pedido recusado.")


if __name__ == "__main__":
    print(f"Página da bio: http://localhost:{PORTA}")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORTA), functools.partial(Bio, directory=str(PASTA))).serve_forever()

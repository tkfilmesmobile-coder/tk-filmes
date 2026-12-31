"""Aplica a identidade da TK no protótipo do CRM só por CSS: não mexe no texto, na marcação nem no script."""
import base64, pathlib, sys
CRM = pathlib.Path(__file__).resolve().parents[1]; RAIZ = CRM.parents[1]
ORIG = CRM / "_original/pacote/00_Protótipo_TK_Filmes.html"; SAIDA = CRM / "pacote/00_Protótipo_TK_Filmes.html"
k = (RAIZ / "_contexto/marca/logo-2.0/icone-k.svg").read_bytes()
K = "data:image/svg+xml;base64," + base64.b64encode(k).decode()
CSS = """
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<style id="marca-tk">
/* Identidade TK Filmes: visual limpo e técnico; creme, marrom e caramelo só como detalhe; Montserrat (sem serifa) em tudo */
:root{--bg:#FBF9F7;--panel:#fff;--ink:#3A2A23;--muted:#8A7A70;--border:#ECE4DD;--accent:#5A3A2E;--pale:#F5EEE8;--green:#3F6B52;--red:#A8443A;--caramelo:#CD9365;--marrom:#5A3A2E}
body{font:14px/1.55 Montserrat,system-ui,sans-serif;background:var(--bg);color:var(--ink);font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}
h1,h2,.kpi{font-family:Montserrat,system-ui,sans-serif;letter-spacing:-.02em}
h1{font-size:28px;font-weight:500;color:var(--ink)}h2{font-size:17px;font-weight:600;color:var(--ink)}.kpi{font-size:30px;font-weight:400;color:var(--ink)}
h3{font-weight:600}
button{border-radius:8px;padding:9px 16px;font-weight:600;font-size:13px;border-color:var(--border);background:#fff;transition:border-color .15s,background .15s}
button:hover{border-color:#D9CABE;background:#FDFBF9}
button.primary{background:var(--marrom);border-color:var(--marrom);color:#fff}button.primary:hover{background:#4A2F25}
button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:2px solid var(--caramelo);outline-offset:2px}
/* menu lateral claro */
aside{background:#fff;color:var(--ink);border-right:1px solid var(--border);padding:24px 12px}
.logo{font:500 15px/1 Montserrat,sans-serif;letter-spacing:.28em;color:var(--ink);padding:0 12px;display:flex;flex-wrap:wrap;align-items:center;gap:10px}
.logo::before{content:"";width:22px;height:22px;background:url("__K__") center/contain no-repeat}
.logo span{flex-basis:100%;font:600 9.5px Montserrat,sans-serif;letter-spacing:.3em;color:var(--muted);margin-top:4px}
nav{margin-top:28px;gap:2px}
nav button{color:#6E5E55;border-radius:6px;font-weight:500;font-size:13.5px;padding:10px 12px;position:relative}
nav button:hover{background:var(--pale);color:var(--ink)}
nav button.on{background:var(--pale);color:var(--ink);font-weight:600}
nav button.on::before{content:"";position:absolute;left:0;top:9px;bottom:9px;width:2px;border-radius:2px;background:var(--caramelo)}
aside .bottom{border-top:1px solid var(--border);color:var(--muted);font-size:11.5px}
/* cabeçalho */
header{padding-bottom:20px;border-bottom:1px solid var(--border)}
.breadcrumb{font-size:10.5px;letter-spacing:.18em;text-transform:uppercase;color:var(--muted);font-weight:600}
.notice{background:#fff;color:var(--muted);border:1px solid var(--border);border-radius:8px;font-size:12.5px}
.notice::before{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--caramelo);margin-right:10px;vertical-align:middle}
.status{color:var(--green)}
/* cartões */
.card{border-radius:10px;border-color:var(--border);box-shadow:none}
.row{border-bottom-color:var(--border)}
.tag{background:var(--pale);color:#7A5440;border-radius:4px;padding:3px 8px;font-weight:600;font-size:11px}
.tag.good{background:#EDF3EE;color:var(--green)}.tag.bad{background:#F8ECE9;color:var(--red)}
.bar{height:4px;background:#F0E8E1}.bar i{background:var(--caramelo)}
.lane{background:transparent;border:1px solid var(--border);border-radius:10px}
.lead{border-color:var(--border);border-radius:8px;box-shadow:none}
th{color:var(--muted);font-weight:600;letter-spacing:.12em;font-size:10.5px}
td,th{border-bottom-color:var(--border)}
.portal .hero{background:#fff;border:1px solid var(--border);border-radius:10px}
/* janelas e formulários */
dialog{border:1px solid var(--border);border-radius:12px;box-shadow:0 24px 64px rgba(58,42,35,.18)}
dialog::backdrop{background:rgba(58,42,35,.35)}
input,textarea,select{border-color:#E0D5CC;border-radius:8px}
label{font-weight:600;font-size:13px;color:var(--ink)}
@media(max-width:720px){aside{border-right:0;border-bottom:1px solid var(--border)}h1{font-size:24px}}
</style>
""".replace("__K__", K)
t = ORIG.read_text(encoding="utf-8")
assert t.count("</head>") == 1
SAIDA.write_text(t.replace("</head>", CSS + "</head>"), encoding="utf-8")
print("ok")

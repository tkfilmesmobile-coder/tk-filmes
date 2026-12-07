import json,sys
INV=json.load(open("analise/inventario.json",encoding="utf-8"))
for n in sys.argv[1:]:
    ws=INV[n+".MOV"]["palavras"]
    print("==",n); print(" ".join(f"{w['p']}@{w['ini']:.2f}" for w in ws))

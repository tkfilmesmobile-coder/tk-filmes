"""Copia do Drive em blocos, retomando do ponto em que parou. uso: python copiar.py 3709 3712 3713"""
import sys,time,pathlib,shutil
G=pathlib.Path("G:/Meu Drive/Tamara Chagas/Confraternização"); B=pathlib.Path("bruto")
for n in sys.argv[1:]:
    fim=B/f"IMG_{n}.MOV"; p=B/f"IMG_{n}.part"
    if fim.exists(): continue
    o=G/f"IMG_{n}.MOV"; T=o.stat().st_size; erros=0
    p.touch()
    with open(p,"r+b") as d:
        # recua 4 MB: o fim do pedaço interrompido pode estar incompleto
        pos=max(0,p.stat().st_size-4*2**20); d.seek(pos); d.truncate()
        while pos<T:
            try:
                with open(o,"rb") as f:
                    f.seek(pos)
                    while pos<T:
                        b=f.read(4*2**20)
                        if not b: break
                        d.write(b); pos+=len(b)
            except OSError as e:
                erros+=1; d.seek(pos); d.truncate()
                if erros>60: print(n,"desisti em",pos,e,flush=True); break
                time.sleep(3)
    if p.stat().st_size==T: p.rename(fim); print(n,"ok",T,"erros",erros,time.strftime("%H:%M:%S"),flush=True)

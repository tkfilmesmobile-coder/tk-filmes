import re
t=open('montar3.py',encoding='utf8').read()
def r(a,b,n=1):
    global t; assert t.count(a)==n,(a,t.count(a)); t=t.replace(a,b)
r('After movie v4','After movie v5'); r('DROP = round(22 * BAR, 4);','SH = 2 * BAR; DROP = round(24 * BAR, 4);')
# vozes deslocadas pela abertura escrita
a=t.index('V = [('); b=t.index('\n',a)
t=t[:a]+'V = [(2.72 + SH, 3706, 114.57, 120.15), (9.6 + SH, 3712, 45.75, 49.45), (14.2 + SH, 3712, 49.85, 53.2), (19.4 + SH, 3713, 38.95, 44.72), (27.2 + SH, 3706, 122.2, 128.2), (35.0 + SH, 3706, 153.65, 157.5), (41.0 + SH, 3712, 91.55, 96.85), (64.6 + X, 3707, 5.5, 8.05), (67.8 + X, 3713, 168.75, 174.8)]\n# pancada no fim de cada frase (tempo, força)\nHIT = [(1.95, .7), (SH, 1)] + [(x + SH, 1) for x in (8.25, 13.2, 17.5, 25.15, 33.1, 38.7, 46.2)]'+t[b:]
a=t.index('C = [('); b=t.index('assert all(abs')
t=t[:a]+'''o = lambda *c: (round(c[0] + SH, 4), round(c[1] + SH, 4)) + c[2:]
C = [(0, round(SH, 4), 0, 0, 1), o(0, 2.4, 3675, 1.0, .8), o(2.4, 4.9, 3677, .2, .8), o(4.9, 6.75, 3706, (S, 0), 1), o(6.75, 8.25, 3705, 17.2, .8), o(8.25, 9.5, 3703, 10.0, .8), o(9.5, 13.2, 3712, (S, 1), 1), o(13.2, 14.4, 3707, 13.8, .8), o(14.4, 17.5, 3712, (S, 2), 1), o(17.5, 19.2, 3709, 55.3, .8),
     o(19.2, 22.0, 3713, (S, 3), 1), o(22.0, 23.6, 3705, 14.4, .8), o(23.6, 25.15, 3713, (S, 3), 1), o(25.15, 27.1, 3709, 33.2, .8), o(27.1, 29.4, 3706, (S, 4), 1), o(29.4, 31.2, 3709, 29.7, .8), o(31.2, 33.1, 3705, .2, .8), o(33.1, 34.9, 3703, 5.0, .8),
     o(34.9, 37.0, 3706, (S, 5), 1), o(37.0, 40.8, 3709, 49.3, .8), o(40.8, 45.05, 3712, (S, 6), 1), o(45.05, 46.2, 3716, 2.6, .8), (round(46.2 + SH, 4), DROP, 0, 0, 1),
     (d(0), d(3), 3715, 23.0, .8), (d(3), d(4), 3715, 10.8, .8), (d(4), d(6), 3717, 8.5, .8), (d(6), d(8), 3718, 1.7, .8), (d(8), d(10), 3717, 10.92, .56), (d(10), d(12), 3717, 1.5, .8), (d(12), d(14), 3718, 4.7, .8), (d(14), d(16), 3719, 18.5, .8), (d(16), d(18), 3715, 34.1, .8), (d(18), d(20), 3718, 15.35, .8),
     (d(20), d(21), 3691, .3, .8), (d(21), d(22), 3689, .9, .8), (d(22), d(23), 3693, .3, .8), (d(23), d(24), 3692, .1, .8), (d(24), d(25), 3687, 1.0, .8), (d(25), d(26), 3690, .3, .8), (d(26), d(28), 3715, 37.2, .8), (d(28), d(30), 3715, 39.9, .8), (d(30), d(32), 3719, 13.2, .8), (d(32), d(34), 3699, 1.4, .8), (d(34), d(36), 3700, 1.2, .8), (d(36), E, 3719, 28.6, .8),
     (E, 66.0 + X, 3707, 3.5, .8), (66.0 + X, 67.6 + X, 3707, 16.3, .8), (67.6 + X, 70.6 + X, 3713, (S, 8), 1), (70.6 + X, 72.6 + X, 3719, 4.9, .8), (72.6 + X, 74.0 + X, 3715, 25.0, .8), (74.0 + X, FIM, 3709, 64.8, .8)]
C = [(round(c[0], 4), round(c[1], 4)) + c[2:] for c in C]
'''+t[b:]
r('fr = lambda t: round(t * F)','fr = lambda t: round(t * F)\nIN = "<style>.c{bottom:auto;top:%dpx}</style><div class=c>%s</div>"\nTX = [(.45, 4.05, IN % (760, "<span style=\\"font:400 76px \'Playfair Display\'\\">Mais do que</span>")), (1.95, 4.05, IN % (880, "<b style=\\"font-size:150px\\">uma equipe…</b>")), (.9, 4.05, IN % (1640, "<span style=\\"font:400 25px Inter;letter-spacing:.16em;opacity:.62\\">produzido por TK Filmes</span>"))]')
r("wght@1,500&family","wght@0,400;1,500&family"); r("Inter:wght@600&","Inter:wght@400;600&")
r('def legendas():\n    f = [l[3] for l in L if','def legendas():\n    f = [x for x in [l[3] for l in L] + [x[2] for x in TX] if')
r('<div class=c>{x}</div>"','{x if x[0] == chr(60) and "class=c" in x else f\'<div class=c>{x}</div>\'}"')
r('"g4" if i else "g3"]).encode()','"g5"] + [h for h in HIT if c[0] - 1 < h[0] < c[1]] + ([TX] if not c[0] else [])).encode()')
a=t.index('    P = subprocess.Popen([FF, "-v", "error", "-threads", "2", "-ss"'); b=t.index('\n',a); l=t[a:b]
l=l.replace('fps={F},','{f\'minterpolate=fps={F}:mi_mode=blend\' if v < .75 else f\'fps={F}\'},').replace('P = subprocess','P = None if not n else subprocess',1); t=t[:a]+l+t[b:]
r('        b = P.stdout.read(W * H * 3)\n','        b = P.stdout.read(W * H * 3) if P else bytes(W * H * 3)\n')
r('P.stdout.close(); P.wait();','P and (P.stdout.close(), P.wait());')
r('    for x, a, b in leg:','    for x, a, b in leg + ([(x, a, b) for a, b, x in TX] if not t0 else []):')
r('        if pb:\n','        if not n: im[:] = 0\n        elif pb:\n')
r('        if T: im *=','        if T and n: im *=')
r('solta = d(0) - .01','solta = n and d(0) - .01')
r('np.interp(t, [0, 1.0, DROP - .3, DROP - .04, DROP, FIM - 1.6, FIM - .1], [0, 1, 1, .15, 1, 1, 0])','np.interp(t, [FIM - 1.6, FIM - .1], [1, 0])')
r('        im *= np.interp(t, [FIM','''        for q, f in HIT:  # pancada: clarão, zoom e tremor que somem em meio segundo
            u = t - q + .5 / F
            if 0 <= u < .8:
                z = 1 + .17 * f * np.exp(-u / .13); s = 26 * f * np.exp(-u / .14); m = cv2.getRotationMatrix2D((W / 2, H / 2), 1.1 * f * np.exp(-u / .12) * np.cos(u * 60), z); m[:, 2] += s * np.sin(u * 71), s * np.cos(u * 83)
                im = cv2.warpAffine(im, m, (W, H), borderMode=cv2.BORDER_REFLECT); g = (.62 if n else .12) * f * np.exp(-u / .065); im = im * (1 - g) + 250 * g
        im *= np.interp(t, [FIM''')
r('8 + 6 + 6 + 2 compassos','8 + 6 + 6 + 2 + 2 compassos'); r('(D0 - 8 * BAR, 6), (D0 - 2 * BAR, 2)','(D0 - 8 * BAR, 6), (D0 - 4 * BAR, 2), (D0 - 2 * BAR, 2)')
r('[0, 1.2, DROP - .55, DROP - .4,','[0, 1.2, SH + 46.15, SH + 46.25,'); r('[0, .5, .5, .06, .06, 1.12, 1.12, .5, .5, .95, .95, 0]','[0, .6, .6, .03, .03, 1.2, 1.2, .5, .5, 1, 1, 0]')
a=t.index('    boom(.3, .16)'); b=t.index('\n',a)
t=t[:a]+'''    rng = np.random.default_rng(5)
    for q, f in HIT:  # batida grave + baque abafado com cauda
        boom(q, .62 * f, 125, 33, 1.5); k = int(1.1 * SR); r = np.convolve(rng.standard_normal(k), np.ones(90) / 90, "same"); r /= r.std(); y = np.arange(k) / SR; i = int(q * SR); e[i:i + k] += .17 * f * r * (np.exp(-y / .05) + .28 * np.exp(-y / .32))
    boom(DROP, .75, 125, 33, 1.7); boom(74.0 + X, .45)'''+t[b:]
r('| pico"','| pancadas", [dB(x[int(q * SR):int((q + .25) * SR)]) for q, _ in HIT], "| pico"')
open('montar3.py','w',encoding='utf8').write(t)

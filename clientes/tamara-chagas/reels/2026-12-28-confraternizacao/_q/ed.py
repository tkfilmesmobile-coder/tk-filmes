t=open('montar3.py',encoding='utf8').read()
def r(a,b,n=1):
    global t; assert t.count(a)==n,(a,t.count(a)); t=t.replace(a,b)
r('After movie v3','After movie v4')
r('FIM = 78.4; d = lambda b: round(DROP + b * B, 4)','d = lambda b: round(DROP + b * B, 4); MB = 40; E = d(MB); X = round(E - 64.2857, 4); FIM = 78.4 + X')
r('(64.6, 3707, 5.5, 8.05), (67.8, 3713','(64.6 + X, 3707, 5.5, 8.05), (67.8 + X, 3713')
a=t.index('(45.05, DROP,'); b=t.index('assert all(abs')
t=t[:a]+'''(45.05, DROP, 3716, 2.5, .8),
     (d(0), d(4), 3715, 22.8, .8), (d(4), d(6), 3715, 10.6, .8), (d(6), d(8), 3717, 8.85, .8), (d(8), d(10), 3718, 1.95, .8), (d(10), d(12), 3717, 1.55, .8), (d(12), d(14), 3709, 70.9, .8), (d(14), d(16), 3719, 18.5, .8), (d(16), d(18), 3715, 34.1, .8),
     (d(18), d(20), 3718, 15.35, .8), (d(20), d(22), 3717, 11.25, .8), (d(22), d(24), 3715, 37.2, .8), (d(24), d(25), 3691, .3, .8), (d(25), d(26), 3689, .9, .8), (d(26), d(27), 3693, .3, .8), (d(27), d(28), 3692, .1, .8), (d(28), d(29), 3687, 1.0, .8), (d(29), d(30), 3690, .3, .8),
     (d(30), d(32), 3715, 39.9, .8), (d(32), d(36), 3719, 28.6, .8), (d(36), E, 3719, 4.9, .8),
     (E, 66.0 + X, 3707, 9.7, .8), (66.0 + X, 67.6 + X, 3717, 2.6, .8), (67.6 + X, 70.6 + X, 3713, (S, 8), 1), (70.6 + X, 72.6 + X, 3718, 2.1, .8), (72.6 + X, 74.0 + X, 3719, 30.4, .8), (74.0 + X, FIM, 3709, 64.8, .8)]
'''+t[b:]
r('d(32) - .01','E - .01'); r('d(31), d(32), 73.6, 74.6,','d(MB - 1), E, 73.6 + X, 74.6 + X,'); r('boom(74.0, .3)','boom(74.0 + X, .3)'); r('int(d(32) * SR)','int(E * SR)')
r('CSS, "g3"]','CSS, "g4" if i else "g3"]')
r('    rng = np.random.default_rng(k)','    fx = np.arange(H, dtype="f4"); fx = np.exp(-((fx - 1400) / 210) ** 2)[:, None, None] * .5  # escurece atrás da legenda\n    rng = np.random.default_rng(k)')
r('        for a, b, y0, y1, r, al in T:\n','        if T: im *= 1 - fx * max(np.interp(t, [a - .1, a + .15, b, b + .15], [0, 1, 1, 0], 0, 0) for a, b, *_ in T)\n        for a, b, y0, y1, r, al in T:\n')
r('; N = 4\n','; N = 5\n')
r('X = .06; pos = 0','XF = .06; pos = 0'); r('(du + X) * SR','(du + XF) * SR'); r('q = int(X * SR)','q = int(XF * SR)')
open('montar3.py','w',encoding='utf8').write(t)

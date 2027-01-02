# The Tree tab's picture, an original flat drawing: a tree on a small floating island, six little houses and two rooms among
# the roots. It writes the four constants TREE_PIC, TREE_HUT, TREE_ROOM and TREE_DECK into index.html, in place.
# Change a number here, then: python docs/tree/draw.py
# The picture is 964 x 860 units. A house sits in a box of 160 x 140 with its floor at y = 118, a room in 120 x 112.
# Classes the app colours: w (windows) and r (a room's wall), dark until the topic is passed; l and g grow when the tab opens.
import math, os, re
def bez(P, t):
    a, b, c, d = P; u = 1 - t
    return tuple(u*u*u*a[i] + 3*u*u*t*b[i] + 3*u*t*t*c[i] + t*t*t*d[i] for i in (0, 1))
def catmull(P, n=10):   # a smooth line through points
    Q = [P[0]] + P + [P[-1]]; out = []
    for i in range(1, len(Q) - 2):
        q0, q1, q2, q3 = Q[i-1], Q[i], Q[i+1], Q[i+2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5*(2*q1[j] + (q2[j]-q0[j])*t + (2*q0[j]-5*q1[j]+4*q2[j]-q3[j])*t*t + (3*q1[j]-q0[j]-3*q2[j]+q3[j])*t**3) for j in range(len(q1))))
    out.append(tuple(Q[-2])); return out
def f(v): return '%d' % round(v)
def smooth(pts, close=True):   # points to a closed path of cubic curves
    n = len(pts); d = 'M%s %s' % (f(pts[0][0]), f(pts[0][1]))
    for i in range(n if close else n - 1):
        q0, q1, q2, q3 = pts[(i-1) % n], pts[i], pts[(i+1) % n], pts[(i+2) % n]
        c1 = (q1[0] + (q2[0]-q0[0])/6, q1[1] + (q2[1]-q0[1])/6); c2 = (q2[0] - (q3[0]-q1[0])/6, q2[1] - (q3[1]-q1[1])/6)
        d += 'C%s %s %s %s %s %s' % tuple(f(v) for v in (*c1, *c2, *q2))
    return d + ('Z' if close else '')
def limb(P, n=3):   # P: (x, y, width) along it; its outline
    L = catmull(P, n); A, B = [], []
    for i, p in enumerate(L):
        a, b = L[max(0, i-1)], L[min(len(L)-1, i+1)]; dx, dy = b[0]-a[0], b[1]-a[1]; l = math.hypot(dx, dy) or 1
        A.append((p[0] - dy/l*p[2]/2, p[1] + dx/l*p[2]/2)); B.append((p[0] + dy/l*p[2]/2, p[1] - dx/l*p[2]/2))
    e = L[-1]; q = L[-2]; dx, dy = e[0]-q[0], e[1]-q[1]; l = math.hypot(dx, dy); tip = (e[0] + dx/l*e[2]*.55, e[1] + dy/l*e[2]*.55)
    return smooth(A + [tip] + B[::-1])
def puff(cs):   # a clump of leaves: circles as one path
    return ''.join('M%s %sa%s %s 0 1 0 %s 0a%s %s 0 1 0 %s 0' % (f(x-r), f(y), f(r), f(r), f(2*r), f(r), f(r), f(-2*r)) for x, y, r in cs)
LIMBS = [
    [(480, 712, 168), (479, 672, 112), (474, 606, 88), (482, 520, 76), (486, 430, 64), (476, 340, 50), (474, 262, 36), (486, 196, 20)],
    [(470, 622, 54), (412, 584, 46), (318, 574, 34), (236, 580, 24), (168, 590, 14)],
    [(490, 590, 54), (556, 552, 44), (650, 542, 32), (728, 550, 24), (800, 562, 14)],
    [(480, 478, 46), (420, 420, 38), (336, 394, 28), (262, 392, 20), (206, 400, 12)],
    [(488, 446, 44), (552, 392, 36), (634, 368, 27), (704, 368, 20), (762, 376, 12)],
    [(474, 330, 34), (436, 268, 28), (388, 222, 20), (338, 206, 11)],
    [(480, 300, 34), (528, 240, 27), (582, 200, 20), (636, 188, 11)]]
ROOTS = [[(440, 706, 50), (392, 716, 30), (330, 704, 14)], [(520, 706, 50), (570, 716, 30), (632, 704, 14)], [(456, 712, 44), (444, 764, 26), (418, 812, 8)], [(504, 712, 44), (516, 766, 26), (546, 816, 8)], [(480, 716, 40), (482, 776, 22), (476, 828, 7)]]
# clumps of leaves: behind (dark), then the lighter layer on top of each
def clump(x, y, s, flip=1): return [(x + flip*a*s, y + b*s, r*s) for a, b, r in ((-92, 14, 40), (-48, -18, 52), (6, -36, 60), (58, -14, 50), (96, 16, 36), (0, 18, 52))]
BACK = [(184, 520, 1.12, 1), (784, 494, 1.12, -1), (226, 334, 1.06, -1), (744, 306, 1.06, 1), (340, 150, 0.98, 1), (640, 132, 0.98, -1), (482, 168, 1.06, 1), (482, 300, 1.2, -1), (370, 262, .8, 1), (604, 250, .8, 1)]
def caps(x, y, s, flip): return [(x + flip*a*s, y + b*s, r*s) for a, b, r in ((-52, -38, 20), (4, -60, 25), (54, -34, 17))]
def cap(x, y, r): return 'M%s %sa%s %s 0 0 1 %s 0c%s %s %s %s %s 0z' % (f(x-r*1.5), f(y), f(r*1.5), f(r*1.05), f(r*3), f(-r*.8), f(-r*.42), f(-r*2.2), f(-r*.42), f(-r*3))
TIERS = [[4, 5, 6], [2, 3, 7, 8, 9], [0, 1]]
def tier(ix):
    cs = [(x, y, r) for i in ix for x, y, r in clump(*BACK[i])]
    return '<g class="l"><path fill="#1b7767" d="%s"/><path fill="#2a9f83" d="%s"/><path fill="#5fd0a5" d="%s"/></g>' % (puff(cs), puff([(x - 5, y - 9, r * .84) for x, y, r in cs]), ''.join(cap(*c) for i in ix for c in caps(*BACK[i])))
art = {
  'halo': '<circle cx="482" cy="330" r="330" fill="#abb6f3" opacity=".05"/><circle cx="482" cy="330" r="250" fill="#abb6f3" opacity=".05"/>',
  'leaves': ''.join(tier(t) for t in TIERS),
  'wood': '<path fill="#74435f" d="%s"/><ellipse fill="#74435f" cx="482" cy="716" rx="80" ry="15"/>' % ''.join(limb(l) for l in LIMBS[1:] + LIMBS[:1]),
  'roots': '<path fill="#74435f" d="%s"/>' % ''.join(limb(r) for r in ROOTS),
  'light': '<path fill="#8d5874" d="%s"/>' % limb([(436, 700, 20), (446, 640, 17), (452, 560, 14), (463, 470, 12), (468, 390, 8), (468, 330, 3)])}
# the island: soil in two tones, and grass with an even scalloped edge
def soil(y0, h): return 'M150 %dC150 %d 246 %d 482 %dS814 %d 814 %dZ' % (y0, y0 + h*.62, y0 + h, y0 + h, y0 + h*.62, y0)
n, x0, x1, y = 11, 138, 826, 716; w = (x1 - x0) / n; edge = ''.join('q%.2f %d %.2f 0' % (-w/2, 26 if i % 2 else 18, -w) for i in range(n))
grass = 'M%d %dC%d %d %d 684 %d 684H%dC%d 684 %d %d %d %d%sZ' % (x0, y, x0, y-20, x0+34, x0+84, x1-84, x1-34, x1, y-20, x1, y, edge)
art['isle'] = '<path fill="#33204a" d="%s"/><path fill="#49305f" d="%s"/><path fill="#2a9f83" d="%s"/>' % (soil(712, 142), soil(712, 104), grass)
art['isle'] += '<path fill="#5fd0a5" d="M200 692h170a5 5 0 0 1 0 10H200a5 5 0 0 1 0-10zM604 690h130a5 5 0 0 1 0 10H604a5 5 0 0 1 0-10zM392 692h16a5 5 0 0 1 0 10h-16a5 5 0 0 1 0-10z"/>'
art['isle'] += '<g fill="#5f4377"><rect x="236" y="752" width="34" height="14" rx="7"/><rect x="694" y="756" width="30" height="12" rx="6"/><rect x="468" y="832" width="26" height="10" rx="5"/></g>'

# ---------- the houses and the rooms ----------
W, S = '#f6ead2', '#dfc9a6'   # wall, and the wall in shade
DECK = '<path fill="#c98a5e" d="M12 117h136v9a5 5 0 0 1-5 5H17a5 5 0 0 1-5-5z"/><path fill="#a0654a" d="M12 125h136v1a5 5 0 0 1-5 5H17a5 5 0 0 1-5-5z"/><path fill="#8a5372" d="M44 131h9l14 11h-9zM116 131h-9l-14 11h9z"/>'
win = lambda d: '<path class="w" d="%s"/>' % d
def circ(x, y, r): return 'M%g %ga%g %g 0 1 0 %g 0a%g %g 0 1 0 %g 0' % (x-r, y, r, r, 2*r, r, r, -2*r)
HUTS = [
 # 1 a round hut under a pointed roof
 '<path fill="%s" d="M42 118V72h76v46z"/><path fill="%s" d="M96 118V72h22v46z"/><path fill="#a8571f" d="M69 118V98a11 11 0 0 1 22 0v20z"/>' % (W, S) + win(circ(55, 93, 7) + circ(105, 93, 7)) +
 '<path fill="#f0b545" d="M25 76C48 70 66 46 77 15q3-5 6 0C94 46 112 70 135 76q4 7-3 8H28q-7-1-3-8z"/><path fill="#d08f28" d="M80 11q2 1 3 4C94 46 112 70 135 76q4 7-3 8H101C99 58 91 32 80 11z"/>',
 # 2 a tent of a cabin
 '<path fill="#ef6f5b" d="M80 20q4 0 7 5l50 86q3 7-4 7H27q-7 0-4-7l50-86q3-5 7-5z"/><path fill="#c9503f" d="M80 20q4 0 7 5l50 86q3 7-4 7H118L80 52z"/><path fill="%s" d="M80 52l38 66H42z"/><path fill="%s" d="M80 52l38 66H80z"/><path fill="#8f3a33" d="M70 118v-16a10 10 0 0 1 20 0v16z"/>' % (W, S) + win(circ(80, 80, 8)),
 # 3 a small tower with two roofs
 '<path fill="%s" d="M50 118V84h60v34zM61 74V46h38v28z"/><path fill="%s" d="M92 118V84h18v34zM86 74V46h13v28z"/><path fill="#2f6f9c" d="M72 118v-17a8 8 0 0 1 16 0v17z"/>' % (W, S) + win('M74 54h12v13H74zM55 95h11v12H55zM94 95h11v12H94z') +
 '<path fill="#5bb4e5" d="M28 79c12-1 20-5 27-13h50c7 8 15 12 27 13q4 7-2 8H30q-6-1-2-8zM42 44c14-3 25-12 35-30q3-4 6 0c10 18 21 27 35 30q4 6-2 7H44q-6-1-2-7z"/><path fill="#3a8fc2" d="M88 66h17c7 8 15 12 27 13q4 7-2 8H98zM80 12q2 0 3 2c10 18 21 27 35 30q4 6-2 7H94C93 36 88 24 80 12z"/>',
 # 4 a rounded cabin with one big window
 '<path fill="#9d8bee" d="M30 118V80a50 50 0 0 1 100 0v38z"/><path fill="#7866cf" d="M80 30a50 50 0 0 1 50 50v38h-22V80c0-22-10-42-28-50z"/><path fill="%s" d="M41 118V82a39 39 0 0 1 78 0v36z"/><path fill="%s" d="M96 118V46a39 39 0 0 1 23 36v36z"/>' % (W, S) + win(circ(80, 78, 18)) + '<path fill="none" stroke="#7866cf" stroke-width="4" d="M62 78h36M80 60v36M62 78a18 18 0 1 0 36 0a18 18 0 1 0-36 0"/><path fill="#7866cf" d="M70 118v-10a10 8 0 0 1 20 0v10z"/>',
 # 5 a box under a leaning roof, with a chimney
 '<path fill="#8a5372" d="M100 26h13v34h-13z"/><path fill="#b27a93" d="M97 21h19v8H97z"/><path fill="%s" d="M40 118V68l80-20v70z"/><path fill="%s" d="M98 118V53l22-5v70z"/><path fill="#a8456c" d="M49 118V95a9 9 0 0 1 18 0v23z"/>' % (W, S) + win('M78 76h15v17H78zM102 71h12v17h-12z') +
 '<path fill="#ef8ab3" d="M31 64l96-25q6-1 7 5v7q0 4-4 5L34 81q-6 1-7-5v-7q0-4 4-5z"/><path fill="#cf6690" d="M100 46l27-7q6-1 7 5v7q0 4-4 5l-30 8z"/>',
 # 6 a boat that came to rest in the tree
 '<path fill="#8a5372" d="M77 12h6v44h-6z"/><path fill="%s" d="M87 17c17 6 27 18 29 32H87z"/><path fill="%s" d="M73 21c-12 6-18 16-20 28h20z"/><path fill="%s" d="M54 88V62h54v26z"/><path fill="%s" d="M92 88V62h16v26z"/><path fill="#d8662b" d="M48 53h66a4 4 0 0 1 4 4v6H44v-6a4 4 0 0 1 4-4z"/>' % (W, S, W, S) + win('M61 69h11v12H61zM77 69h11v12H77z') +
 '<path fill="#ff8f4a" d="M18 86h124c-1 20-13 32-31 32H49c-18 0-30-12-31-32z"/><path fill="#d8662b" d="M104 86h38c-1 20-13 32-31 32H88c10-6 15-18 16-32z"/>' + win(circ(50, 101, 5) + circ(70, 101, 5) + circ(90, 101, 5))]
ROOM = ['<circle cx="60" cy="54" r="50" fill="#9a6a4f"/><circle class="r" cx="60" cy="54" r="42"/><path fill="#9a6a4f" d="M22 72h76a42 42 0 0 1-6 9H28a42 42 0 0 1-6-9z"/>',]
ROOMS = [ROOM[0] + '<path fill="#f0b545" d="M40 72V52h9v20z"/><path fill="#5bb4e5" d="M51 72V46h8v26z"/><path fill="#ef6f5b" d="M61 72V56h9v16z"/><path fill="#f6ead2" d="M76 72a9 9 0 0 1 9-9v9z"/>',
         ROOM[0] + '<path fill="#8a5372" d="M58 72h4v-9h-4z"/><ellipse cx="60" cy="48" rx="20" ry="16" fill="#5bb4e5"/><path fill="#5fd0a5" d="M47 42c6-6 14-5 15 0s-8 4-9 8-9-3-6-8zM64 52c5-3 12-1 11 3s-8 6-11 4-3-5 0-7z"/><path fill="none" stroke="#f0b545" stroke-width="3" d="M37 54c12 7 34 7 46-5"/>']

# ---------- into index.html ----------
PIC = '<svg viewBox="0 0 964 860" role="img" aria-label="A tree on a small island in the sky">' + art['halo'] + art['isle'] + art['leaves'] + '<g class="g">' + art['roots'] + art['wood'] + art['light'] + '</g></svg>'
def js(x): assert "'" not in x and '\\' not in x; return "'" + x + "'"
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'index.html'); s = open(p, encoding='utf-8', newline='').read()
for a, b in ((r"  var TREE_PIC = '.*?';", '  var TREE_PIC = ' + js(PIC) + ';'), (r"  var TREE_HUT = \[.*?\];", '  var TREE_HUT = [\n    ' + ',\n    '.join(map(js, HUTS)) + '];'),
             (r"  var TREE_ROOM = \[.*?\];", '  var TREE_ROOM = [\n    ' + ',\n    '.join(map(js, ROOMS)) + '];'), (r"  var TREE_DECK = '.*?'", '  var TREE_DECK = ' + js(DECK))):
    s, n = re.subn(a, lambda m: b, s, count=1, flags=re.S); assert n == 1, a
open(p, 'w', encoding='utf-8', newline='').write(s)

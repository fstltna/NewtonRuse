"""Plays NewtonRuse in the simulated Newton.

    python3 tests/test_game.py [-p] [folder for pictures]

-p tests NewtonRuse.pkg instead of the source."""
import sys, textwrap
import newton
from newton import *
if '-p' in sys.argv: sys.argv.remove('-p'); newton.PKG = os.path.join(HERE, '..', 'NewtonRuse.pkg')
PICS = sys.argv[1] if len(sys.argv) > 1 else None
COUNTS = [0, 2, 5, 2, 3, 3, 2, 1, 1, 4, 1]; FOUNTAINS, SPOTS = (38, 42), (36, 40, 44)
def ok(n): e = getattr(n.ip, 'errors', []); assert not e, e
def send(n, m, *a): return n.ip.send(n.base, m, list(a))
def G(n, k): return n.v('g').get(sym(k))
def phase(n): return str(n.v('gPhase'))
def text(n, k): return n.v('views')[sym(k)][sym('text')]
def shot(n, f):
    if PICS: n.shot('%s/%s.png' % (PICS, f))
def tap(n, sq):
    c, r = sq % 9, 8 - sq // 9
    if n.v('gTurned') == 1: c, r = 8 - c, 8 - r
    s = send(n, 'Layout')[sym('cell')]; n.touch('board', 2 + c * s + s // 2 - 2, 2 + r * s + s // 2 - 2); ok(n)
def wait(n, limit=60000):
    t = n.now
    while phase(n) == 'think': n.run(5); assert n.now - t < limit
    ok(n)
def sound_state(n):
    """nothing impossible on the floor"""
    o, p, k = G(n, 'occ'), G(n, 'pos'), G(n, 'kind')
    assert [q for q in range(81) if o[q] == -2] == list(FOUNTAINS)
    for i in range(48): assert p[i] < 0 or o[p[i]] == i
    assert sum(x >= 0 for x in o) == sum(x >= 0 for x in p)
    for h in (0, 1): assert [sum(k[i] == q for i in range(h * 24, h * 24 + 24)) for q in range(11)] == COUNTS
def drawn(n):
    """the pictures that the floor shows: (house, mask) of each figure, from what is really copied to the screen"""
    pics = {id(p): i for i, p in enumerate(n.v('kNrPics') if newton.PKG else n.ip.g['knrpics'])}; got = []
    was = n.view[sym('copybits')]; n.view[sym('copybits')] = lambda v, p, x, y, m: got.append(pics[id(p)])
    b = n.v('views')[sym('board')]; n.ip.send(b, 'viewDrawScript', []); n.view[sym('copybits')] = was
    return sorted(divmod(i % 22, 11) for i in got)
def secrets(n):
    """each figure is shown with its mask off only to those who may know"""
    v, pan = n.v('gViewer'), n.v('gPanel'); want = []
    for i in range(48):
        if G(n, 'pos')[i] < 0: continue
        h = i // 24; known = v == 3 or G(n, 'shown')[i] or v == h or (v == 1 - h and G(n, 'peeked')[i]); want.append((h, G(n, 'kind')[i] if known else 0))
    if pan: want += [divmod(p, 11) for p in pan[sym('pics')]]
    assert drawn(n) == sorted(want)

# --- the rules, against a second opinion
def outcome(a, d, la, ld):
    if d == 10: return 2
    if d == 9: return 2 if a == 2 else 1
    if a == 1 and d in (7, 8): return 2
    if d == 1 and a in (7, 8): return 0
    x = a + la - d - ld; return 2 if x > 0 else 0 if x < 0 else 1
def legal(occ, kind, known, house):
    out = set()
    for f, i in enumerate(occ):
        if i < 0 or i // 24 != house or kind[i] > 8: continue
        x, y = f % 9, f // 9; at = lambda a, b: a + b * 9 if 0 <= a < 9 and 0 <= b < 9 else None
        for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            t = at(x + dx, y + dy)
            if t is None: continue
            free = lambda q: occ[q] == -1; foe = lambda q: occ[q] >= 0 and occ[q] // 24 != house
            if free(t) or foe(t): out.add(f * 200 + t * 2)
            if foe(t) and kind[i] == 3 and not known(occ[t]): out.add(f * 200 + t * 2 + 1)
            u = at(x + 2 * dx, y + 2 * dy)
            if kind[i] == 2 and not free(t) and u is not None and (free(u) or foe(u)): out.add(f * 200 + u * 2)
    return out
n = Newton(seed=1); ok(n)
for a in range(1, 9):
    for d in range(1, 11):
        for la in (0, 1):
            for ld in (0, 1): assert send(n, 'Outcome', a, d, la, ld) == outcome(a, d, la, ld), (a, d, la, ld)
ends = {}
for q in range(40):
    send(n, 'ClearFloor'); send(n, 'PlaceRandom', 0); send(n, 'PlaceRandom', 1); sound_state(n); g = n.v('g'); g[sym('stage')] = 'play'
    assert sum(1 for x in G(n, 'occ')[:27] if x >= 0) == 24; quiet = 0
    while G(n, 'winner') is None:
        s = G(n, 'side'); kn = lambda i: G(n, 'shown')[i] or G(n, 'peeked')[i]
        L = list(send(n, 'ListLegal', s)); assert len(L) == len(set(L)) and set(L) == legal(G(n, 'occ'), G(n, 'kind'), kn, s)
        duels = [m for m in L if G(n, 'occ')[m % 200 // 2] >= 0]
        m = n.rng.choice(duels if duels and q % 4 else L); f, t = m // 200, m % 200 // 2; i, j = G(n, 'occ')[f], G(n, 'occ')[t]
        if m % 2: send(n, 'ApplyPeek', f, t); assert kn(i) and kn(j) and G(n, 'pos')[i] == f
        else:
            r = send(n, 'ApplyMove', f, t); quiet = quiet + 1 if j < 0 else 0
            if j >= 0:
                k = G(n, 'kind'); assert r == outcome(k[i], k[j], f in SPOTS, t in SPOTS); p = G(n, 'pos')
                assert (p[i], p[j]) == {2: (t, -1), 1: (-1, -1), 0: (-1, t)}[r] and G(n, 'shown')[i] and G(n, 'shown')[j]
            else: assert G(n, 'pos')[i] == t and (abs(f - t) in (1, 9) or G(n, 'shown')[i])
        if m % 2: quiet += 1
        sound_state(n)
    why = 'box' if G(n, 'pos')[23] < 0 or G(n, 'pos')[47] < 0 else 'quiet' if quiet >= 100 else 'nobody'; ends[why] = ends.get(why, 0) + 1
ok(n); print('random games end by', ends); assert set(ends) >= {'box'}

# --- the endings that random games seldom reach
def setup(n, figs, side=0, mode=0):
    """figs: {square: figure number}"""
    send(n, 'ClearFloor'); g = n.v('g'); g[sym('stage')] = 'play'; g[sym('side')] = side; g[sym('mode')] = mode
    for q, i in figs.items(): g[sym('occ')][q] = i; g[sym('pos')][i] = q
    n.base[sym('gMsg')] = ''; send(n, 'Resume'); ok(n)
FOX, HARE, OWL, RAM, WOLF, STAG, BEAR, LION, TRAP, BOX = 0, 2, 7, 9, 12, 15, 17, 18, 19, 23
def play(n, f, t): tap(n, f); tap(n, t)
setup(n, {0: BOX, 10: WOLF, 80: 24 + BOX, 19: 24 + HARE}); play(n, 10, 19); assert phase(n) == 'over' and G(n, 'winner') == 0 and 'The Newton has nobody left' in text(n, 'message') and text(n, 'status') == 'You win!'
setup(n, {0: BOX, 10: WOLF, 80: 24 + BOX, 19: 24 + WOLF}); play(n, 10, 19); assert G(n, 'winner') == 2 and 'both leave' in text(n, 'message')
setup(n, {0: BOX, 10: RAM, 80: 24 + BOX, 19: 24 + WOLF}); play(n, 10, 19); assert G(n, 'winner') == 1 and text(n, 'status') == 'The Newton wins' and 'You have nobody left who can walk' in text(n, 'message')
setup(n, {0: BOX, 9: TRAP, 1: TRAP + 1, 60: 24 + LION, 80: 24 + BOX, 2: LION, 11: TRAP + 2, 3: TRAP + 3}, 1, 1); assert phase(n) == 'pass'; tap(n, 40); play(n, 60, 61)
assert G(n, 'winner') == 1 and 'nobody left who can move' in text(n, 'message')
setup(n, {0: BOX, 10: RAM, 80: 24 + BOX, 60: 24 + LION}); n.v('g')[sym('quiet')] = 99; play(n, 10, 19); assert G(n, 'winner') == 2 and 'hundred' in text(n, 'message')
setup(n, {0: BOX, 71: RAM, 80: 24 + BOX, 60: 24 + LION}); play(n, 71, 80); assert G(n, 'winner') == 0 and 'finds the music box' in text(n, 'message'); secrets(n)
# a spotlight, the Fox, a leap, a trapdoor
setup(n, {0: BOX, 1: LION, 31: WOLF, 80: 24 + BOX, 40: 24 + WOLF, 60: 24 + LION}); play(n, 31, 40); assert phase(n) == 'duel' and 'loses to your' not in text(n, 'message') and '(5+1)' in text(n, 'message') and G(n, 'pos')[WOLF] == -1
setup(n, {0: BOX, 60: FOX, 80: 24 + BOX, 61: 24 + LION, 70: 24 + RAM}); play(n, 60, 61); assert 'outwits' in text(n, 'message')
setup(n, {0: BOX, 37: HARE, 80: 24 + BOX, 60: 24 + LION}); play(n, 37, 39); assert G(n, 'pos')[HARE] == 39 and G(n, 'shown')[HARE]
setup(n, {0: BOX, 10: HARE, 11: LION, 80: 24 + BOX, 19: 24 + TRAP, 12: 24 + TRAP + 1, 60: 24 + LION}); play(n, 10, 12); assert 'shuts' in text(n, 'message'); n.click('Go on'); wait(n)
if phase(n) == 'duel': n.click('Go on')
setup(n, {0: BOX, 11: LION, 5: FOX, 80: 24 + BOX, 12: 24 + TRAP, 60: 24 + LION}); play(n, 11, 12); assert 'falls' in text(n, 'message') and phase(n) == 'duel'; secrets(n); shot(n, 'trap')
# an Owl: peek or duel
setup(n, {0: BOX, 1: LION, 31: OWL, 80: 24 + BOX, 32: 24 + STAG, 60: 24 + LION}); play(n, 31, 32); assert phase(n) == 'choice'; secrets(n); shot(n, 'choice'); n.click('Peek'); secrets(n); shot(n, 'peek')
assert phase(n) == 'peek' and 'Stag (6)' in text(n, 'message') and G(n, 'pos')[OWL] == 31 and G(n, 'shown')[OWL]; n.click('Go on'); wait(n); secrets(n)
setup(n, {0: BOX, 1: LION, 31: OWL, 80: 24 + BOX, 32: 24 + STAG, 60: 24 + LION}); play(n, 31, 32); tap(n, 31); assert phase(n) == 'play'; play(n, 31, 32) if not n.v('gSel') else tap(n, 32); n.click('Duel'); assert phase(n) == 'duel' and G(n, 'pos')[OWL] == -1
# it finds a win and a danger that it can see
for q in range(6):
    n.click('New'); n.pick('Medium'); setup(n, {0: BOX, 80: 24 + BOX, 9: 24 + HARE, 30: LION, 40: 24 + LION}, 1); n.v('g')[sym('level')] = 1; n.v('g')[sym('shown')][BOX] = True; send(n, 'Resume'); wait(n); assert G(n, 'winner') == 1
# the Newton doesn't cheat: other masks on the strangers, the same move
for q in range(12):
    n.click('New'); n.pick('Medium'); send(n, 'Ready'); wait(n); g = n.v('g'); g[sym('side')] = 1
    if phase(n) == 'duel': continue
    hidden = [i for i in range(24) if G(n, 'pos')[i] >= 0 and not G(n, 'shown')[i] and not G(n, 'peeked')[i]]; got = []; k0 = G(n, 'kind')[:]
    for z in range(3):
        if z: ks = [k0[i] for i in hidden]; n.rng.shuffle(ks); [G(n, 'kind').__setitem__(i, k) for i, k in zip(hidden, ks)]
        n.rng.seed(q); n.ip.steps = 0; n.rate = 10 ** 12; send(n, 'StartThinking', 1, True); wait(n); got.append(n.v('gHint'))
    n.rate = 400000; assert len(set(got)) == 1, got
print('rules, endings and honesty checked')

# --- lining up, and the lineup remembered
n = Newton(seed=5); assert phase(n) == 'arrange'; secrets(n); shot(n, 'arrange')
a, b = G(n, 'occ')[3], G(n, 'occ')[20]; play(n, 3, 20); assert G(n, 'occ')[20] == a and G(n, 'occ')[3] == b; sound_state(n)
tap(n, 40); assert n.v('gSel') is None; tap(n, 60); assert n.v('gSel') is None; tap(n, 3); tap(n, 3); assert n.v('gSel') is None and G(n, 'occ')[3] == b
n.click('Shuffle'); sound_state(n); tap(n, 0); tap(n, 26); line = list(send(n, 'LineupOf', 0)); n.click('Start'); assert phase(n) == 'play'
n.click('New'); assert n.popup[0] == ['Easy', 'Medium', 'Hard', 'Two players']; n.pick('Hard'); assert list(send(n, 'LineupOf', 0)) == line and G(n, 'level') == 2

# --- whole games with the pen, following the hints
def robot(n, two):
    turns = 0; seen = set()
    while phase(n) != 'over':
        p = phase(n); seen.add(p); turns += 1; assert turns < 5000
        if turns % 7 == 0 or p in ('pass', 'duel', 'peek'): secrets(n)
        if p == 'pass': assert not any(v for v in (n.v('gSel'), n.v('gHint'), n.v('gMarks'))); assert n.v('gViewer') == 2; tap(n, 40) if turns % 2 else n.click('Go on')
        elif p == 'arrange': n.click('Ready' if two else 'Start')
        elif p == 'think': tap(n, n.rng.randrange(81)); wait(n)
        elif p in ('duel', 'peek'):
            if turns % 3 == 0 and p == 'duel': tk = n.v('gToken'); n.run(4000); assert n.v('gToken') != tk
            else: n.click('Go on')
        elif p == 'choice': n.click(n.rng.choice(['Peek', 'Duel']))
        elif p == 'play':
            assert two or G(n, 'side') == 0
            if turns % 5 == 0: n.click('Hint'); wait(n); m = n.v('gHint')
            else:
                L = list(send(n, 'ListLegal', G(n, 'side'))); d = [m for m in L if G(n, 'occ')[m % 200 // 2] >= 0]; m = n.rng.choice(d or L)
            assert m in send(n, 'ListLegal', G(n, 'side')); tap(n, m // 200); assert n.v('gSel') == m // 200; tap(n, m % 200 // 2); assert phase(n) != 'play' or two or G(n, 'winner') is not None
        ok(n); sound_state(n)
    secrets(n); return seen
n = Newton(seed=6); n.rate = 2000000; sc = [0, 0]
for q in range(3):
    n.click('New'); n.pick('Easy'); assert G(n, 'side') == q % 2; seen = robot(n, False)
    assert {'think', 'duel'} <= seen and sum(n.v('gScore')) == q + 1 and 'Tap New' in text(n, 'message')
    if q == 0: shot(n, 'over')
n.click('New'); n.pick('Two'); seen = robot(n, True); assert {'pass', 'duel', 'arrange'} <= seen and sum(n.v('gScore')) == 3
print('whole games played; score', list(n.v('gScore')))

# --- the clock: a slow Newton takes hardly longer; leaving in the middle
for rate in (100000, 400000, 3000000):
    n = Newton(seed=8); n.rate = rate; n.click('New'); n.pick('Medium'); n.click('Start'); n.click('Hint'); t = n.ip.fn['ticks']()
    longest = 0
    while phase(n) == 'think': a = n.ip.fn['ticks'](); n.run(5); longest = max(longest, n.ip.fn['ticks']() - a)
    print('at %d codes a second: a hint in %.1f s, bursts up to %.2f s' % (rate, (n.ip.fn['ticks']() - t) / 60, longest / 60))
n.click('Hint'); n.run(200); n.click('New'); n.pick('Easy'); n.run(20000); assert phase(n) == 'arrange'; ok(n)
n.click('Start'); n.click('Hint'); wait(n); m = n.v('gHint'); tap(n, m // 200); tap(n, m % 200 // 2); assert phase(n) == 'think'; n.run(100); g = {k: (list(v) if isinstance(v, Arr) else v) for k, v in n.v('g').items()}; p = n.prefs; n.close(n.base); n.run(20000); ok(n)
n = Newton(seed=9, prefs=p); assert {k: (list(v) if isinstance(v, Arr) else v) for k, v in n.v('g').items()} == g and phase(n) == 'think'; wait(n); assert G(n, 'side') == 0 or phase(n) == 'duel'
# closing in a game of two shows nothing when it opens again
n = Newton(seed=10); n.click('New'); n.pick('Two'); n.click('Ready'); tap(n, 40); n.click('Ready'); assert phase(n) == 'pass'; tap(n, 40); assert n.v('gViewer') == 0; shot(n, 'two'); p = n.prefs; n.close(n.base)
n = Newton(seed=10, prefs=p); assert phase(n) == 'pass' and n.v('gViewer') == 2; secrets(n)

# --- reading about things, help, about, prefs
n = Newton(seed=11); n.click('Start')
for i in range(10): n.touch('tray', i * 30 + 10, 8); assert text(n, 'message').startswith(['Fox', 'Hare', 'Owl', 'Ram', 'Wolf', 'Stag', 'Bear', 'Lion', 'Trapdoor', 'Music box'][i]), text(n, 'message')
for q, t in ((36, 'spotlight'), (38, 'fountain'), (next(q for q in range(54, 81) if G(n, 'occ')[q] >= 0), 'never moved')): tap(n, q); assert t in text(n, 'message')
info = next(k for k in n.base[sym('kids')] if n.ip.lookup(k, sym('DoInfoHelp'), False)[1])
n.ip.send(info, 'DoInfoHelp', []); shot(n, 'help'); pages = 0
while n.v('gTextSlip'):
    t = n.v('gPageView')[sym('text')].replace('\r', '\n'); pages += 1; lines = sum(max(1, len(textwrap.wrap(l, 50))) for l in t.split('\n')); assert lines <= 15, (lines, t)
    n.click('Next' if pages < 3 else 'OK', n.v('gTextSlip'))
assert pages == 3; n.ip.send(info, 'DoInfoAbout', []); assert '1.0.0' in n.v('gPageView')[sym('text')]; n.click('OK', n.v('gTextSlip'))
n.ip.send(info, 'DoInfoPrefs', []); n.v('gSoundBox')[sym('viewValue')] = None; n.click('OK', n.v('gPrefsSlip')); c = n.sounds; n.click('New'); n.pick('Easy'); n.click('Shuffle'); assert n.sounds == c and n.v('gSoundOff'); ok(n)

# --- nothing overlaps on any screen
for w, h in ((320, 434), (320, 480), (290, 480), (480, 274), (434, 320), (480, 290)):
    n = Newton(w, h, seed=5); L = send(n, 'Layout'); bt = list(L[sym('btns')]); q = [[b[sym(k)] for k in ('left', 'top', 'right', 'bottom')] for b in bt + [L[sym(k)] for k in ('status', 'board', 'tray', 'message')]]
    q += [[L[sym('infoLeft')], L[sym('bottomTop')], L[sym('infoLeft')] + 18, L[sym('bottomTop')] + 16], [w - 22, h - 24, w - 6, h - 6]]
    if w == 290: continue                                       # narrower than any MessagePad 2x00 screen
    for i, a in enumerate(q):
        assert a[0] >= 2 and a[1] >= 2 and a[2] <= w - 2 and a[3] <= h - 2 and a[2] - a[0] >= 16 and a[3] - a[1] >= 13, (w, h, a)
        for b in q[:i]: assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], (w, h, a, b)
    n.click('Start'); tap(n, next(i for i in range(18, 27) if G(n, 'occ')[i] >= 0 and G(n, 'kind')[G(n, 'occ')[i]] < 9)); shot(n, 'size%dx%d' % (w, h)); ok(n)
print('all good')

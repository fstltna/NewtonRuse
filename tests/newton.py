"""A stand-in Newton: views, drawing, popups and timers, for tests."""
import os, sys, random
sys.path.insert(0, os.path.dirname(__file__))
from nscript import *
from pkgrun import Package, VM
PKG = None          # set to a .pkg file to test that instead of the source
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))

def F(**k):
    f = Frame()
    for a, b in k.items(): f[sym(a)] = b
    return f
def A(*x): return Arr(x)
def b2(x): return True if x else None

def ip_steps(s): return getattr(s.ip, 'steps', 0)

class Newton:
    def __init__(s, w=320, h=434, src='NewtonRuse.ns', seed=1, prefs=None):
        s.w, s.h = w, h; s.rng = random.Random(seed)
        s.ip = ip = VM() if PKG else Interp(); s.now = 0; s.timers = []; s.seq = 0
        s.alerts, s.confirms, s.popup, s.sent, s.slips, s.sounds = [], [], None, [], [], 0
        s.spec = None; s.prefs = prefs if prefs is not None else F(); s.dns = True
        g = ip.g
        for i, n in enumerate(['vfBlack', 'vfWhite', 'vfGray', 'vfLtGray']): g[n.lower()] = n
        for n in ('vVisible vClickable vApplication vfNone vfFillWhite vfFrameBlack vjCenterH vjCenterV vjLeftH '
                  'vjParentCenterH vjParentCenterV vjParentRightH vjParentBottomV vReadOnly oneLineOnly clView kNotifyAlert '
                  'ROM_fontSystem9 ROM_fontSystem10Bold ROM_DefRotateFunc opSetRequired firstX firstY').split(): g[n.lower()] = 1
        for i in range(16): g['krgb_gray%d' % i] = 0x10000000 | (255 - 17 * i) * 0x10101
        g['vfnone'] = 'vfNone'; g['krgb_white'], g['krgb_black'] = 0x10ffffff, 0x10000000
        g['unicodelf'], g['unicodecr'] = Char('\n'), Char('\r')
        g['kappsymbol'] = sym('NewtonRuse:fstltna')
        sv = lambda self: None
        s.opening = False; s.dirtied = []
        def quiet(f):
            def g(*a):
                assert not s.opening, 'view changed while the app was opening'
                return f(*a)
            return g
        view = F(viewsetupformscript=sv, viewsetupdonescript=sv, viewquitscript=sv, dirty=quiet(lambda v: s.dirtied.append(v)),
                 show=quiet(lambda v: v.__setitem__(sym('hidden'), None)), hide=quiet(lambda v: v.__setitem__(sym('hidden'), True)),
                 globalbox=s.gbox, localbox=s.lbox, open=s.open, close=s.close, drawshape=s.draw, copybits=s.copybits)
        s.view = view
        for n in ('protoStaticText protoTextButton protoCloseBox protoInfoButton protoFloatNGo protoCheckBox '
                  'protoLabelInputLine').split():
            p = F(); p[P] = view; g[n.lower()] = p
        g['protoinfobutton'][sym('viewbounds')] = F(left=0, top=0, right=18, bottom=16)
        g['protobasicendpoint'] = F(instantiate=lambda *a: None, bind=lambda *a: None, connect=s.connect,
            setinputspec=s.setspec, output=s.output, cancel=lambda *a: None, disconnect=lambda *a: None,
            unbind=lambda *a: None, dispose=lambda *a: None)
        fn = ip.fn
        def sub(x, a, n):
            if a < 0 or n < 0 or a + n > len(x): raise NSError('SubStr out of range')
            return x[a:a + n]
        def strpos(x, y, a):
            i = x.lower().find(y.lower(), a); return i if i >= 0 else None
        def rm(a, i, n):
            if a.ro: raise NSError('read-only array')
            del a[i:i + n]
        def setlen(a, n): del a[n:]; a.extend([None] * (n - len(a))); return a
        def clone(x):
            if isinstance(x, Frame): return Frame(x)
            return Arr(x) if isinstance(x, Arr) else bytearray(x) if isinstance(x, (bytes, bytearray)) else x
        def deep(x):
            if isinstance(x, Frame): return Frame((k, deep(v)) for k, v in x.items())
            return Arr(map(deep, x)) if isinstance(x, Arr) else bytearray(x) if isinstance(x, (bytes, bytearray)) else x
        def add(a, v):
            if a.ro: raise NSError('read-only array')
            a.append(v); return v
        def sort(a, t, key):
            a.sort(key=(lambda x: x[key]) if key else None, reverse=t == '|>|'[1]); return a
        def mk(n, v=None): a = Arr([v] * n); return a
        fn.update(array=mk, length=len, strlen=len, substr=sub, strpos=strpos, addarrayslot=add, arrayremovecount=rm,
            setlength=setlen, clone=clone, deepclone=deep, sort=sort, min=min, max=max, ord=ord,
            strequal=lambda a, b: b2(a.lower() == b.lower()), beginswith=lambda a, b: b2(a.lower().startswith(b.lower())),
            isframe=lambda x: b2(isinstance(x, Frame)), currentexception=lambda: None,
            relbounds=lambda l, t, w, h: F(left=l, top=t, right=l + w, bottom=t + h),
            getappparams=lambda: F(appareaLeft=0, appareaTop=0, appareaWidth=s.w, appareaHeight=s.h),
            makebinaryfromhex=lambda h, c: bytes.fromhex(h), playsound=s.sound,
            getappprefs=lambda sy, d: s.prefs, entrychangexmit=lambda *a: None,
            getroot=lambda: F(notify=lambda me, k, t, m: s.alerts.append(m)),
            buildcontext=s.build, setvalue=lambda v, k, x: s.setvalue(v, k, x), visible=lambda v: b2(not v.get(sym('hidden'))),
            dopopup=s.dopopup, adddelayedsend=s.delay, asyncconfirm=lambda t, b, f: s.confirms.append((t, b, f)),
            abs=abs, random=lambda a, b: s.rng.randint(a, b), setrandomseed=lambda n: None, ticks=s.ticks,
            globalfnexists=lambda n: b2(n in ('inetgrablink',)),
            inetgrablink=lambda l, c, m: s.ip.send(c, m, [7, F(linkstatus=sym('connected')), None]),
            inetreleaselink=lambda *a: None,
            dnsgetaddressfromname=lambda h, c, m: s.ip.send(c, m, [A(F(resultipaddress=A(1, 2, 3, 4))) if s.dns else None, None if s.dns else -1]),
            makerect=lambda *a: ('rect', a), makeoval=lambda *a: ('oval', a), makeline=lambda *a: ('line', a),
            makeroundrect=lambda *a: ('rrect', a), makepolygon=lambda p: ('poly', list(p)))
        def ext(b, i):
            if type(i) is not int or not 0 <= i < len(b): raise NSError('ExtractByte %r of %d' % (i, len(b)))
            return b[i]
        def stuff(b, i, v):
            if type(b) is not bytearray: raise NSError('writing to a read-only binary')
            if type(i) is not int or not 0 <= i < len(b) or type(v) is not int or not -128 <= v <= 255: raise NSError('StuffByte %r %r' % (i, v))
            b[i] = v & 255
        fn['extractbyte'] = ext; fn['stuffbyte'] = stuff; fn['band'] = lambda a, b: a & b; fn['bor'] = lambda a, b: a | b
        fn['getpoint'] = lambda w, u: u[w]; fn['vfpen'] = lambda n: n
        fn['mod'] = lambda a, b: a - b * (abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1))
        s.base = F()
        if PKG:
            ip.protos = g; s.pkg = Package(PKG, g); part = s.pkg.part
            assert part[sym('app')] == g['kappsymbol'] and s.pkg.name == 'NewtonRuse:fstltna'
            s.base.update(part[sym('theForm')]); g = ip.g = {}         # nothing from build time may be needed
            ip.g.update(firstx=0, firsty=1)
        else:
            ip.run(open(os.path.join(HERE, '..', src)).read())
            for k, v in g['knrbase'].items(): s.base[k] = v          # what the afterScript does
        s.base[P] = view
        s.opening = True; s.open(s.base); s.opening = False
        s.run(60); assert s.base in s.dirtied, 'the app never drew itself in full'
    # --- views
    def make(s, t, parent):
        v = F(); v[P] = t; v[PA] = parent; return v
    def build(s, t): return s.make(t, None)
    def open(s, v):
        ip = s.ip
        ip.send(v, 'viewSetupFormScript', []); s.placed(v)
        kids = []
        for t in ip.get(v, sym('stepChildren')) or []:
            k = s.make(t, v); kids.append(k)
            _, pr = ip.lookup(k, sym('label'), False)
            if pr: k[sym('entryLine')] = F(text='')
            ip.send(k, 'viewSetupFormScript', []); s.placed(k); ip.send(k, 'viewSetupDoneScript', [])
        v[sym('kids')] = kids; v[sym('isopen')] = True
        if v is not s.base: s.slips.append(v)
        ip.send(v, 'viewSetupDoneScript', [])
    def placed(s, v):
        """as Newton OS insists"""
        b = s.ip.get(v, sym('viewBounds'))
        if not isinstance(b, Frame) or any(type(b.get(sym(q))) is not int for q in ('left', 'top', 'right', 'bottom')): raise NSError('View missing viewBounds.')
    def close(s, v):
        s.ip.send(v, 'viewQuitScript', [])
        v[sym('isopen')] = None
        if v in s.slips: s.slips.remove(v)
    def bounds(s, v): return s.ip.get(v, sym('viewBounds'))
    def gbox(s, v):
        b = s.bounds(v); f = lambda k: b[sym(k)]
        return F(left=f('left'), top=f('top'), right=f('right'), bottom=f('bottom'))
    def lbox(s, v):
        b = s.gbox(v); return F(left=0, top=0, right=b[sym('right')] - b[sym('left')], bottom=b[sym('bottom')] - b[sym('top')])
    def setvalue(s, v, k, x):
        assert not s.opening, 'view changed while the app was opening'
        s.ip.put(v, sym(k), x)
    def sound(s, x): s.sounds += 1
    def dopopup(s, items, l, t, ctx): s.popup = (list(items), ctx)
    # --- timers and network
    rate = 400000           # byte codes a second; the clock moves on with the work done
    def ticks(s): return (s.now * 60 // 1000 + ip_steps(s) * 60 // s.rate) + 5
    def delay(s, ctx, m, args, ms):
        s.seq += 1; s.timers.append((s.now + ms, s.seq, ctx, m, args))
    def run(s, ms):
        end = s.now + ms
        while s.timers and min(s.timers)[0] <= end:
            t = min(s.timers); s.timers.remove(t); s.now = t[0]; s.ip.send(t[2], t[3], list(t[4]))
        s.now = end
    def connect(s, ep, opts, x): s.addr = opts[0][sym('data')][sym('arglist')]
    def setspec(s, ep, spec): s.spec = spec; s.buf = ''
    def output(s, ep, text, o, cb):
        s.sent.append(text); assert text.endswith('\r\n'), text
        s.delay(F(go=lambda me: s.ip.send(cb, 'completionScript', [ep, None, None])), sym('go'), [], 5)
    def feed(s, data):
        s.buf += data
        while '\n' in s.buf:
            l, s.buf = s.buf.split('\n', 1)
            s.ip.send(s.spec, 'inputScript', [None, l.replace('\r', '') + '\n', None, None])
    def line(s, *ls):
        for l in ls: s.feed(l + '\r\n')
    # --- the user
    def v(s, n): return s.base.get(sym(n))
    def status(s): return s.v('statusView')[sym('text')]
    def kid(s, view, text):
        for k in view[sym('kids')]:
            if s.ip.get(k, sym('text')) == text and not k.get(sym('hidden')): return k
        raise AssertionError('no button %r; have %r' % (text, s.buttons()))
    def buttons(s): return [s.ip.get(k, sym('text')) for k in s.base[sym('kids')]
        if not k.get(sym('hidden')) and s.ip.lookup(k, sym('buttonClickScript'), False)[1] and s.ip.get(k, sym('text'))]
    def click(s, text, view=None): s.ip.send(s.kid(view or s.base, text), 'buttonClickScript', [])
    def field(s, slip, label, val):
        for k in slip[sym('kids')]:
            if s.ip.get(k, sym('label')) == label: k[sym('entryLine')][sym('text')] = val; return
        raise AssertionError(label)
    def pick(s, text):
        items, ctx = s.popup; s.popup = None
        s.ip.send(ctx, 'pickActionScript', [next(i for i, x in enumerate(items) if x.startswith(text))])
    def answer(s, val):
        t, b, f = s.confirms.pop(0); s.ip.call(f, [sym(val)]); return t
    def touch(s, key, x, y):
        g = s.gbox(s.base[sym('views')][sym(key)])
        s.ip.g['firstx'], s.ip.g['firsty'] = 0, 1
        s.ip.fn['getpoint'] = lambda w, u: u[w]
        s.ip.send(s.base[sym('views')][sym(key)], 'viewClickScript', [(g[sym('left')] + 2 + x, g[sym('top')] + 2 + y)])
    def tap(s, x, y):
        """taps the board on map cell x, y"""
        cx, cy = s.ip.send(s.base, 'CamX', []), s.ip.send(s.base, 'CamY', []); assert 0 <= x - cx < 15 and 0 <= y - cy < 13
        s.touch('board', (x - cx) * 20 + 10, (y - cy) * 20 + 10)
    def row(s, i):
        """taps row i of the list window"""
        k = next(k for k in s.slips[-1][sym('kids')] if s.ip.lookup(k, sym('viewClickScript'), False)[1])
        s.ip.fn['getpoint'] = lambda w, u: u[w]; s.ip.g['firstx'], s.ip.g['firsty'] = 0, 1
        s.ip.send(k, 'viewClickScript', [(50, s.gbox(k)[sym('top')] + i * 27 + 9)])
    # --- pictures
    def copybits(s, v, p, x, y, mode):
        assert type(x) is int and type(y) is int and mode in (0, 1, 3); s.blits = getattr(s, 'blits', 0) + 1
        cd = p.get(sym('colorData')); B = p[sym('bounds')]; W, H = B[sym('right')], B[sym('bottom')]
        raw = cd[sym('cbits')] if cd else p[sym('bits')]; bpp = cd[sym('bitdepth')] if cd else 1
        rb = raw[4] << 8 | raw[5]; assert (raw[12] << 8 | raw[13], raw[14] << 8 | raw[15]) == (H, W) and len(raw) == 16 + rb * H and rb % 4 == 0
        if not hasattr(s, 'cv'): return
        d, (ox, oy) = s.cv; im = s.im.load()
        for j in range(H):
            r = raw[16 + rb * j:]
            for i in range(W):
                k = (r[i // 2] >> (0 if i % 2 else 4) & 15) * 17 if bpp == 4 else (r[i // 8] >> 7 - i % 8 & 1) * 255
                for q in (0, 1):
                    for z in (0, 1):
                        X, Y = (ox + x + i) * 2 + q, (oy + y + j) * 2 + z; o = 255 - im[X, Y]
                        n = k if mode == 0 else o | k if mode == 1 else o & ~k & 255
                        im[X, Y] = 255 - n
    def draw(s, v, shape, style):
        if not hasattr(s, 'cv'): return
        d, (ox, oy) = s.cv; st = lambda k: style.get(sym(k))
        col = {'vfBlack': 0, 'vfWhite': 255, 'vfGray': 150, 'vfLtGray': 205, None: None}
        col.update({'vfNone': None, 0: None, 5: 0, 1: 255, 3: 150, 2: 205})
        tone = lambda c: c & 255 if type(c) is int and c > 0xffff else col[c]
        pen, fill, wd = tone(st('penPattern')), tone(st('fillPattern')), st('penSize')
        s.draws = getattr(s, 'draws', 0) + 1
        for k, a in (shape if isinstance(shape, Arr) else [shape]):
            if any(type(x) is not int for x in a): raise NSError('bad shape %r' % (a,))
            q = [(x + (ox if i % 2 == 0 else oy)) * 2 for i, x in enumerate(a)]
            if k == 'line': d.line(q, fill=pen, width=2 * wd)
            elif k == 'poly': d.polygon(q, fill=fill, outline=pen, width=2)
            else:
                q = q[:2] + [q[2] - 1, q[3] - 1]
                if q[2] < q[0] or q[3] < q[1]: raise NSError('inside-out box %r' % (a,))
                if k == 'oval': d.ellipse(q, fill=fill, outline=pen, width=2 * wd)
                elif k == 'rect': d.rectangle(q, fill=fill, outline=pen, width=2 * wd)
                else: d.rounded_rectangle(q, 8, fill=fill, outline=pen, width=2 * wd)
    def shot(s, path):
        im = Image.new('L', (s.w * 2, s.h * 2), 255); d = ImageDraw.Draw(im); s.im = im
        fnt = lambda n, b='': ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % b, n)
        s.cv = d, (0, 0); s.ip.send(s.base, 'viewDrawScript', [])
        views = s.base[sym('views')]
        for k in s.base[sym('kids')]:
            if k.get(sym('hidden')): continue
            b = s.bounds(k); L, T, R, B = (b[sym(x)] for x in ('left', 'top', 'right', 'bottom'))
            if s.ip.lookup(k, sym('viewDrawScript'), False)[1]:
                s.cv = d, (L, T); s.ip.send(k, 'viewDrawScript', []); continue
            if L < 0: L, R, T, B = L + s.w, R + s.w, T + s.h, B + s.h; t = 'X'
            else: t = s.ip.get(k, sym('text'))
            btn = s.ip.lookup(k, sym('buttonClickScript'), False)[1]
            if t is None: t = 'i'; btn = True
            t = t.replace('\r', '\n')
            if btn:
                d.rounded_rectangle((L * 2, T * 2, R * 2, B * 2), 8, outline=0, width=3)
                d.text((L + R, T + B), t, font=fnt(18, '-Bold'), fill=0, anchor='mm')
            elif k is views[sym('status')]: d.text((L + R, T * 2), t, font=fnt(20, '-Bold'), fill=0, anchor='ma')
            else:
                f = fnt(17)
                import textwrap
                for i, l in enumerate(x for q in t.split('\n') for x in (textwrap.wrap(q, (R - L) * 2 // 10) or [''])): d.text((L * 2, T * 2 + i * 26), l, font=f, fill=0)
        for sl in s.slips:
            b = s.bounds(sl); W, H = b[sym('right')], b[sym('bottom')]; X, Y = (s.w - W) // 2, (s.h - H) // 2
            d.rounded_rectangle((X * 2, Y * 2, (X + W) * 2, (Y + H) * 2), 10, fill=255, outline=0, width=6)
            for k in sl[sym('kids')]:
                if k.get(sym('hidden')): continue
                b = s.bounds(k); L, T, R, B = (b[sym(x)] for x in ('left', 'top', 'right', 'bottom')); L += X; R += X; T += Y; B += Y
                if s.ip.lookup(k, sym('viewDrawScript'), False)[1]: s.cv = d, (L, T); s.ip.send(k, 'viewDrawScript', []); continue
                t = s.ip.get(k, sym('text')).replace('\r', '\n')
                if s.ip.lookup(k, sym('buttonClickScript'), False)[1]:
                    d.rounded_rectangle((L * 2, T * 2, R * 2, B * 2), 8, outline=0, width=3); d.text((L + R, T + B), t, font=fnt(18, '-Bold'), fill=0, anchor='mm')
                else:
                    import textwrap; t = '\n'.join('\n'.join(textwrap.wrap(l, (R - L) * 2 // 10)) for l in t.split('\n'))
                    d.multiline_text((L * 2, T * 2), t, font=fnt(18), fill=0)
        im.save(path)

"""Lists names a package uses that nothing defines.  The compiler lets a call to
a method that doesn't exist pass silently, so look for them here.

    python3 tests/names.py NewtonRuse.pkg [Newton OS symbol list]"""
import sys, re
import newton; newton.PKG = sys.argv[1]
from newton import *
class Loose(Newton):
    def placed(s, v): pass
n = Loose(seed=1); form = n.pkg.part[sym('theform')]
names, sends, calls = set(), {}, {}
def walk(t, seen, path, own):
    if not isinstance(t, (Frame, Arr)) and not hasattr(t, 'f'): return
    if id(t) in seen: return
    seen.add(id(t))
    if hasattr(t, 'f'):
        code, lit, pc, last = t.f[sym('instructions')], t.f[sym('literals')] or [], 0, None
        for q in lit: walk(q, seen, path + '()', own)
        while pc < len(code):
            o = code[pc]; pc += 1; a, b = o >> 3, o & 7
            if b == 7: b = code[pc] << 8 | code[pc + 1]; pc += 2
            if a == 3: last = lit[b]
            if a in (7, 8, 9, 10): sends.setdefault(str(last), []).append((path, own, a))
            if a == 5: calls.setdefault(str(last), path)
        return
    for k, v in (t.items() if isinstance(t, Frame) else enumerate(t)):
        if isinstance(t, Frame): names.add(str(k))
        if k == sym('_proto') and id(v) in map(id, n.ip.protos.values()): continue
        slip = own or (str(k) if str(k).endswith('slip') and t is form else None)
        walk(v, seen, path + '.' + str(k), slip)
for k, v in form.items():                               # separate windows first, so shared parts count as theirs
    if str(k).endswith('slip'): walk(v, set(), str(k), str(k))
walk(form, set(), '', None); view = {str(k) for k in n.view}
bad = {k: v[0][0] for k, v in sends.items() if k not in names and k not in view}
print('methods sent but defined nowhere:', bad)
print('self-sends in separate windows to the main window:', {k: [p for p, o, a in v if o and a == 8] for k, v in sends.items() if any(o and a == 8 for p, o, a in v) and k in form})
print('global functions:', ' '.join(sorted(calls)))
if len(sys.argv) > 2:
    os_ = set(x.lower() for x in re.findall(r'\w+', open(sys.argv[2], errors='replace').read())); print('not known to Newton OS:', [c for c in calls if 'f' + c not in os_ and 'sym' + c not in os_ and c not in os_ and 'rssym' + c not in os_])
slips = [k for k, v in sends.items() if any(o and a == 8 for p, o, a in v) and k in form]
sys.exit(1 if bad or slips else 0)

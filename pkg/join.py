#!/usr/bin/env python3
"""Puts src/ together as NewtonRuse.ns (Unix line ends) and NewtonRuse.f (Mac line ends, for NTK)."""
import os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t = ''.join(open(root + '/src/%s.ns' % f).read().rstrip('\n') + '\n\n' for f in 'views tiles sounds base1 base2'.split())
assert t.isascii() and '\r' not in t and '\t' not in t
open(root + '/NewtonRuse.ns', 'w').write(t); open(root + '/NewtonRuse.f', 'w', newline='').write(t.replace('\n', '\r'))
print('NewtonRuse.ns', len(t), 'bytes')

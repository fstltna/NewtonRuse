"""Writes the sounds as NewtonScript constants (unsigned 8-bit samples).   python3 tools/make_sounds.py > src/sounds.ns"""
import math
RATE = 11013.215; w = 2 * math.pi / RATE
def const(name, v):
    v = bytes(max(0, min(255, int(128 + x))) for x in v); v += b'\x80' * (-len(v) % 4); h = v.hex().upper()
    return ("DefConst('%s, {\n    sndFrameType: 'simpleSound,\n    samples: MakeBinaryFromHex(\n%s, 'samples),\n"
            "    samplingRate: 11013.215,\n    dataType: 1,\n    compressionType: 0\n});\n\n") % (name, '\n'.join('    "%s"' % h[i:i + 96] for i in range(0, len(h), 96)))
def tone(notes, n, amp=90):
    return [amp * min(1, i / 40) * (1 - i / n) ** 1.5 * (math.sin(i * w * f) + .3 * math.sin(i * w * f * 3) * (1 - i / n) ** 4) / 1.2 for f in notes for i in range(n)]
def thud(n, f, amp): return [amp * (1 - i / n) ** 2 * math.sin(i * w * f * (1 - .3 * i / n)) for i in range(n)]
print('// Sounds, made by tools/make_sounds.py\n')
print(const('kNrStepSnd', thud(700, 240, 70)), end='')
print(const('kNrDuelSnd', thud(900, 170, 110) + tone((587.33, 880), 1100)), end='')
print(const('kNrTrapSnd', [100 * (1 - i / 3000) * math.sin(i * w * (420 - 300 * i / 3000)) for i in range(3000)]), end='')
print(const('kNrPeekSnd', tone((880, 1174.66), 900, 70)), end='')
print(const('kNrWinSnd', tone((523.25, 659.26, 783.99, 1046.5), 1500)), end='')
print(const('kNrLoseSnd', tone((392, 329.63, 261.63), 1900)), end='')

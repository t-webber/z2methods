from random import randint

from pynq import Overlay

overlay = Overlay("./HLS_Design.bit")

overlay.addmult_0.register_map.a.a = 3
overlay.addmult_0.register_map.b.b = 7

print(overlay.addmult_0.register_map.c_o.c_o)
print(overlay.addmult_0.register_map.m_o.m_o)

for _ in range(1000):
    a = randint(-109872, 1987298)
    b = randint(-109872, 1987298)

    overlay.addmult_0.register_map.a.a = a
    overlay.addmult_0.register_map.b.b = b

    c = overlay.addmult_0.register_map.c_o.c_o
    m = overlay.addmult_0.register_map.m_o.m_o

    assert c == (a + b) % 2**32, f"{a}+{b}={(a + b) % 2**32}!={c}"
    assert m == (a * b) % 2**32, f"{a}*{b}={(a * b) % 2**32}!={m}"

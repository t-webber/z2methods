from math import *

import matplotlib.pyplot as plt
import numpy as np
from pynq import Overlay, allocate

overlay = Overlay("./sine.bit")

IN_FRAC = 24  # din_tdata  = Fix_32_24
OUT_FRAC = 30  # dout_tdata = Fix_32_30


def to_axi_fix(x: float) -> np.uint32:
    raw = int(x * (1 << IN_FRAC))
    return np.uint32(raw & 0xFFFFFFFF)  # two's complement


def from_axi_fix(raw: np.uint32) -> float:
    signed = int(np.uint32(raw).astype(np.int32))  # reinterpret as signed
    return signed / (1 << OUT_FRAC)


dma_send = overlay.axi_dma_0.sendchannel
dma_recv = overlay.axi_dma_0.recvchannel


def send(a: list[float]) -> list[np.float32]:
    n = len(a)
    a_buffer = allocate(shape=(n,), dtype=np.uint32)
    output_buffer = allocate(shape=(n,), dtype=np.uint32)

    for i in range(n):
        a_buffer[i] = to_axi_fix(np.float32(a[i]))

    dma_recv.transfer(output_buffer)
    dma_send.transfer(a_buffer)

    dma_send.wait()
    dma_recv.wait()

    return [from_axi_fix(x) for x in output_buffer]


def restart_dma():
    dma_send._mmio.write(0x00, 0x4)  # MM2S_DMACR
    dma_recv._mmio.write(0x30, 0x4)  # S2MM_DMACR
    dma_send.start()
    dma_recv.start()


x = [i / 10 for i in range(20)]
z = send(x)
y = []
for s in x:
    y += send([s])


plt.plot(x, y, "go")
plt.plot(x, z, "r-")
plt.plot(x, [sin(s * pi) for s in x], "b--")
plt.show()


print(sum([abs(sin(s * pi) - y) for (s, y) in zip(x, z)]) / len(x))
print(max([abs(sin(s * pi) - y) for (s, y) in zip(x, z)]))
print(
    sum([abs(sin(s * pi) - y) / abs(sin(s * pi)) for (s, y) in zip(x, z) if s % 1])
    / len([s for s in x if s % 1])
)
print(max([abs(sin(s * pi) - y) / abs(sin(s * pi)) for (s, y) in zip(x, z) if s % 1]))

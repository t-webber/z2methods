import struct
import sys

import matplotlib.pyplot as plt
import numpy as np
from pynq import Overlay, allocate

print(sys.byteorder)


def from_axi_float(value: np.uint32) -> np.float32:
    return np.float32(struct.unpack("<f", struct.pack("<I", int(value)))[0])


def to_axi_float(value: np.float32) -> np.uint32:
    return np.uint32(struct.unpack("<I", struct.pack("<f", value))[0])


overlay = Overlay("./design_1.bit")

dma_send = overlay.axi_dma_0.sendchannel
dma_recv = overlay.axi_dma_0.recvchannel


def send(x: list[float]) -> list[np.float32]:
    n = len(x)
    input_buffer = allocate(shape=(n,), dtype=np.uint32)
    output_buffer = allocate(shape=(n,), dtype=np.uint32)

    for i in range(n):
        input_buffer[i] = to_axi_float(np.float32(x[i]))

    dma_send.transfer(input_buffer)
    dma_recv.transfer(output_buffer)

    dma_send.wait()
    dma_recv.wait()

    return [from_axi_float(x) for x in output_buffer]


# xs = [x/500 for x in range(0, 2000)]; r = 2000
# xs = [np.sin(2 * np.pi * x / 1000) for x in range(2000)]; r = 2000
xs = [0.0] * 10 + [1.0] * 10
r = 20
ys = send(xs)
previous = 0
# The output will be one off from the printed value because we don't spit out the first received value
# => need to read in diagonal.
for x, y in zip(xs, ys):
    print(f"x[n] = {x}, y[n]={y:.2f} (expect: {(previous + x) / 2:.2f})")
    previous = (previous + x) / 2


x = range(r)
plt.plot(x, ys, "r")
plt.plot(x, xs, "g")

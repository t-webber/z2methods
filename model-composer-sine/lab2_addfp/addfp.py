import struct

import numpy as np
from pynq import Overlay, allocate

overlay = Overlay("./addfp.bit")


def from_axi_float(value: np.uint32) -> np.float32:
    return np.float32(struct.unpack("<f", struct.pack("<I", int(value)))[0])


def to_axi_float(value: np.float32) -> np.uint32:
    return np.uint32(struct.unpack("<I", struct.pack("<f", value))[0])


print(type(overlay.axi_dma_1))

dma_send_a = overlay.axi_dma_0.sendchannel
dma_send_b = overlay.axi_dma_1.sendchannel
dma_recv = overlay.axi_dma_0.recvchannel


def send(a: list[float], b: list[float]) -> list[np.float32]:
    n = len(a)
    assert len(a) == len(b)
    a_buffer = allocate(shape=(n,), dtype=np.uint32)
    b_buffer = allocate(shape=(n,), dtype=np.uint32)
    output_buffer = allocate(shape=(n,), dtype=np.uint32)

    for i in range(n):
        a_buffer[i] = to_axi_float(np.float32(a[i]))
        b_buffer[i] = to_axi_float(np.float32(b[i]))

    dma_send_a.transfer(a_buffer)
    dma_send_b.transfer(b_buffer)
    dma_recv.transfer(output_buffer)

    return [from_axi_float(x) for x in output_buffer]


a = [i / 2 for i in range(20)]
b = [round(i / 3, 3) for i in range(20)]
c = send(a, b)
print(a, b, c, sep="\n")

import numpy as np
from pynq import Overlay, allocate

overlay = Overlay("./STREAM_Design.bit")

dma_send = overlay.axi_dma_0.sendchannel
dma_recv = overlay.axi_dma_0.recvchannel

data_size = 1000
input_buffer = allocate(shape=(data_size,), dtype=np.uint32)
output_buffer = allocate(shape=(data_size,), dtype=np.uint32)

for i in range(data_size):
    input_buffer[i] = i + 0xCAFE0000

dma_send.transfer(input_buffer)
dma_recv.transfer(output_buffer)

for i in range(10):
    print(hex(output_buffer[i]))

import numpy as np
from pynq import Overlay, allocate

overlay = Overlay("./d.bit")
dma_send = overlay.axi_dma_0.sendchannel
dma_recv = overlay.axi_dma_0.recvchannel


def predict(img):
    """img : 400 floats dans [0, 1]. Retourne la classe prédite (0..9)."""
    q = np.clip(np.floor(np.asarray(img) * 256), 0, 255).astype(np.uint8)

    # le DMA est en 32 bits : un pixel par mot, dans l'octet de poids faible
    inp = allocate(shape=(4 * len(q),), dtype=np.uint8)
    out = allocate(shape=(401,), dtype=np.uint8)  # 400 pixels renvoyés + prédiction
    try:
        inp[:] = 0
        inp[::4] = q
        dma_send.transfer(inp)
        dma_recv.transfer(out)
        dma_send.wait()
        dma_recv.wait()
        return int(out[400])
    finally:
        inp.freebuffer()
        out.freebuffer()


idx = np.random.RandomState(0).permutation(len(x))[:200]
print(np.mean([predict(x[k]) == y[k] for k in idx]))

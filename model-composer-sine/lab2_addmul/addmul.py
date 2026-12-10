from pynq import Overlay

overlay = Overlay("./addmul.bit")


for i in range(10):
    for j in range(10):
        overlay.lab2_addmul_0.write(0x04, i)
        overlay.lab2_addmul_0.write(0x08, j)
        assert i + j == overlay.lab2_addmul_0.read(0x0C)
        assert i * j == overlay.lab2_addmul_0.read(0x10)

from pynq import GPIO, Overlay

overlay = Overlay("./PSGPIO_Design.bit")

and_IN0 = GPIO(GPIO.get_gpio_pin(0), "out")
and_IN1 = GPIO(GPIO.get_gpio_pin(1), "out")
or_IN0 = GPIO(GPIO.get_gpio_pin(2), "out")
or_IN1 = GPIO(GPIO.get_gpio_pin(3), "out")
not_IN = GPIO(GPIO.get_gpio_pin(4), "out")
xor_IN0 = GPIO(GPIO.get_gpio_pin(5), "out")
xor_IN1 = GPIO(GPIO.get_gpio_pin(6), "out")
and4_IN0_0 = GPIO(GPIO.get_gpio_pin(7), "out")
and4_IN0_1 = GPIO(GPIO.get_gpio_pin(8), "out")
and4_IN0_2 = GPIO(GPIO.get_gpio_pin(9), "out")
and4_IN0_3 = GPIO(GPIO.get_gpio_pin(10), "out")
and4_IN1_0 = GPIO(GPIO.get_gpio_pin(11), "out")
and4_IN1_1 = GPIO(GPIO.get_gpio_pin(12), "out")
and4_IN1_2 = GPIO(GPIO.get_gpio_pin(13), "out")
and4_IN1_3 = GPIO(GPIO.get_gpio_pin(14), "out")

and_OUT = GPIO(GPIO.get_gpio_pin(15), "in")
or_OUT = GPIO(GPIO.get_gpio_pin(16), "in")
not_OUT = GPIO(GPIO.get_gpio_pin(17), "in")
xor_OUT = GPIO(GPIO.get_gpio_pin(18), "in")
and4_OUT0 = GPIO(GPIO.get_gpio_pin(19), "in")
and4_OUT1 = GPIO(GPIO.get_gpio_pin(20), "in")
and4_OUT2 = GPIO(GPIO.get_gpio_pin(21), "in")
and4_OUT3 = GPIO(GPIO.get_gpio_pin(22), "in")

combs = [(1, 0), (0, 1), (0, 0), (1, 1)]
ops = [
    ("and", and_IN0, and_IN1, and_OUT),
    ("or", or_IN0, or_IN1, or_OUT),
    ("xor", xor_IN0, xor_IN1, xor_OUT),
    ("and4", and4_IN0_0, and4_IN1_0, and4_OUT0),
]

for name, inn, in2, out in ops:
    for x, y in combs:
        inn.write(x)
        in2.write(y)
        print(name, x, y, out.read())

not_IN.write(0)
print(not_OUT.read())
not_IN.write(1)
not_OUT.read()

for a in range(16):
    for b in range(16):
        and4_IN0_0.write(a & 1)
        and4_IN0_1.write((a >> 1) & 1)
        and4_IN0_2.write((a >> 2) & 1)
        and4_IN0_3.write((a >> 3) & 1)
        and4_IN1_0.write(b & 1)
        and4_IN1_1.write((b >> 1) & 1)
        and4_IN1_2.write((b >> 2) & 1)
        and4_IN1_3.write((b >> 3) & 1)
        print(
            bin(a),
            bin(b),
            bin(
                and4_OUT0.read()
                + (and4_OUT1.read() << 1)
                + (and4_OUT2.read() << 2)
                + (and4_OUT3.read() << 3)
            ),
        )

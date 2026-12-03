import os
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MultipleLocator

npy = Path("../npy")
x = np.load(npy / "x.npy")
y = np.load(npy / "y.npy")
theta_0 = np.load(npy / "theta_0.npy")
theta_1 = np.load(npy / "theta_1.npy")


def sigmoid(x, p=16):
    return np.floor(1 / (1 + np.exp(-x)) * 2**p) / 2**p


def predict_image(idx, x, y, theta_0, theta_1):
    image = x[idx]
    xp = np.hstack((1, image))
    a = sigmoid(np.dot(xp, theta_0.T))
    ap = np.hstack((1, a))
    b = sigmoid(np.dot(ap, theta_1.T))
    pred = b.argmax()
    return pred, y[idx]


def score(x, y, theta_0, theta_1, nb):
    return (
        sum(
            a[0] != a[1]
            for idx in range(nb)
            if (a := predict_image(idx, x, y, theta_0, theta_1))
        )
        / nb
    )


def rescale(x, p):
    return np.floor(x * 2**p) / 2**p


# In comments the datapoints used for the plots in the report.
p, d, s = [], [], []
for pds in [4, 6, 8, 10, 12, 14, 16]:  # range(3, 50, 2):
    theta_00 = rescale(theta_0, pds)
    theta_10 = rescale(theta_1, pds)
    for dts in [4, 8]:  # range(1, 20, 2):
        x0 = rescale(x, dts)
        p.append(pds)
        d.append(dts)
        this = score(x0, y, theta_00, theta_10, 5000)
        s.append(this)
        print(
            "Nb bits poids:",
            pds,
            "Nb de bits données:",
            dts,
            "% d'erreur:",
            this,
            sep="\t",
        )


X = list(set(p))
Y = [np.mean([s[i] for i in range(len(p)) if p[i] == a]) for a in X]
plt.plot(X, Y)
X = list(set(d))
Y = [np.mean([s[i] for i in range(len(d)) if d[i] == a]) for a in X]
plt.xlabel("Nombre de bits gardés pour la précision")
plt.ylabel("Pourcentage d'erreur")
plt.title("Évolution des erreurs en fonction de la quantisation")
plt.plot(X, Y)


plt.gca().xaxis.set_major_locator(MultipleLocator(1))
plt.grid()
plt.xlim(0, 20)

if os.name == "posix":
    plt.savefig("plot.png")
    subprocess.run(["xdg-open", "plot.png"], check=True)
else:
    plt.show()

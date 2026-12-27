from collections.abc import Iterable
from math import hypot, ceil, log2, pi, cos, sin
from random import randint


import matplotlib.pyplot as plt
import numpy as np

demi_l = 1000
RAYON_DEFAUT: int = demi_l // 4
min_x, max_x = -demi_l, demi_l
min_y, max_y = -demi_l, demi_l
coin_h_gauche = (-demi_l, demi_l)
coin_h_droit = (demi_l, demi_l)
coin_b_droit = (demi_l, -demi_l)
coin_b_gauche = (-demi_l, -demi_l)

major_yticks = np.arange(0, 2001, 200)
major_xticks = np.arange(0, 2001, 500)
major_ticks = np.arange(min_x, max_x, 200)
minor_ticks = np.arange(min_y, max_y, 25)

def creer_figure():
    fig, ax = plt.subplots(figsize=(12, 8))
    major_ticks = np.arange(-demi_l, demi_l + 1, 200)
    minor_ticks = np.arange(-demi_l, demi_l + 1, 25)

    ax.set_xlabel("longueur (m)")
    ax.set_ylabel("longueur (m)")
    ax.set_xticks(major_ticks)
    ax.set_xticks(minor_ticks, minor=True)
    ax.set_yticks(major_ticks)
    ax.set_yticks(minor_ticks, minor=True)
    ax.set_xlim(-demi_l, demi_l)
    ax.set_ylim(-demi_l, demi_l)
    # change l'échelle de la grille principale
    ax.set_aspect("equal")
    ax.grid(which="minor", alpha=0.2)
    ax.grid(which="major", alpha=0.4)
    return ax





ax = creer_figure()




#ax.scatter(100, 100)
#circle = plt.Circle((0, 0), 400, color="black", fill=None)
#ax.add_patch(circle)


nb_antennes = 4

#print(ceil(log2(nb_antennes)))







ax.scatter(0, 0, s=100)

circle = plt.Circle((0, 0), 10, color="black", fill=None)
ax.add_patch(circle)

"""
for i in range (10) : 

    theta = 2 * pi/10
    ax.scatter(400*cos(i*theta), 400*sin(i*theta))
"""
    

#ax.scatter(coin_b_droit[0], coin_b_droit[1])
#ax.scatter(coin_h_droit[0], coin_h_droit[1])
#ax.scatter(coin_h_gauche[0], coin_h_gauche[1])
#ax.scatter(coin_b_gauche[0], coin_b_gauche[1])


plt.show()
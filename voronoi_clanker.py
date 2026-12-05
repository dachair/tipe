from math import isqrt
import numpy as np
from matplotlib.patches import Circle

from collections.abc import Iterable
from math import hypot, ceil, log2, pi, cos, sin
from random import randint


import matplotlib.pyplot as plt
import numpy as np

from scipy.spatial import cKDTree, Voronoi
from scipy.spatial.distance import pdist
from matplotlib.patches import Circle, Polygon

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



def positions_uniformes(N, n_iter=200, resolution=300, seed=0):
    """N centres répartis uniformément dans le carré (algorithme de Lloyd)."""
    rng = np.random.default_rng(seed)
    pts = rng.uniform(min_x, max_x, size=(N, 2))

    g = np.linspace(min_x, max_x, resolution)
    GX, GY = np.meshgrid(g, g)
    echantillon = np.column_stack([GX.ravel(), GY.ravel()])

    for _ in range(n_iter):
        _, idx = cKDTree(pts).query(echantillon)      # zone de chaque point
        nb = np.bincount(idx, minlength=N)
        sx = np.bincount(idx, weights=echantillon[:, 0], minlength=N)
        sy = np.bincount(idx, weights=echantillon[:, 1], minlength=N)
        ok = nb > 0
        pts[ok, 0] = sx[ok] / nb[ok]                  # barycentre de la zone
        pts[ok, 1] = sy[ok] / nb[ok]
    return pts


def rayon_sans_contact(pts, taux=0.9):
    """Plus grand rayon commun sans contact (cercles entre eux et avec les bords)."""
    d_cercles = pdist(pts).min() / 2 if len(pts) > 1 else np.inf
    d_bords = np.min([pts[:, 0] - min_x, max_x - pts[:, 0],
                      pts[:, 1] - min_y, max_y - pts[:, 1]])
    return taux * min(d_cercles, d_bords)


def dessiner_cellules(ax, pts):
    """Trace les cellules de Voronoï (par symétrie, pour fermer celles du bord)."""
    miroirs = [pts,
               np.column_stack([2 * min_x - pts[:, 0], pts[:, 1]]),
               np.column_stack([2 * max_x - pts[:, 0], pts[:, 1]]),
               np.column_stack([pts[:, 0], 2 * min_y - pts[:, 1]]),
               np.column_stack([pts[:, 0], 2 * max_y - pts[:, 1]])]
    vor = Voronoi(np.vstack(miroirs))
    for i in range(len(pts)):
        region = vor.regions[vor.point_region[i]]
        ax.add_patch(Polygon(vor.vertices[region], fill=False,
                             edgecolor="gray", linestyle="--", linewidth=0.8))


def placer_cercles(ax, N, taux=0.9, afficher_cellules=True):
    pts = positions_uniformes(N)
    rayon = rayon_sans_contact(pts, taux)

    if afficher_cellules and N > 1:
        dessiner_cellules(ax, pts)
    for x, y in pts:
        ax.add_patch(Circle((x, y), rayon, facecolor="tab:blue",
                            edgecolor="black", alpha=0.7))
    return rayon, pts




ax = creer_figure()
rayon, centres = placer_cercles(ax, N=13, taux=0.9)
plt.show()
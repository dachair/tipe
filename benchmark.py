
from collections.abc import Iterable
from math import ceil, cos, hypot, log2, pi, sin
from random import randint
from time import perf_counter_ns

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle
from scipy.spatial import cKDTree

demi_l = 1000
RAYON_DEFAUT: int = demi_l // 4
min_x, max_x = -demi_l, demi_l
min_y, max_y = -demi_l, demi_l
coin_h_gauche = (-demi_l, demi_l)
coin_h_droit = (demi_l, demi_l)
coin_b_droit = (demi_l, -demi_l)
coin_b_gauche = (-demi_l, -demi_l)




# ==========================================================
# CLASSE FOYER
# ==========================================================
class Foyer : 
    def __init__ (self, nom : str, x: int, y: int, nb_personnes: int, est_couvert: int = -1) :
        self.nom = nom
        self.x = x 
        self.y = y
        self.nb_personnes = nb_personnes
        self.est_couvert = est_couvert

    # permet de print le nom du foyer quand on fait print(f)
    def __str__(self):
        return repr(self)

    def __repr__(self):
        return str(self.nom)

# ==========================================================
# CLASSE ANTENNE
# ==========================================================
class Antenne :

    
    def __init__ (self, x: int, y: int, rayon_emission: float = RAYON_DEFAUT, foyers_couverts : Iterable[Foyer] | None = None) : 
        self.x = x
        self.y = y
        self.rayon_emission = rayon_emission
        self.foyers_couverts = foyers_couverts or []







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



# la complexité semble élevée
def positions_uniformes(N, n_iter=400, resolution=200, seed=0):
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
    d, _ = cKDTree(pts).query(pts, k=2)
    d_cercles = d[:, 1].min() / 2     # d[:, 0] vaut 0 (le point lui-même)
    d_bords = np.min([pts[:, 0] - min_x, max_x - pts[:, 0],
                      pts[:, 1] - min_y, max_y - pts[:, 1]])
    return taux * min(d_cercles, d_bords)



def placer_cercles(ax, N, taux=0.9, afficher_cellules=True):
    pts = positions_uniformes(N)
    rayon = rayon_sans_contact(pts, taux)

    for x, y in pts:
        ax.add_patch(Circle((x, y), rayon, fill=None,
                            edgecolor="black"))
    return rayon, pts






def creer_zone_emission_antennes(liste_antennes: Iterable[Antenne]) -> None:
    ax = plt.gca()
    for i, a in enumerate(liste_antennes) : 
        circle = plt.Circle((a.x, a.y), a.rayon_emission, fill=False)
        plt.scatter(a.x, a.y, s=(a.rayon_emission) / 100, color='black')
        ax.annotate(f"a{i!s}", (a.x, a.y), xytext=(a.x, a.y - 50))
        ax.add_artist(circle)


def afficher_foyers(liste_foyers: Iterable[Foyer]) -> None:
    #récupérer l'axe
    ax = plt.gca()
    for f in liste_foyers : 
        ax.scatter(f.x, f.y, color="red", s=f.nb_personnes * 10)
        ax.annotate(f.nom, (f.x, f.y), xytext=(f.x + 2, f.y + 2), textcoords="data")


print("surface =", demi_l ** 2, "m²")



def euc_distance(f1: Foyer | Antenne, f2: Foyer | Antenne) -> float: 
    return hypot(f2.x - f1.x, f2.y - f1.y)

def get_max_pop(liste_foyer: list[Foyer]) -> tuple[int, int]: 
    """
    calcule le foyer qui a la population la plus grande
    retourne -1 si la liste de foyers est vide
    gauche nbr max de personne, droite son indice dans foyers
    """
    return max((f.nb_personnes, i) for f, i in enumerate(liste_foyer)) if liste_foyer else (-1, -1)

def placer_antenne_barycentre(f1: Foyer, f2: Foyer) -> Antenne:
    return Antenne((f1.x + f2.x)/2, (f1.y + f2.y)/2)




def creer_arretes_a_f (a : Antenne, x, y, f) :
    ax = plt.gca()
    ax.plot([a.x, x],[a.y, y])
    xm = (a.x + x)/2 
    ym = (a.y + y)/2 
    ax.text(xm, ym, f"{euc_distance(a, f):.1f}m", fontsize=8)

def creer_arrete (a, a_x, a_y, f_x, f_y, f) :
    plt.plot([a_x, f_x],[a_y, f_y])
    xm = (a_x + f_x)/2 - 15 
    ym = (a_y + f_y)/2 + 10
    plt.text(xm, ym, f"{euc_distance(a, f):.0f}m", fontsize=8)



'''essayer une approche avec kruskal en utilisant un graphe pondéré dont les sommets sont 
les foyers, les foyers ont pour étiquette le nombre de personnes qui y habitent et 
comme poids, pour commencer la distance entre eux, sinon la difficulté qu'aurait une 
onde entre les 2 à se propager'''

# m_ax.scatter(f1.x, f1.y, color="red")
# m_ax.annotate(f1.nom, (f1.x, f1.y), xytext=(f1.x + 2, f1.y +2), textcoords="data")

# On créer les foyers
foyers = set()
NB_FOYER = randint(50, 50)
while len(foyers) < NB_FOYER:
    foyers.add((randint(min_x, max_x), randint(min_y, max_y)))
foyers = [Foyer(f"f{i!s}", x, y, randint(1, 15)) for i, (x, y) in enumerate(foyers)]


# on place les antennes sur les barycentres des foyers si les foyers sont couverts par cette
# antenne, sinon on le place sur la barcycentre des foyers les plus importants
# et on diminue jusqu'à couvrir dans le pire cas qu'un seul foyer
#antennes = [placer_antenne_barycentre(*foyers[i:i+2]) for i in range(NB_FOYER - 1)]
antennes = []

#O(len(foyers)^2)
# en cas dégénéré : fait des trucs bizarres


def placer_antennes() :
    t1 = perf_counter_ns()
    len_antennes = len(antennes)
    for i in range (len(foyers)-1, 0, -1):
        if foyers[i].est_couvert < 0:
            for j in range(i-1, 0, -1):
                if euc_distance(foyers[i], foyers[j]) < demi_l / 4:
                    antennes.append(placer_antenne_barycentre(foyers[i], foyers[i]))
                    antennes[len_antennes].foyers_couverts.append(foyers[i])
                    len_antennes += 1
                    foyers[i].est_couvert = len_antennes
                    continue
                if euc_distance(foyers[i], foyers[j]) < demi_l / 2:
                    antennes.append(placer_antenne_barycentre(foyers[i], foyers[j]))
                    antennes[len_antennes].foyers_couverts.append(foyers[i])
                    antennes[len_antennes].foyers_couverts.append(foyers[j])
                    len_antennes += 1
                    foyers[i].est_couvert = len_antennes
                    foyers[j].est_couvert = len_antennes
                    continue
            if foyers[i].est_couvert < 0:
                antennes.append(placer_antenne_barycentre(foyers[i], foyers[i]))
                antennes[len_antennes].foyers_couverts.append(foyers[i])
                len_antennes += 1
                foyers[i].est_couvert = len_antennes
    t2 = perf_counter_ns()
    delta_t = t2 - t1
    return delta_t  


def placer_antennes_sans_pop() :
    t1 = perf_counter_ns()
    len_antennes = len(antennes)
    for i in range (len(foyers)):
        if foyers[i].est_couvert < 0:
            for j in range(len(foyers)):
                if i != j:
                    if euc_distance(foyers[i], foyers[j]) < demi_l / 4:
                        antennes.append(placer_antenne_barycentre(foyers[i], foyers[i]))
                        antennes[len_antennes].foyers_couverts.append(foyers[i])
                        len_antennes += 1
                        foyers[i].est_couvert = len_antennes
                        continue
                    if euc_distance(foyers[i], foyers[j]) < demi_l / 2:
                        antennes.append(placer_antenne_barycentre(foyers[i], foyers[j]))
                        antennes[len_antennes].foyers_couverts.append(foyers[i])
                        antennes[len_antennes].foyers_couverts.append(foyers[j])
                        len_antennes += 1
                        foyers[i].est_couvert = len_antennes
                        foyers[j].est_couvert = len_antennes
                        continue
            if foyers[i].est_couvert < 0:
                antennes.append(placer_antenne_barycentre(foyers[i], foyers[i]))
                antennes[len_antennes].foyers_couverts.append(foyers[i])
                len_antennes += 1
                foyers[i].est_couvert = len_antennes
        #print(foyers_a_couvrir)
    t2 = perf_counter_ns()
    delta_t = t2 - t1
    return delta_t  




def vision_graphe (liste_antennes: Iterable[Antenne], liste_foyers: Iterable[Foyer]) :
    ax = plt.gca()
    nb_antennes = len(liste_antennes)
    nouveau_l = demi_l / ceil(log2(nb_antennes))

    
    milieu_haut_gauche = (coin_h_gauche[0]+nouveau_l, coin_h_gauche[1]-nouveau_l)
    # on divise le plan de manière égale en fonction du nombre d'antennes, -100 pour que 
    # les foyers ne se chevauchent pas

    tab_pos = positions_uniformes(nb_antennes)
    tab_x = tab_pos[:, 0]
    tab_y = tab_pos[:, 1]
    rayon_antennes = rayon_sans_contact(tab_pos, 0.9)


    for j, a in enumerate(liste_antennes) :
        len_foyers_couverts = len(a.foyers_couverts)
        for i, f in enumerate(a.foyers_couverts) :
            theta = 2 * pi/len_foyers_couverts
            a_x = tab_x[j]
            a_y = tab_y[j]
            f_x = a_x + rayon_antennes*cos((i+1)*theta)
            f_y = a_y + rayon_antennes*sin((i+1)*theta)

            # si on sort du plan

            
            ax.scatter(f_x, f_y, color="red", s=f.nb_personnes * 10)
            ax.annotate(f.nom, (f_x, f_y), xytext=(f_x + 5, f_y + 5), textcoords="data")
            ax.scatter(a_x, a_y, color='black')
            ax.annotate(f"a{i!s}", (a_x, a_y), xytext=(a_x, a_y - 50))
            creer_arrete(a, a_x, a_y, f_x, f_y, f)




def vision_basique (liste_antennes: Iterable[Antenne], liste_foyers: Iterable[Foyer]) :
    afficher_foyers(foyers)
    
    
#augmenter le rayon des cercles en fonction des puissances de 2 si (S^n) +1 -> S^(n+1) 



def help() :
    print("'b' pour vision basique (foyer et zones d'émission des antennes \n 'g' pour voir le graphe)")


#print("taper 'help' pour avoir la liste des commandes \n")



def moyenne_liste (liste) :
    valeur = 0
    n = len(liste)
    while (len(liste) != 0) :
        valeur += liste.pop(0)
    return valeur/n




tableau_delta_t1 = []


for i in range (100000):
    tableau_delta_t1.append(placer_antennes())

print(f"placer_antennes a pris en moyenne : {moyenne_liste(tableau_delta_t1)} ns")


tableau_delta_t2 = []


"""
for i in range (200000):
    tableau_delta_t2.append(placer_antennes_sans_pop())


print(f"placer_antennes_sans_pop a pris en moyenne : {moyenne_liste(tableau_delta_t2)} ns")

"""

#vision_basique(antennes, foyers)
#vision_graphe(antennes, foyers)



from collections.abc import Iterable
from math import hypot
from random import randint


import matplotlib.pyplot as plt
import numpy as np

plt.figure(figsize=(12, 8))
plt.ylabel("longueur (m)")
plt.xlabel("longueur (m)")
plt.grid()


demi_l = 1000
RAYON_DEFAUT: int = demi_l // 4
min_x, max_x = -demi_l, demi_l
min_y, max_y = -demi_l, demi_l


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

m_ax = plt.gca()

# change l'échelle de la grille principale
m_ax.set_aspect("equal")

m_ax.set_xticks(major_ticks)
m_ax.set_xticks(minor_ticks, minor = True)
m_ax.set_yticks(major_ticks)
m_ax.set_yticks(minor_ticks, minor = True)


m_ax.set_xlim(-demi_l, demi_l)
m_ax.set_ylim(-demi_l, demi_l)

# change la couleur de la grille
m_ax.grid(which='minor', alpha=0.2)
m_ax.grid(which='major', alpha=0.4)


def creer_zone_emission_antennes(liste_antennes: Iterable[Antenne]) -> None:
    for i, a in enumerate(liste_antennes) : 
        circle = plt.Circle((a.x, a.y), a.rayon_emission, fill=False)
        plt.scatter(a.x, a.y, s=(a.rayon_emission) / 100, color='black')
        m_ax.annotate(f"a{i!s}", (a.x, a.y), xytext=(a.x, a.y - 50))
        m_ax.add_artist(circle)


def creer_foyers(liste_foyers: Iterable[Foyer]) -> None:
    for f in liste_foyers : 
        m_ax.scatter(f.x, f.y, color="red", s=f.nb_personnes * 10)
        m_ax.annotate(f.nom, (f.x, f.y), xytext=(f.x + 2, f.y + 2), textcoords="data")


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




def creer_arretes_a (a : Antenne) :
    for f in a.foyers_couverts : 
        plt.plot([a.x, f.x],[a.y, f.y])
        xm = (a.x + f.x)/2
        ym = (a.y + f.y)/2
        plt.text(xm, ym, f"{euc_distance(a, f):.2f}m", fontsize=8)


def creer_aretes_global (liste_antennes : Iterable[Antenne]) :
    for a in liste_antennes : 
        creer_arretes_a (a)


'''essayer une approche avec kruskal en utilisant un graphe pondéré dont les sommets sont 
les foyers, les foyers ont pour étiquette le nombre de personnes qui y habitent et 
comme poids, pour commencer la distance entre eux, sinon la difficulté qu'aurait une 
onde entre les 2 à se propager'''

# m_ax.scatter(f1.x, f1.y, color="red")
# m_ax.annotate(f1.nom, (f1.x, f1.y), xytext=(f1.x + 2, f1.y +2), textcoords="data")

# On créer les foyers
foyers = set()
NB_FOYER = randint(3,5)
while len(foyers) < NB_FOYER:
    foyers.add((randint(min_x, max_x), randint(min_y, max_y)))
foyers = [Foyer(f"f{i!s}", x, y, randint(1, 15)) for i, (x, y) in enumerate(foyers)]


# on place les antennes sur les barycentres des foyers si les foyers sont couverts par cette
# antenne, sinon on le place sur la barcycentre des foyers les plus importants
# et on diminue jusqu'à couvrir dans le pire cas qu'un seul foyer
#antennes = [placer_antenne_barycentre(*foyers[i:i+2]) for i in range(NB_FOYER - 1)]
antennes = []

#O(len(foyers)^3)
def placer_antennes() :
    len_antennes = len(antennes)
    for i in range(len(foyers)):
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




def vision_graphe (liste_antennes: Iterable[Antenne], liste_foyers: Iterable[Foyer]) :
    creer_foyers(foyers)
    placer_antennes()
    for i, a in enumerate(liste_antennes) : 
        plt.scatter(a.x, a.y, s=(a.rayon_emission) / 100, color='black')
        m_ax.annotate(f"a{i!s}", (a.x, a.y), xytext=(a.x, a.y - 50))
    """
    for f in liste_foyers : 
        m_ax.scatter(f.x, f.y, color="red", s=f.nb_personnes * 10)
        m_ax.annotate(f.nom, (f.x, f.y), xytext=(f.x + 2, f.y + 2), textcoords="data")
    """
    creer_aretes_global(antennes)

    plt.show()


def vision_basique (liste_antennes: Iterable[Antenne], liste_foyers: Iterable[Foyer]) :
    creer_foyers(foyers)
    placer_antennes()
    creer_zone_emission_antennes(antennes)
    
    plt.show()
    



def help() :
    print("'basique' pour vision basique (foyer et zones d'émission des antennes \n 'graphe' pour voir le graphe)")


print("taper 'help' pour avoir la liste des commandes \n")


"""
while (True) :
    cmd = str(input("input : "))
    match cmd:
        case "help": help()
        case "basique": vision_basique(antennes, foyers)
        case "graphe": vision_graphe(antennes, foyers)
"""






#vision_basique(antennes, foyers)
vision_graphe(antennes, foyers)
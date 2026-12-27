
import numpy as np
from matplotlib.patches import Circle

from collections.abc import Iterable
from math import hypot, ceil, log2, pi, cos, sin, sqrt
from random import randint


import matplotlib.pyplot as plt
import numpy as np

from scipy.spatial import KDTree, Voronoi
from scipy.spatial.distance import pdist
from matplotlib.patches import Circle, Polygon


from cartiflette import carti_download

paris = carti_download(
    values=["75"],
    borders="CARREAU_200M",
    filter_by="DEPARTEMENT",
    year=2026,
    simplification=0
)

# permet de télécharger la partie de la carte de l'INSEE ne comptant que le département Paris
# arrondissements de Paris avec des carreaux de 200 par 200 mètres



l_n_s = 10*10**3

l_e_o = 18*10**3

cote_pixel = 10**2

RAYON_DEFAUT = 5*10**2

min_y = - (l_n_s//2)
max_y = (l_n_s//2)
min_x =  -(l_e_o//2)
max_x = (l_e_o//2)




# ==========================================================
# CLASSE FOYER
# =============
# =============================================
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
        return Foyer(self.nom, self.x,self.y, self.nb_personnes, self.est_couvert)

# ==========================================================
# CLASSE ANTENNE
# ==========================================================
class Antenne :

    
    def __init__ (self, x: int, y: int, rayon_emission: float = RAYON_DEFAUT, foyers_couverts : Iterable[Foyer] | None = None) : 
        self.x = x
        self.y = y
        self.rayon_emission = rayon_emission
        self.foyers_couverts = foyers_couverts or []
    
    def __repr__(self):
        return Antenne(self.x, self.y, self.rayon_emission, self.foyers_couverts)


# ==========================================================
# CLASSE CASE
# ==========================================================
class Case : 
    def __init__(self, x:int, y:int) : 
        self.x = x
        self.y = y
        self.h_d = (x+cote_pixel/2, y+cote_pixel/2)
        self.h_g = (x-cote_pixel/2, y+cote_pixel/2)
        self.b_g = (x-cote_pixel/2, y-cote_pixel/2)
        self.b_d = (x+cote_pixel/2, y-cote_pixel/2)




major_yticks = np.arange(0, 2001, 200)
major_xticks = np.arange(0, 2001, 500)
major_ticks = np.arange(min_x, max_x, 200)
minor_ticks = np.arange(min_y, max_y, 25)

def creer_figure():
    fig, ax = plt.subplots(figsize=(12, 8))
    #major_ticks = np.arange(-l_e_o, l_e_o + 1, cote_pixel)
    #minor_ticks = np.arange(0, l_e_o + 1, cote_pixel)

    ax.set_xlabel("longueur (m)")
    ax.set_ylabel("longueur (m)")
    #ax.set_xticks(major_ticks)
    #ax.set_yticks(major_ticks)
    ax.set_xlim(-l_e_o, l_e_o)
    ax.set_ylim(-l_n_s, l_n_s)
    # change l'échelle de la grille principale
    ax.set_aspect("equal")
    ax.grid(which="minor", alpha=0.2)
    ax.grid(which="major", alpha=0.4)
    return ax




# ==========================================================
# création du KD tree
# ==========================================================

















# la complexité semble élevée
def positions_uniformes(N, n_iter=400, resolution=200, seed=0):
    """N centres répartis uniformément dans le carré (algorithme de Lloyd)."""
    rng = np.random.default_rng(seed)
    pts = rng.uniform(min_x, max_x, size=(N, 2))

    g = np.linspace(min_x, max_x, resolution)
    GX, GY = np.meshgrid(g, g)
    echantillon = np.column_stack([GX.ravel(), GY.ravel()])

    for _ in range(n_iter):
        _, idx = KDTree(pts).query(echantillon)      # zone de chaque point
        nb = np.bincount(idx, minlength=N)
        sx = np.bincount(idx, weights=echantillon[:, 0], minlength=N)
        sy = np.bincount(idx, weights=echantillon[:, 1], minlength=N)
        ok = nb > 0
        pts[ok, 0] = sx[ok] / nb[ok]                  # barycentre de la zone
        pts[ok, 1] = sy[ok] / nb[ok]
    return pts





def rayon_sans_contact(pts, taux=0.9):
    """Plus grand rayon commun sans contact (cercles entre eux et avec les bords)."""
    d, _ = KDTree(pts).query(pts, k=2)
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
        plt.scatter(a.x, a.y, s=10, color='black')
        ax.annotate(f"a{i!s}", (a.x, a.y), xytext=(a.x, a.y - 50), fontsize=9)
        ax.add_artist(circle)


def afficher_foyers(liste_foyers: Iterable[Foyer]) -> None:
    #récupérer l'axe
    ax = plt.gca()
    for f in liste_foyers : 
        radius = sqrt(f.nb_personnes)*6
        circle = plt.Circle((f.x, f.y), radius=radius, color="red", fill=True)
        ax.add_artist(circle)
        ax.annotate(f.nom, (f.x, f.y), xytext=(f.x - radius/2, f.y + radius +5 ), textcoords="data", fontsize=9)


print("surface =",  l_n_s *l_e_o, "m²")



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
    xm = (a_x + f_x)/2 - 50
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
NB_FOYER = randint(13, 13)
while len(foyers) < NB_FOYER:
    foyers.add((randint(min_x, max_x), randint(min_y, max_y)))
foyers = [Foyer(f"f{i!s}", x, y, randint(1, 15)) for i, (x, y) in enumerate(foyers)]


# on place les antennes sur les barycentres des foyers si les foyers sont couverts par cette
# antenne, sinon on le place sur la barcycentre des foyers les plus importants
# et on diminue jusqu'à couvrir dans le pire cas qu'un seul foyer
#antennes = [placer_antenne_barycentre(*foyers[i:i+2]) for i in range(NB_FOYER - 1)]
antennes = []

#O(len(foyers)**2)
# en cas dégénéré : fait des trucs bizarres
def placer_antennes() :
    len_antennes = len(antennes)
    for i in range (len(foyers)-1, -1, -1):
        if foyers[i].est_couvert < 0:
            for j in range(i):
                if euc_distance(foyers[i], foyers[j]) < cote_pixel / 4:
                    antennes.append(placer_antenne_barycentre(foyers[i], foyers[i]))
                    antennes[len_antennes].foyers_couverts.append(foyers[i])
                    len_antennes += 1
                    foyers[i].est_couvert = len_antennes
                    continue
                if euc_distance(foyers[i], foyers[j]) < cote_pixel / 2:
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
    ax = plt.gca()
    nb_antennes = len(liste_antennes)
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
            
            radius = sqrt(f.nb_personnes)*6
            circlef = plt.Circle((f_x, f_y), radius=radius, color="red", fill=True)
            ax.add_artist(circlef)
            ax.annotate(f.nom, (f_x, f_y), xytext=(f_x - radius/2, f_y + radius +5 ), textcoords="data", fontsize=9)
            ax.scatter(a_x, a_y, color='black', s=10)
            ax.annotate(f"a{j!s}", (a_x, a_y), xytext=(a_x, a_y - 50))
            creer_arrete(a, a_x, a_y, f_x, f_y, f)




def vision_basique (liste_antennes: Iterable[Antenne], liste_foyers: Iterable[Foyer]) :
    afficher_foyers(foyers)
    
    
#augmenter le rayon des cercles en fonction des puissances de 2 si (S**n) +1 -> S**(n+1) 



def help() :
    print("'b' pour vision basique (foyer et zones d'émission des antennes \n 'g' pour voir le graphe)")


print("taper 'help' pour avoir la liste des commandes \n")




placer_antennes()
#vision_basique(antennes, foyers)
#vision_graphe(antennes, foyers)

while (True) :
    cmd = str(input("input : "))
    match cmd:
        case "help": help()
        case "b": 
            creer_figure()
            afficher_foyers(foyers)
            creer_zone_emission_antennes(antennes) 
            plt.show()
        case "g": 
            creer_figure()
            vision_graphe(antennes, foyers)
            plt.show()
        case "c" :
            nb = int(input("entrer le numéro du foyer "))
            print(f"{nb} est couvert ? : {foyers[nb].est_couvert} \n")

            



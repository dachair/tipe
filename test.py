from cartiflette import carti_download
from matplotlib import pyplot as plt
import numpy as np

from matplotlib.ticker import MultipleLocator

l_n_s = 10*10**3

l_e_o = 18*10**3

cote_pixel = 2*10**2

RAYON_DEFAUT = 5*10**2

min_y = - (l_n_s//2)
max_y = (l_n_s//2)
min_x =  -(l_e_o//2)
max_x = (l_e_o//2)



def creer_figure():
    fig, ax = plt.subplots(figsize=(12, 8))
    #minor_ticks = np.arange(0, l_e_o + 1, cote_pixel)

    ax.set_xlabel("longueur (m)")
    ax.set_ylabel("longueur (m)")
    ax.xaxis.set_major_locator(MultipleLocator(2500))
    ax.yaxis.set_major_locator(MultipleLocator(2500))
    # pour que les carreaux affichés soient carrés et non rectangulaires
    ax.set_xlim(-l_e_o, l_e_o) 
    ax.set_ylim(-l_n_s, l_n_s)
    # change l'échelle de la grille principale
    ax.set_aspect("equal", adjustable='datalim')
    ax.grid(which="minor", alpha=0.2)
    ax.grid(which="major", alpha=0.4)
    return ax

class Case : 
    def __init__(self, x:int, y:int, population) : 
        self.x = x
        self.y = y
        self.h_d = (x+cote_pixel/2, y+cote_pixel/2)
        self.h_g = (x-cote_pixel/2, y+cote_pixel/2)
        self.b_g = (x-cote_pixel/2, y-cote_pixel/2)
        self.b_d = (x+cote_pixel/2, y-cote_pixel/2)
        self.population = population

class Square(plt.Rectangle) : 
    def __init__(self, xy, width, **kwargs) :
        super().__init__(xy, width, width, **kwargs)


ax = creer_figure()




paris = carti_download(
    values=["75"],
    borders="CARREAU_200M",
    filter_by="DEPARTEMENT",
    year=2026,
    simplification=0
)


paris =  paris.to_crs(epsg=2154)
# pour passer en coordonnées cartésiennes au lieu de sphériques

# paris.plot()
# plt.show()


# Coordonnées des limites
x_min, y_min, x_max, y_max = paris.total_bounds

# Origine de ta grille
origine_x = (x_min + x_max) / 2
origine_y = (y_min + y_max) / 2


# Coordonnées des centres
centres = paris.geometry.centroid




# Position de chaque carreau dans la grille
paris["colonne"] = ((centres.x - origine_x) // 200).astype(int)

paris["ligne"] = ((centres.y - origine_y) // 200).astype(int)




for i in range (len(paris)) :
    case = paris.iloc[i]
    x = case["colonne"] * cote_pixel
    y = case["ligne"] * cote_pixel
    carreau = Case(x, y, case["ind"]//1)
    ax.add_patch(Square(carreau.b_g, cote_pixel, edgecolor="blue"))

plt.show()
from cartiflette import carti_download
from matplotlib import pyplot as plt
import duckdb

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
origine_x = x_min
origine_y = y_min

# Coordonnées des centres
centres = paris.geometry.centroid

# Position de chaque carreau dans la grille
paris["colonne"] = ((centres.x - origine_x) // 200).astype(int)

paris["ligne"] = ((centres.y - origine_y) // 200).astype(int)

# for i in range (len(paris)) : 
#     centre = paris.iloc[i].geometry.centroid
#     print (f"carreau {i} : x = {centre.x} y = {centre.y}")



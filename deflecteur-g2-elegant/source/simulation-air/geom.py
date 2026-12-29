"""Génère les 4 géométries (coupe latérale, 1 cellule = 1 mm, vent venant de la gauche).
x vers l'arrière (vers le cycliste), y vers le haut. Ecrit maskX.bin (uint8, 1 = solide)."""
import numpy as np, sys, json

NX, NY = 480, 260
yy, xx = np.mgrid[0:NY, 0:NX].astype(float)

# --- cotes principales (mm) : à ajuster ---
BAR = (220, 130)      # axe du guidon
R_BAR = 11            # guidon 22 mm
TIP = (184, 116)      # bout de l'index/majeur posés sur le levier
R_SHELL = 62          # rayon de la coque autour du guidon
EP = 3                # épaisseur de coque


def disk(c, r):
    return (xx - c[0])**2 + (yy - c[1])**2 <= r*r

def ellipse(c, rx, ry):
    return ((xx - c[0])/rx)**2 + ((yy - c[1])/ry)**2 <= 1

def segment(p, q, w):
    p, q = np.array(p, float), np.array(q, float)
    d = q - p
    t = np.clip(((xx - p[0])*d[0] + (yy - p[1])*d[1]) / (d @ d), 0, 1)
    px, py = p[0] + t*d[0], p[1] + t*d[1]
    return (xx - px)**2 + (yy - py)**2 <= (w/2)**2

def polyline(pts, w):
    m = np.zeros_like(xx, bool)
    for a, b in zip(pts[:-1], pts[1:]):
        m |= segment(a, b, w)
    return m

def arc(c, R, a0, a1, ep):
    """arc de cercle, angles en degrés (0 = arrière, 90 = haut, 180 = avant, 270 = bas)"""
    r = np.hypot(xx - c[0], yy - c[1])
    ang = np.degrees(np.arctan2(yy - c[1], xx - c[0])) % 360
    return (np.abs(r - R) <= ep/2) & (ang >= a0) & (ang <= a1)


def main_avec_doigts_sur_levier():
    m = disk(BAR, R_BAR)
    m |= ellipse((236, 146), 30, 22)                   # paume au-dessus / derrière le guidon
    m |= arc(BAR, 18, 200, 330, 13)                    # annulaire + auriculaire enroulés sous la poignée
    m |= segment((250, 150), (330, 190), 44)           # poignet / avant-bras vers le cycliste
    m |= polyline([(228, 158), (198, 150), (186, 132), TIP], 15)  # index + majeur jusqu'au levier
    m |= segment((196, 142), (199, 100), 5)            # lame du levier de frein
    return m


def coque_B():   # écran classique : couvre le haut et l'avant, s'arrête à hauteur du levier
    return arc(BAR, R_SHELL, 75, 200, EP)

def coque_C():   # cuillère : descend sous les doigts et revient vers l'arrière, arête vive
    s = arc(BAR, R_SHELL, 75, 270, EP)
    s |= segment((220, BAR[1] - R_SHELL), (252, BAR[1] - R_SHELL + 2), EP)
    return s

def coque_D():   # cuillère avec lèvre relevée vers la main (referme le sillage)
    s = coque_C()
    s |= segment((252, BAR[1] - R_SHELL + 2), (262, BAR[1] - R_SHELL + 18), EP)
    return s


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    hand = main_avec_doigts_sur_levier()
    cases = {"A": hand, "B": hand | coque_B(), "C": hand | coque_C(), "D": hand | coque_D()}
    for k, m in cases.items():
        m[:, :2] = False
        m.astype(np.uint8).tofile(f"{out}/mask{k}.bin")
    # zone de mesure : fluide à moins de 9 mm du bout des doigts
    probe = disk(TIP, 9) & ~hand
    probe.astype(np.uint8).tofile(f"{out}/probe.bin")
    json.dump({"NX": NX, "NY": NY, "TIP": TIP, "BAR": BAR}, open(f"{out}/geom.json", "w"))
    print("ok", {k: int(v.sum()) for k, v in cases.items()}, "probe", int(probe.sum()))


# --- variante E : coque qui part des jointures, dans l'alignement du dos de la main ---
def coque_E(jeu=0):
    pts = [(224, 167 + jeu), (200, 172 + jeu), (178, 167 + jeu), (163, 148), (158, 120),
           (162, 95), (178, 76), (205, 68), (252, 70)]
    return polyline(pts, EP)

if __name__ == "__main__":
    hand = main_avec_doigts_sur_levier()
    for k, j in (("E1", 0), ("E2", 6)):
        m = hand | coque_E(j); m[:, :2] = False
        m.astype(np.uint8).tofile(f"{out}/mask{k}.bin")
    print("E ok")


# --- variante F : coque E coupée à l'avant, à hauteur du dessus des doigts (partie haute supprimée) ---
def coque_F(y_coupe=162):
    pts = [(178, 167), (163, 148), (158, 120), (162, 95), (178, 76), (205, 68), (252, 70)]
    (xa, ya), (xb, yb) = pts[0], pts[1]
    t = (ya - y_coupe) / (ya - yb)
    return polyline([(xa + t * (xb - xa), y_coupe)] + pts[1:], EP)

if __name__ == "__main__":
    m = main_avec_doigts_sur_levier() | coque_F(); m[:, :2] = False
    m.astype(np.uint8).tofile(f"{out}/maskF.bin")
    print("F ok")


# --- variante G : chevron compact en V (croquis), seulement pour le bout des doigts ---
G_PTS = [(176, 159), (133, 127), (182, 89), (215, 82), (243, 96)]
def coque_G(pts=G_PTS):
    return polyline(pts, EP)

if __name__ == "__main__":
    m = main_avec_doigts_sur_levier() | coque_G(); m[:, :2] = False
    m.astype(np.uint8).tofile(f"{out}/maskG.bin")
    print("G ok")


# --- variantes allégées du chevron ---
G2_PTS = [(176, 159), (133, 127), (182, 89), (205, 84)]            # sans la remontée arrière
G3_PTS = [(178, 158), (150, 125), (182, 93), (208, 89)]            # V plus petit, pointe à 35 mm
if __name__ == "__main__":
    for k, p in (("G2", G2_PTS), ("G3", G3_PTS)):
        m = main_avec_doigts_sur_levier() | coque_G(p); m[:, :2] = False
        m.astype(np.uint8).tofile(f"{out}/mask{k}.bin")

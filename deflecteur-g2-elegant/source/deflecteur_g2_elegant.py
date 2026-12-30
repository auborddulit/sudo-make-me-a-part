"""Déflecteur de bout des doigts pour guidon droit, profil G2, version « élégante » (version finale).
Coque en V devant l'index et le majeur posés sur le levier, flèche et bombé, épaisseur en profil d'aile,
nez courbe côté embout qui devient une arête vive côté potence, flasque bombé à trois traverses,
joue en retrait côté potence, équerre pliée à section profilée jusqu'à une selle fixée au serflex.

Utilisation : pip install manifold3d trimesh numpy scipy matplotlib
              python3 deflecteur_g2_elegant.py   ->  deflecteur_G2_elegant.stl (environ 6 minutes)
Repère du modèle : axe du guidon = Y (y = 0 au bout du guidon, y > 0 vers la potence), x < 0 vers l'avant,
z vers le haut, en mm. Le fichier produit est dans ce repère ; export/deflecteur.stl est le même, déjà
posé sur le flasque pour l'impression. Même pièce à gauche et à droite.
MOTIF_FLASQUE = "forces" a besoin de topo_flasque_A.npz dans le même dossier (produit par topo_flasque_A.py)."""
import numpy as np
import manifold3d as mf
import trimesh
from scipy.spatial import Voronoi

# ---------------- paramètres ----------------
D_GUIDON = 22.2
LARGEUR = 130              # largeur couverte depuis le bout du guidon
EP_NEZ, EP_BORD = 3.2, 1.9 # épaisseur : au nez du V / aux bords libres (profil d'aile)
BOMBE = 0.05               # bombé latéral au milieu de la largeur
FLECHE, L_FLECHE = 0.85, 0.7   # taille du profil côté embout / fraction de largeur pour la flèche
PROFIL = [(-44, 29), (-87, -3), (-38, -41), (-15, -46)]   # G2 (x, z) autour de l'axe du guidon
RAYONS = [12, 10]          # nez du V, coude du bas
R_NEZ_EMBOUT, R_NEZ_DOIGTS = 16, 0.3   # nez : courbe douce côté embout, arête vive côté potence
ZONE_VIVE = 125            # longueur (mm, depuis le bord côté potence) sur laquelle l'arête redevient courbe
DEPART_VIF = 1.5           # > 1 : l'arête quitte vite l'angle vif puis rejoint la courbe en douceur
EP_NEZ_VIF = 2.1           # épaisseur au nez là où il est en arête (plus fin = arête plus nette)
# bords libres en courbe tendue : raccourcissement (mm, le long du profil) côté embout -> 0 côté doigts
RECUL_HAUT, RECUL_BAS = 9, 7
R_ARR, R_CONGE = 0.9, 4.0
# flasque d'embout
EP_FLASQUE = 4.0
D_VIS, D_TETE, H_TETE = 6.5, 12.5, 2.0
ENTRETOISE, D_ENTRETOISE = 6.0, 26.0   # entretoise en cône : de D_ENTRETOISE (flasque) à D_POIGNEE (bout de poignée)
D_POIGNEE = 32.0
CADRE = 3.2                # largeur du cadre
LISSAGE = 1.1              # lissage du dessin issu des efforts
SEUIL_PETITS = 0.82        # seuil pour faire apparaître les petits trous près de la vis
MOTIF_FLASQUE = "traverses"   # "traverses" : 3 traverses en éventail, 3 fenêtres ; "forces" : dessin optimisé (topo_flasque_A.npz) ; "cellules"
L_TRAVERSE = (6.0, 5.5)   # largeur de la traverse vers le nez / des traverses haut et bas
MARGE_FENETRE = 5.0        # largeur du cadre autour des fenêtres
R_FENETRE = 3.0            # arrondi des coins de fenêtres
DOME = 1.6                 # bombé du flasque vers l'extérieur
PAS_MIN, PAS_MAX = 8.5, 19 # taille des cellules : près de la vis / vers le nez (dégradé)
BRIN_VIS, BRIN_NEZ = 2.6, 1.8  # largeur des brins : près de la vis / vers le nez
GRAINE = 3                 # change le motif
LEVRE, LEVRE_EXT = 0.8, 1.2   # arrondi des bords de cellules : face intérieure / face extérieure
# joue côté potence
EP_JOUE = 2.6
RETRAIT_JOUE = 2.0         # la joue est en retrait : le bord de coque dépasse
JEU_MAIN = 12
DOIGTS_LEVIER = [(8, 28), (-22, 20), (-34, 2), (-36, -14), (-24, 12), (-21, -30), (-12, 12), (-10, -26)]
# attache collier
DY_COLLIER, L_COLLIER, EP_SELLE = 25, 14, 3.0
EVASE = 1.3                # bords de selle évasés
GORGE = (5.8, 1.3)         # gorge du collier serflex (largeur, profondeur) pour qu'il affleure
FENTE = (5.5, 2.4)
SEG = 48
# --------------------------------------------


def arrondir(pts, rayons, n=14):
    pts = [np.array(p, float) for p in pts]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        u1, u2 = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        th = np.arccos(np.clip(u1 @ u2, -1, 1)) / 2
        r = rayons[i - 1]
        bis = (u1 + u2) / np.linalg.norm(u1 + u2)
        ctr = b + bis * r / np.sin(th)
        p1, p2 = b + u1 * r / np.tan(th), b + u2 * r / np.tan(th)
        a1, a2 = np.arctan2(*(p1 - ctr)[::-1]), np.arctan2(*(p2 - ctr)[::-1])
        da = (a2 - a1 + np.pi) % (2 * np.pi) - np.pi
        out += [ctr + r * np.array([np.cos(a1 + da * k / n), np.sin(a1 + da * k / n)]) for k in range(n + 1)]
    out.append(pts[-1])
    return np.array(out)


def oriente(c):
    aire = 0.5 * np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1])
    return c if aire > 0 else c[::-1]


def plaque_y(cs, y0, ep):
    return mf.Manifold.extrude(cs, ep).rotate((90, 0, 0)).translate((0, y0 + ep, 0))


def cyl_y(x, z, r, y0, h):
    return mf.Manifold.cylinder(h, r, r, SEG).rotate((-90, 0, 0)).translate((x, y0, z))


def echelle(y):
    t = np.clip(y / LARGEUR, 0, 1)
    u = np.clip(t / L_FLECHE, 0, 1)
    return (FLECHE + (1 - FLECHE) * u * u * (3 - 2 * u)) * (1 + BOMBE * np.sin(np.pi * t))


# ---------- ligne de profil ----------
base = arrondir(PROFIL, RAYONS)
s_base = np.r_[0, np.cumsum(np.linalg.norm(np.diff(base, axis=0), axis=1))]
S = s_base[-1]
s_nez = s_base[int(np.argmin(base[:, 0]))]
pt = lambda s: np.stack([np.interp(s, s_base, base[:, 0]), np.interp(s, s_base, base[:, 1])], 1)


M_PROF = 400
def _profil_norm(rn):
    b = arrondir(PROFIL, [rn, RAYONS[1]])
    sb = np.r_[0, np.cumsum(np.linalg.norm(np.diff(b, axis=0), axis=1))]
    u = np.linspace(0, 1, M_PROF) * sb[-1]
    return np.stack([np.interp(u, sb, b[:, 0]), np.interp(u, sb, b[:, 1])], 1)
_PA, _PB = _profil_norm(R_NEZ_EMBOUT), _profil_norm(R_NEZ_DOIGTS)

def lisse_fleche(y):
    u = np.clip(np.clip(y / LARGEUR, 0, 1) / L_FLECHE, 0, 1)
    return u * u * (3 - 2 * u)

def w_vif(y):
    """1 au bord côté potence (arête vive) -> 0 au-delà de ZONE_VIVE (courbe)"""
    u = np.clip((LARGEUR - y) / ZONE_VIVE, 0, 1)
    return (1 - u) ** DEPART_VIF

def profil_y(y):
    """profil de base à la position y (rayon de nez variable), avec abscisse curviligne"""
    w = w_vif(y)
    b = (1 - w) * _PA + w * _PB
    sb = np.r_[0, np.cumsum(np.linalg.norm(np.diff(b, axis=0), axis=1))]
    return b, sb

def tranche(y, K=140):
    """ligne de profil et épaisseur (âme) à la position y : bords qui suivent la même loi que la flèche, épaisseur en aile"""
    b, sb = profil_y(y)
    Sy = sb[-1]
    s_nez = sb[int(np.argmin(b[:, 0]))]
    recul = 1 - lisse_fleche(y)                        # même loi que la flèche : toutes les lignes fuient ensemble
    s0, s1 = RECUL_HAUT * recul, Sy - RECUL_BAS * recul
    s = np.linspace(s0, s1, K)
    pt = lambda q: np.stack([np.interp(q, sb, b[:, 0]), np.interp(q, sb, b[:, 1])], 1)
    u = np.where(s < s_nez, (s_nez - s) / (s_nez - s0), (s - s_nez) / (s1 - s_nez))
    w = 0.5 + 0.5 * np.cos(np.pi * np.clip(u, 0, 1)) ** 1.0
    w = w ** 1.3
    ep_nez = EP_NEZ + (EP_NEZ_VIF - EP_NEZ) * w_vif(y)
    ame = (EP_BORD - 2 * R_ARR) + (ep_nez - EP_BORD) * w
    return pt(s) * echelle(y), np.maximum(ame, 0.08) * echelle(y) ** 0


def boucle(l, ep):
    d = np.gradient(l, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    g, dr = l + n * ep[:, None] / 2, l - n * ep[:, None] / 2
    def bout(c, n0, e):
        a0 = np.arctan2(n0[1], n0[0])
        return np.array([c + e / 2 * np.array([np.cos(a0 - np.pi * k / 8), np.sin(a0 - np.pi * k / 8)]) for k in range(1, 8)])
    return np.vstack([g, bout(l[-1], n[-1], ep[-1]), dr[::-1], bout(l[0], -n[0], ep[0])])


def coque_loft(ny=90, K=140):
    """coque construite tranche par tranche (flèche, bombé, bords en courbe, épaisseur en aile)"""
    ys = np.linspace(0, LARGEUR, ny)
    N = 2 * K + 14
    V = []
    for y in ys:
        l, e = tranche(y, K)
        b = boucle(l, e)
        V.append(np.column_stack([b[:, 0], np.full(N, y), b[:, 1]]))
    V = np.vstack(V)
    F = []
    for i in range(ny - 1):
        for j in range(N):
            a, b_, c, d = i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j
            F += [(a, b_, c), (a, c, d)]
    def bouchon(off, sens):
        Lp = lambda j: off + j
        Rp = lambda j: off + K + 7 + (K - 1 - j)
        tri = []
        for j in range(K - 1):
            tri += [(Lp(j), Lp(j + 1), Rp(j + 1)), (Lp(j), Rp(j + 1), Rp(j))]
        c1 = [off + K + k for k in range(7)] + [Rp(K - 1)]
        tri += [(Lp(K - 1), c1[k], c1[k + 1]) for k in range(len(c1) - 1)]
        c0 = [off + 2 * K + 7 + k for k in range(7)] + [Lp(0)]
        tri += [(Rp(0), c0[k], c0[k + 1]) for k in range(len(c0) - 1)]
        return [t[::-1] if sens else t for t in tri]
    F += bouchon(0, True) + bouchon((ny - 1) * N, False)
    F = np.array(F)
    tm = trimesh.Trimesh(V, F, process=True)
    if tm.volume < 0:
        tm.invert()
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))


coque = coque_loft()

# ---------- flasque : cadre qui prolonge les bords de la coque, cellules en dégradé ----------
l0, e0 = tranche(0.0)
r_boss = D_TETE / 2 + 3
zone = mf.CrossSection.batch_hull([mf.CrossSection.circle(1.6, 24).translate(tuple(p)) for p in l0[::5]]
                                  + [mf.CrossSection.circle(r_boss, SEG)])
flasque = plaque_y(zone.offset(-R_ARR, mf.JoinType.Round), -EP_FLASQUE + R_ARR, EP_FLASQUE - 2 * R_ARR)
if ENTRETOISE > 0:
    flasque += mf.Manifold.cylinder(ENTRETOISE - R_ARR, D_ENTRETOISE / 2 - R_ARR, D_POIGNEE / 2 - R_ARR, SEG).rotate((-90, 0, 0))

interieur = zone.offset(-CADRE, mf.JoinType.Round) - mf.CrossSection.circle(r_boss + BRIN_VIS, SEG)
(xmin, zmin), (xmax, zmax) = interieur.bounds()[:2], interieur.bounds()[2:]
dmax = np.hypot(xmin, zmin if abs(zmin) > abs(zmax) else zmax)
pas = lambda p: PAS_MIN + (PAS_MAX - PAS_MIN) * np.clip(np.hypot(*p) / dmax, 0, 1) ** 0.9
dans = lambda p: (mf.CrossSection.circle(0.1, 8).translate(tuple(p)) - interieur).area() < 1e-9
rng = np.random.default_rng(GRAINE)
graines = []
for _ in range(6000):                       # tirage de Poisson à pas variable : cellules en dégradé
    p = rng.uniform((xmin, zmin), (xmax, zmax))
    if dans(p) and all(np.hypot(*(p - q)) > 0.5 * (pas(p) + pas(q)) for q in graines):
        graines.append(p)
graines = np.array(graines)
bord = np.array([[xmin - 80, zmin - 80], [xmax + 80, zmin - 80], [xmax + 80, zmax + 80], [xmin - 80, zmax + 80]])
vor = Voronoi(np.vstack([graines, bord]))
alveoles = []
for i, g in enumerate(graines):
    poly = vor.vertices[vor.regions[vor.point_region[i]]]
    c = poly.mean(0)
    poly = poly[np.argsort(np.arctan2(poly[:, 1] - c[1], poly[:, 0] - c[0]))]
    cel = mf.CrossSection([oriente(poly)]) ^ interieur
    brin = BRIN_VIS + (BRIN_NEZ - BRIN_VIS) * np.clip(np.hypot(*g) / dmax, 0, 1)
    rr = 0.18 * pas(g)
    h = cel.offset(-brin / 2, mf.JoinType.Miter).offset(-rr, mf.JoinType.Round).offset(rr, mf.JoinType.Round)
    if h.area() > 10:
        alveoles.append(h)

if MOTIF_FLASQUE == "forces":
    # dessin qui suit les efforts : tout ce qui n'est pas matière utile dans l'optimisation est évidé
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as _plt
    from matplotlib.path import Path as _Path
    from scipy.ndimage import gaussian_filter
    _d = np.load("topo_flasque_A.npz")
    _rho, _x0, _z0, _h, _dom = _d["rho"], float(_d["x0"]), float(_d["z0"]), float(_d["h"]), _d["dom"]
    _nz, _nx = _rho.shape
    _xc = _x0 + _h * (np.arange(_nx) + 0.5); _zc = _z0 + _h * (np.arange(_nz) + 0.5)
    _phi = np.where(_dom, _rho, 0.0)
    _phi = np.pad(_phi, 3)                                   # pour fermer toutes les boucles
    _xc = np.r_[_xc[0] - _h * np.arange(3, 0, -1), _xc, _xc[-1] + _h * np.arange(1, 4)]
    _zc = np.r_[_zc[0] - _h * np.arange(3, 0, -1), _zc, _zc[-1] + _h * np.arange(1, 4)]
    _phi_fin = gaussian_filter(_phi, 0.9)
    _phi = gaussian_filter(_phi, LISSAGE)
    _cs = _plt.contour(_xc, _zc, _phi, levels=[0.5]); _plt.close("all")
    boucles = []
    for _s in _cs.allsegs[0]:
        _s = np.array(_s)
        if len(_s) < 8: continue
        for _ in range(10):
            _s = 0.25 * np.roll(_s, 1, 0) + 0.5 * _s + 0.25 * np.roll(_s, -1, 0)
        boucles.append(_s)
    _aire = lambda c: abs(0.5 * np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]))
    def _profondeur(i):
        return sum(_Path(boucles[j]).contains_point(boucles[i][0]) for j in range(len(boucles)) if j != i and _aire(boucles[j]) > _aire(boucles[i]))
    S_forces = mf.CrossSection()
    for i, c in enumerate(boucles):
        cs_ = mf.CrossSection([oriente(c.copy())])
        S_forces = S_forces + cs_ if _profondeur(i) % 2 == 0 else S_forces - cs_
    S_forces = S_forces - mf.CrossSection.circle(r_boss + 0.8, SEG)          # le moyeu est traité à part (croissant conservé)
    S_forces = S_forces.offset(1.2, mf.JoinType.Round).offset(-1.2, mf.JoinType.Round).offset(-0.6, mf.JoinType.Round).offset(0.6, mf.JoinType.Round)
    S_forces = S_forces + mf.CrossSection.circle(r_boss, SEG)
    # petits trous près de la vis : zones de densité intermédiaire dans la partie pleine
    _cs2 = _plt.contour(_xc, _zc, _phi_fin, levels=[SEUIL_PETITS]); _plt.close("all")
    petits = []
    for _s in _cs2.allsegs[0]:
        _s = np.array(_s)
        if len(_s) < 6 or np.linalg.norm(_s[0] - _s[-1]) > 0.5: continue
        for _ in range(6):
            _s = 0.25 * np.roll(_s, 1, 0) + 0.5 * _s + 0.25 * np.roll(_s, -1, 0)
        c_ = mf.CrossSection([oriente(_s.copy())])
        ctr = _s.mean(0)
        if not (-42 < ctr[0] < -6) or np.hypot(*ctr) < r_boss + 3 or not (2.5 < c_.area() < 60): continue
        if (c_ - S_forces.offset(-1.6, mf.JoinType.Round)).area() > 0.05 * c_.area(): continue   # entièrement dans la matière
        petits.append(c_.offset(0.25, mf.JoinType.Round))
    for c_ in petits:
        S_forces = S_forces - c_
    print(len(petits), "petits trous près de la vis")
    bande = mf.CrossSection([oriente(l0.copy())]).offset(0.01) ^ mf.CrossSection()  # (vide)
    _l = l0
    _dd = np.gradient(_l, axis=0); _nn = np.stack([-_dd[:, 1], _dd[:, 0]], 1); _nn /= np.linalg.norm(_nn, axis=1, keepdims=True)
    bande = mf.CrossSection([oriente(np.vstack([_l + _nn * 3.0, (_l - _nn * 3.0)[::-1]]))])
    a_evider = (zone.offset(4, mf.JoinType.Round) - S_forces - bande).offset(-0.4, mf.JoinType.Round).offset(0.4, mf.JoinType.Round)
    alveoles = [c for c in a_evider.decompose() if c.area() > 4]

if MOTIF_FLASQUE == "traverses":
    def _bras(a, b, w):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a; n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * w / 2
        return mf.CrossSection([oriente(np.array([a + n, b + n, b - n, a - n]))])
    _i = int(np.argmin(l0[:, 0]))
    _o = np.zeros(2)
    _fen = zone.offset(-MARGE_FENETRE, mf.JoinType.Round) - mf.CrossSection.circle(16.5, SEG)
    for _b in (_bras(_o, l0[_i], L_TRAVERSE[0]), _bras(_o, l0[int(_i * 0.40)], L_TRAVERSE[1]),
               _bras(_o, l0[_i + int((len(l0) - _i) * 0.42)], L_TRAVERSE[1])):
        _fen = _fen - _b
    _fen = _fen.offset(-R_FENETRE, mf.JoinType.Round).offset(R_FENETRE, mf.JoinType.Round)
    alveoles = [c for c in _fen.decompose() if c.area() > 15]

(cx0, cz0) = np.array(interieur.bounds()).reshape(2, 2).mean(0)
ax0, az0 = (xmax - xmin) / 2 + 4, (zmax - zmin) / 2 + 4
def bomber_flasque(v):
    v = np.array(v, float)
    q = ((v[:, 0] - cx0) / ax0) ** 2 + ((v[:, 2] - cz0) / az0) ** 2
    b = np.where(q < 1, (1 - q) ** 2, 0.0)
    v[:, 1] = np.where(v[:, 1] < 0.5, v[:, 1] - DOME * b, v[:, 1])
    return v

def emporte_piece(h):
    morceaux = [plaque_y(h, -EP_FLASQUE - 0.5 - DOME, EP_FLASQUE + 1 + DOME)]
    for L_, ext in ((LEVRE_EXT, True), (LEVRE, False)):
        for k in range(int(round(L_ / 0.2))):
            z = (k + 0.5) * 0.2
            e = L_ * (1 - np.sqrt(max(0.0, 1 - ((L_ - z) / L_) ** 2)))
            hk = h.offset(e, mf.JoinType.Round)
            morceaux.append(plaque_y(hk, -EP_FLASQUE - 0.5 - DOME, 0.5 + z + 0.1 + DOME) if ext else plaque_y(hk, -z - 0.1, z + 0.6))
    return mf.Manifold.batch_boolean(morceaux, mf.OpType.Add)

flasque = flasque.refine_to_length(1.5).warp_batch(bomber_flasque)

# ---------- joue côté potence ----------
lL, eL = tranche(LARGEUR - RETRAIT_JOUE)
cs_v = mf.CrossSection([oriente(lL.copy())]).offset(0.4, mf.JoinType.Round)
cs_dl = mf.CrossSection.batch_hull([mf.CrossSection.circle(1, 16).translate(p) for p in DOIGTS_LEVIER])
cs_joue = (cs_v - cs_dl.offset(JEU_MAIN + R_ARR, mf.JoinType.Round)).offset(-3, mf.JoinType.Round).offset(3, mf.JoinType.Round)
joue = plaque_y(cs_joue, LARGEUR - RETRAIT_JOUE - EP_JOUE + R_ARR, EP_JOUE - 2 * R_ARR)

# ---------- lame du collier : prolonge le bord de la lèvre ----------
bz = lambda t, P: ((1 - t) ** 3)[:, None] * P[0] + (3 * (1 - t) ** 2 * t)[:, None] * P[1] + (3 * (1 - t) * t ** 2)[:, None] * P[2] + (t ** 3)[:, None] * P[3]
rs_in = D_GUIDON / 2 + 0.25
rs_out = rs_in + EP_SELLE
y_s = LARGEUR + DY_COLLIER
fin = lL[-1]
tan_levre = (lL[-1] - lL[-8]) / np.linalg.norm(lL[-1] - lL[-8])
Q = np.array([[fin[0] - 9 * tan_levre[0], LARGEUR - 34, fin[1] - 9 * tan_levre[1]],
              [fin[0] + 8 * tan_levre[0], LARGEUR - 6, fin[1] + 8 * tan_levre[1]],
              [3, y_s - 12, -rs_out - 9], [0, y_s + L_COLLIER / 2, -rs_out - 2.8]])
nb = 30
arc = bz(np.linspace(0, 1, nb), Q)
tt = np.linspace(0, 1, nb)
larg = 16 - 17 * tt + 13 * tt ** 2
epais = 1.9 + 2.6 * np.sin(np.pi * np.clip(tt * 1.6, 0, 0.5)) - 0.5 * np.sin(np.pi * tt) + 0.6 * tt
def ellipsoide(c, T, a, b, e):
    T = T / np.linalg.norm(T)
    W = np.array([1.0, 0, 0]) - T[0] * T; W /= np.linalg.norm(W)
    N = np.cross(T, W)
    R = np.stack([T * a, W * b, N * e], 1)
    return mf.Manifold.sphere(1, 20).transform(np.hstack([R, c[:, None]]).tolist())
tg = np.gradient(arc, axis=0)
lame = [ellipsoide(arc[k], tg[k], 2.4, larg[k] / 2, epais[k] / 2) for k in range(nb)]
bras = mf.Manifold.batch_boolean([mf.Manifold.hull(lame[k] + lame[k + 1]) for k in range(nb - 1)], mf.OpType.Add)
socle = mf.Manifold.batch_hull([mf.Manifold.sphere(2.4, 24).scale((1.5, 1, 1)).translate((0, y_s + sy, -rs_out - 1.2))
                                for sy in (3.0, L_COLLIER - 3.0)] + [mf.Manifold.sphere(2.6, 24).translate(tuple(arc[-4]))])
yy_ = np.linspace(0, L_COLLIER - 2 * R_ARR, 25)
r_ext = rs_out - R_ARR + EVASE * (1 - np.sin(np.pi * yy_ / yy_[-1])) ** 2
prof_selle = np.vstack([np.column_stack([np.full(25, rs_in + R_ARR), yy_]), np.column_stack([r_ext[::-1], yy_[::-1]])])
selle = mf.Manifold.revolve(mf.CrossSection([oriente(prof_selle.copy())]).translate((0, R_ARR)), SEG, 360)
selle = selle.rotate((-90, 0, 0)).translate((0, y_s, 0)).trim_by_plane((0, 0, -1), 2)


# ---------- équerre pliée profilée (remplace la lame organique) ----------
BRAS = "equerre"           # "equerre" : patte pliée à section en profil d'aile ; "lame" : lame organique
CORDE_PATTE, EPAIS_PATTE = 14.0, 3.4   # section de la patte (sens du vent) ; l'arrondi général s'ajoute ensuite
R_PLI = 7.0
L_NAISSANCE = 22.0         # longueur sur laquelle la patte naît sous la lèvre
def profil_aile(n=48, CORDE=14.0, EPAIS=3.4):
    """profil NACA symétrique, bord d'attaque vers l'avant (x négatif), bord de fuite fin"""
    t = EPAIS / CORDE
    b = (1 - np.cos(np.linspace(0, np.pi, n))) / 2
    yt = 5 * t * (0.2969 * np.sqrt(b) - 0.1260 * b - 0.3516 * b ** 2 + 0.2843 * b ** 3 - 0.1036 * b ** 4)
    yt[-1] = 0.15 / CORDE                                    # bord de fuite de 0,3 mm (imprimable)
    up = np.column_stack([b * CORDE - CORDE / 2, yt * CORDE])
    lo = np.column_stack([b * CORDE - CORDE / 2, -yt * CORDE])[::-1][1:-1]
    return np.vstack([up, lo])

def chemin_plie(pts, r):
    """polyligne 3D dont les coins sont arrondis (plis)"""
    pts = [np.asarray(p, float) for p in pts]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        u1, u2 = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        p1, p2 = b + u1 * r, b + u2 * r
        t = np.linspace(0, 1, 14)[:, None]
        out += list((1 - t) ** 2 * p1 + 2 * (1 - t) * t * b + t ** 2 * p2)
    out.append(pts[-1])
    # rééchantillonnage régulier
    P = np.array(out); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = np.linspace(0, s[-1], int(s[-1] / 1.0) + 2)
    return np.column_stack([np.interp(q, s, P[:, k]) for k in range(3)])

def balayage(chemin, sec, x_corde=np.array([1.0, 0, 0]), incl=None):
    T = np.gradient(chemin, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    V = []
    for k, (p, t) in enumerate(zip(chemin, T)):
        cd = x_corde - (x_corde @ t) * t; cd /= np.linalg.norm(cd)
        nn = np.cross(t, cd)
        if incl is not None:                                  # incidence locale de la corde (degrés)
            a = np.radians(incl[k]); cd, nn = cd * np.cos(a) + nn * np.sin(a), -cd * np.sin(a) + nn * np.cos(a)
        V.append(p + np.outer(sec[:, 0], cd) + np.outer(sec[:, 1], nn))
    V = np.vstack(V); M = len(sec); K = len(chemin)
    F = []
    for i in range(K - 1):
        for j in range(M):
            a, b, c, d = i * M + j, i * M + (j + 1) % M, (i + 1) * M + (j + 1) % M, (i + 1) * M + j
            F += [(a, b, c), (a, c, d)]
    c0 = len(V); c1 = c0 + 1
    V = np.vstack([V, chemin[0] , chemin[-1]])
    F += [(c0, (j + 1) % M, j) for j in range(M)]
    F += [(c1, (K - 1) * M + j, (K - 1) * M + (j + 1) % M) for j in range(M)]
    tm = trimesh.Trimesh(V, np.array(F), process=True); trimesh.repair.fix_normals(tm)
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))


if BRAS == "equerre":
    sec_p = profil_aile(CORDE=CORDE_PATTE - 2 * R_ARR, EPAIS=EPAIS_PATTE - 2 * R_ARR)
    # jonction soignée avec la lèvre : la patte naît sous la lèvre, à plat contre elle, bord de fuite aligné sur le bord
    # de la lèvre, puis prend son épaisseur et son incidence progressivement (pas de marche ni de pièce rapportée)
    xc_p = fin[0] - CORDE_PATTE / 2 + 0.5                   # bord de fuite de la patte au ras du bord de la lèvre
    _bt = lL[lL[:, 0] > xc_p - CORDE_PATTE / 2 - 2]
    _o = np.argsort(_bt[:, 0])
    z_levre = float(np.interp(xc_p, _bt[_o, 0], _bt[_o, 1]))   # ligne moyenne de la lèvre au droit de la patte
    _sel = (lL[:, 0] > xc_p - CORDE_PATTE / 2) & (lL[:, 0] < xc_p + CORDE_PATTE / 2)
    a_levre = np.degrees(np.arctan(np.polyfit(lL[_sel, 0], lL[_sel, 1], 1)[0]))   # pente moyenne de la lèvre sous la patte
    z_p = z_levre - EPAIS_PATTE / 2 + 0.6                    # dessus de la patte noyé de 0,6 mm dans la lèvre
    ch_p = chemin_plie([[xc_p, LARGEUR - 34, z_p], [xc_p, y_s - 4, z_p], [-2.0, y_s + L_COLLIER / 2, -rs_in - 3.2]], R_PLI)
    s_p = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ch_p, axis=0), axis=1))]
    nais = np.clip(s_p / L_NAISSANCE, 0, 1); nais = nais * nais * (3 - 2 * nais)
    incl_p = np.interp(s_p, [0, L_NAISSANCE, s_p[-1] * 0.55, s_p[-1]], [-a_levre, 8, 4, 0])   # > 0 : le bord de fuite plonge, comme l'air sous la lèvre
    ep_k = 0.08 + (1 - 0.08) * nais                          # épaisseur relative : presque nulle à la naissance
    T_ = np.gradient(ch_p, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True)
    V = []
    def _ref_levre(y):
        l_, _ = tranche(min(y, LARGEUR - RETRAIT_JOUE))
        b_ = l_[l_[:, 0] > xc_p - CORDE_PATTE / 2 - 2]; o_ = np.argsort(b_[:, 0])
        return np.array([0.0, 0.0, float(np.interp(xc_p, b_[o_, 0], b_[o_, 1]))])
    _z_ref = _ref_levre(LARGEUR - RETRAIT_JOUE)
    for k, (pk, tk) in enumerate(zip(ch_p, T_)):
        if pk[1] < LARGEUR - RETRAIT_JOUE:                   # suit la lèvre (flèche et bombé) tant qu'elle est dessous
            pk = pk + (_ref_levre(pk[1]) - _z_ref)
        cd = np.array([1.0, 0, 0]) - tk[0] * tk; cd /= np.linalg.norm(cd)
        nn = np.cross(tk, cd)
        aa = np.radians(incl_p[k]); cd, nn = cd * np.cos(aa) + nn * np.sin(aa), -cd * np.sin(aa) + nn * np.cos(aa)
        c_k = 0.35 + 0.65 * nais[k]                           # la corde grandit depuis le bord de la lèvre vers l'avant
        sk = sec_p * [c_k, ep_k[k]]
        pk = pk + cd * (1 - c_k) * (CORDE_PATTE - 2 * R_ARR) / 2   # bord de fuite fixe, au ras du bord de la lèvre
        haut = -nn if nn[2] < 0 else nn                       # direction « vers la lèvre »
        decal = haut * (EPAIS_PATTE - 2 * R_ARR) * (1 - ep_k[k]) / 2   # le dessus reste collé à la lèvre pendant la naissance
        V.append(pk + decal + np.outer(sk[:, 0], cd) + np.outer(sk[:, 1], nn))
    V = np.vstack(V); M = len(sec_p); K = len(ch_p)
    F = [(i * M + j, i * M + (j + 1) % M, (i + 1) * M + (j + 1) % M) for i in range(K - 1) for j in range(M)] + \
        [(i * M + j, (i + 1) * M + (j + 1) % M, (i + 1) * M + j) for i in range(K - 1) for j in range(M)]
    c0_, c1_ = len(V), len(V) + 1
    V = np.vstack([V, V[:M].mean(0), V[-M:].mean(0)])
    F += [(c0_, (j + 1) % M, j) for j in range(M)] + [(c1_, (K - 1) * M + j, (K - 1) * M + (j + 1) % M) for j in range(M)]
    _tm = trimesh.Trimesh(V, np.array(F), process=True); trimesh.repair.fix_normals(_tm)
    bras = mf.Manifold(mf.Mesh(vert_properties=np.asarray(_tm.vertices, np.float32), tri_verts=np.asarray(_tm.faces, np.uint32)))
    socle = mf.Manifold.hull(mf.Manifold.sphere(1, 24).scale((CORDE_PATTE * 0.5, L_COLLIER / 2 - 0.5, EPAIS_PATTE * 0.8)).translate((-1.5, y_s + L_COLLIER / 2, -rs_out - 1.0))
                             + mf.Manifold.sphere(1, 24).scale((2, L_COLLIER / 2 - 0.5, 1.2)).translate((7.0, y_s + L_COLLIER / 2, -rs_out - 0.6)))

# ---------- assemblage, arrondis, perçages ----------
piece = mf.Manifold.batch_boolean([coque, flasque, joue, bras, socle, selle], mf.OpType.Add)
piece = piece.minkowski_sum(mf.Manifold.sphere(R_ARR + R_CONGE, 16)).minkowski_difference(mf.Manifold.sphere(R_CONGE, 16))
cellules = mf.Manifold.batch_boolean([emporte_piece(c) for c in alveoles], mf.OpType.Add).refine_to_length(1.5).warp_batch(bomber_flasque)
trous = [cyl_y(0, 0, D_VIS / 2, -EP_FLASQUE - 2, EP_FLASQUE + ENTRETOISE + 4),
         cyl_y(0, 0, D_TETE / 2, -EP_FLASQUE - 2, H_TETE + 2),
         cyl_y(0, 0, rs_in, y_s - 5, L_COLLIER + 10),
         mf.Manifold.cube((40, FENTE[0], FENTE[1])).translate((-20, y_s + (L_COLLIER - FENTE[0]) / 2, -rs_out - FENTE[1] + 0.3)),
         cellules,
         (mf.Manifold.revolve(mf.CrossSection.square((10, GORGE[0])).translate((rs_out + EVASE * 0 - GORGE[1], 0)), SEG, 360)
          .rotate((-90, 0, 0)).translate((0, y_s + (L_COLLIER - GORGE[0]) / 2, 0))
          - mf.Manifold.cube((2 * rs_in * np.sin(np.radians(32)), 60, 60)).translate((-rs_in * np.sin(np.radians(32)), y_s - 20, -60)))]
piece = piece - mf.Manifold.batch_boolean(trous, mf.OpType.Add)

m = piece.to_mesh()
tm = trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts)
_parts = tm.split(only_watertight=False)
tm = max(_parts, key=lambda q: abs(q.volume)) if len(_parts) > 1 else tm   # retire les éclats de surface sans volume
tm.export("deflecteur_G2_elegant.stl")
print(f"{len(alveoles)} cellules ; volume {piece.volume()/1000:.1f} cm3, étanche {tm.is_watertight}, {len(tm.split())} corps, "
      f"encombrement {np.round(tm.bounds, 1).tolist()}")

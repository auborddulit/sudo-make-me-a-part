// Petit couteau pliant : volume et empreinte en negatif (mm)
// Profil estime d'apres photo. Personnalisateur : Fenetre > Customizer.

/* [Piece a produire] */
piece = "empreinte"; // [couteau, empreinte]
position = "ferme"; // [ferme, ouvert]

/* [Manche] */
longueur_manche = 88;
largeur_manche = 16.9;
epaisseur_manche = 4.7;

/* [Lame] */
// partie de la lame qui depasse du manche, couteau ouvert
longueur_lame = 74.5;
// 1 = largeur relevee sur la photo
echelle_largeur_lame = 1.0;
epaisseur_lame = 2.7;
// 180 = lame alignee ; ajuster pour la faire rentrer ou sortir du manche
angle_fermeture = 180;

/* [Rivets et anneau] */
rivet_diametre = 4;
rivet_saillie = 0.6;
anneau = true;
anneau_longueur = 9;
anneau_largeur = 6;
anneau_epaisseur = 6.7;

/* [Empreinte] */
// jeu de chaque cote
jeu = 0.5;
// part de l'epaisseur du manche noyee dans le bloc (0.5 = demi-moule)
profondeur = 1.0; // [0.2:0.05:1.5]
marge = 6;
fond = 2.5;
rayon_coins = 4;
encoche_doigts = true;
encoche_diametre = 22;

/* [Qualite] */
$fn = 48;
pas = 10; // points par troncon de courbe

/* [Hidden] */
L0 = 88; W0 = 16.86; D0 = 74.5;
// Points releves : x le long du manche, y depuis le dos.
// Chaque sous-liste est une courbe ; un angle vif separe deux sous-listes.
contour_manche = [
  [[1.44, -0.52], [86.08, -0.26]],
  [[86.08, -0.26], [87.56, 3.49], [88.0, 7.07]],
  [[88.0, 7.07], [86.78, 10.04], [87.21, 13.28], [86.34, 15.72], [83.98, 16.86]],
  [[83.98, 16.86], [78.13, 15.55], [69.57, 14.5], [61.54, 15.02], [53.5, 16.07], [44.5, 16.16], [36.03, 15.55], [28.08, 15.29], [20.92, 13.71], [13.85, 13.63], [8.69, 14.24], [4.76, 15.55], [1.88, 15.11]],
  [[1.88, 15.11], [0.48, 10.74], [0.05, 5.94], [1.44, -0.52]]
];
contour_lame = [
  [[1.09, 0.52], [-9.13, 0.61], [-22.14, 1.22], [-32.88, 1.66], [-39.96, 2.79], [-47.56, 3.06], [-54.37, 2.36]],
  [[-54.37, 2.36], [-57.08, 3.67], [-60.83, 6.03], [-67.3, 8.65], [-73.41, 10.57]],
  [[-73.41, 10.57], [-68.61, 14.15], [-62.49, 15.9], [-54.46, 16.77], [-42.67, 16.51], [-31.57, 15.72], [-20.57, 14.85], [-6.77, 13.45]],
  [[-6.77, 13.45], [-3.89, 14.94]],
  [[-3.89, 14.94], [0.74, 13.1]],
  [[0.74, 13.1], [5.9, 8.47], [1.09, 0.52]]
];
pivot0 = [5.9, 8.47];
rivet0 = [82.85, 8.73];

kx = longueur_manche / L0; ky = largeur_manche / W0;
pivot = [pivot0[0]*kx, pivot0[1]*ky];
rivet = [rivet0[0]*kx, rivet0[1]*ky];
Tm = epaisseur_manche;

function cr(a,b,c,d,t) = 0.5*(2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t*t*t);
function courbe(p) = let(n=len(p)) n==2 ? [p[0]] :
  [for (i=[0:n-2], k=[0:pas-1]) let(
     a = i==0 ? 2*p[0]-p[1] : p[i-1], d = i==n-2 ? 2*p[n-1]-p[n-2] : p[i+2])
     cr(a,p[i],p[i+1],d,k/pas)];
function trace(s) = [for (c=s) each courbe(c)];

module manche2d() scale([kx,ky]) polygon(trace(contour_manche));
// lame ouverte, centree sur le pivot ; seule la partie hors manche suit longueur_lame
function kl(x) = x < 0 ? x*longueur_lame/D0 : x*kx;
module lame2d() polygon([for (q=trace(contour_lame))
   [kl(q[0]) - pivot[0], (q[1]-pivot0[1])*ky*echelle_largeur_lame]]);
module lame_placee2d() translate(pivot)
   rotate(position=="ferme" ? angle_fermeture : 0) lame2d();
module anneau2d() hull() {
  translate(rivet) circle(d=anneau_largeur);
  translate([longueur_manche+anneau_longueur-anneau_largeur/2, rivet[1]]) circle(d=anneau_largeur);
}

// j = jeu ; haut = 0 : piece normale, sinon prolongee vers le haut (demoulage)
module bloc_z(e, j, haut) translate([0,0,-e/2-j])
  linear_extrude(haut>0 ? haut+e/2+j : e+2*j) offset(r=j) children();
module couteau(j=0, haut=0) {
  bloc_z(Tm,j,haut) manche2d();
  bloc_z(epaisseur_lame,j,haut) lame_placee2d();
  for (c=[pivot,rivet]) bloc_z(Tm+2*rivet_saillie,j,haut) translate(c) circle(d=rivet_diametre);
  if (anneau) bloc_z(anneau_epaisseur,j,haut) anneau2d();
}

module silhouette() { manche2d(); lame_placee2d(); if (anneau) anneau2d(); }

module empreinte() {
  bas = max(Tm/2+rivet_saillie, anneau ? anneau_epaisseur/2 : 0) + jeu;
  zh = -Tm/2 - jeu + profondeur*(Tm+jeu);  // dessus du bloc
  zb = -bas - fond;
  difference() {
    translate([0,0,zb]) linear_extrude(zh-zb)
      offset(r=rayon_coins) offset(delta=marge+jeu-rayon_coins) boite();
    couteau(jeu, zh+50);
    if (encoche_doigts) translate([longueur_manche*0.5, largeur_manche/2, zh])
      scale([1,1,min(1,(zh-zb-fond)/(encoche_diametre/2))])
      rotate([90,0,0]) cylinder(d=encoche_diametre, h=200, center=true);
  }
}
module boite() { // rectangle englobant
  x0 = position=="ouvert" ? -longueur_lame : 0;
  x1 = longueur_manche + (anneau ? anneau_longueur : 0);
  translate([x0,0]) square([x1-x0, largeur_manche]);
}

if (piece=="couteau") couteau(); else empreinte();

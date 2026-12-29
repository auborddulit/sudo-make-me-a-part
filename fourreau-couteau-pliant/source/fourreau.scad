// Fourreau a ressort pour petit couteau pliant ferme (mm)
// Le couteau coulisse vers la boucle ; une lame-ressort imprimee se clipse
// dans le creux du contour. Profil estime d'apres photo.
// Reglages : Fenetre > Customizer. Impression a plat, sans support.

/* [Affichage] */
montrer_couteau = false; // couteau et crayon, apercu seulement : ne pas exporter avec

/* [Couteau : a mesurer] */
longueur_manche = 88;
largeur_manche = 16.9;
// epaisseur du manche, tetes de rivets comprises, SANS la boucle
epaisseur_rivets = 5.9;
// la boucle passe a l'air libre : seule sa largeur compte
largeur_boucle = 6;
// 180 = lame alignee avec le manche
angle_fermeture = 180;

/* [Jeux] */
// jeu lateral, de chaque cote
jeu = 0.4;
// jeu en epaisseur, dessus et dessous
jeu_epaisseur = 0.25;

/* [Ressort] */
// distance du bout ferme au centre du creux
position_ressort = 66;
longueur_ressort = 36;
// plus epais = plus dur
epaisseur_ressort = 2.4;
// pression sur le couteau au repos ; plus grand = tient mieux
serrage = 0.3;
// fente autour du ressort
fente = 0.5;

/* [Fourreau] */
// longueur de manche qui depasse, en plus de la boucle
sortie_manche = 4;
paroi = 2;
fond = 0.8;
toit = 0.8;
// largeur de la face inferieure
largeur_dessous = 60;
// largeur plate du dessus : plus petite = arcs plus grands
largeur_plat = 8;
// decale le socle vers le dos du couteau, pour centrer le contenu sous les arcs
decalage = 3.1;
rayon_coins = 3;

/* [Crayon] */
// logement facultatif a cote du couteau ; avec crayon : largeur_plat = 19, decalage = 3
crayon = false;
crayon_diametre = 7;
crayon_longueur = 87;
// jeu autour du crayon, de chaque cote
jeu_crayon = 0.5;
// longueur de crayon qui depasse de la bouche
sortie_crayon = 3;
// pression de la languette sur le crayon
serrage_crayon = 0.3;
// rainure du dessus : on voit le crayon et on le pousse du pouce
rainure = 5.8;
fond_crayon = 0.6;
paroi_crayon = 1.8;
// creux ou le pouce se pose sur le crayon pour le pousser
creux_pouce = true;
longueur_creux = 37;
// longueur des pentes douces aux deux bouts du creux
pente_creux = 9;

/* [Hidden] */
$fn = 48; pas = 10;
L0 = 88; W0 = 16.86;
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


kx = longueur_manche/L0; ky = largeur_manche/W0;
function cr(a,b,c,d,t) = 0.5*(2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t*t*t);
function courbe(p) = let(n=len(p)) n==2 ? [p[0]] :
  [for (i=[0:n-2], k=[0:pas-1]) let(
     a = i==0 ? 2*p[0]-p[1] : p[i-1], d = i==n-2 ? 2*p[n-1]-p[n-2] : p[i+2])
     cr(a,p[i],p[i+1],d,k/pas)];
function trace(s) = [for (c=s) each courbe(c)];


pivot = [pivot0[0]*kx, pivot0[1]*ky];
function tourne(p,a) = [p[0]*cos(a)-p[1]*sin(a), p[0]*sin(a)+p[1]*cos(a)];
Pm = [for (q=trace(contour_manche)) [q[0]*kx, q[1]*ky]];
Pl = [for (q=trace(contour_lame)) pivot + tourne([q[0]*kx-pivot[0], q[1]*ky-pivot[1]], angle_fermeture)];

// hauteur du contour a l'abscisse x
function ys(P,x) = [for (i=[0:len(P)-1]) let(a=P[i], b=P[(i+1)%len(P)])
  if (a[0]!=b[0] && min(a[0],b[0])<=x && x<=max(a[0],b[0])) a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])];
xb = position_ressort;
y_creux = max(concat(ys(Pm,xb), ys(Pl,xb)));
y_bosse = max([for (p=concat(Pm,Pl)) if (p[0]<=xb) p[1]]);
y_max = max([for (p=concat(Pm,Pl)) p[1]]);
y_min = min([for (p=concat(Pm,Pl)) p[1]]);

x_bouche = longueur_manche - sortie_manche;
yr = y_bosse + jeu;                       // face interieure du ressort
fleche = y_bosse - y_creux + serrage;     // deplacement du ressort au passage
course = (fleche + jeu)*(1 + 1.5*6/(longueur_ressort-6)) + 0.6; // le bout libre bouge plus que le bossage
xt = xb + 6; xr = xt - longueur_ressort;  // bout libre, racine
Hc = epaisseur_rivets + 2*jeu_epaisseur;
rc = crayon_diametre/2 + jeu_crayon;
zcr = fond_crayon + rc;                 // axe du crayon
// au plus mince : c'est le couteau ou le crayon qui commande
H = max(fond + Hc + toit, crayon ? zcr + sqrt(rc*rc - rainure*rainure/4) + 0.5 : 0);
xo = rivet0[0]*kx - largeur_boucle/2 - 1; // debut du passage de la boucle
y_ext = max(yr + epaisseur_ressort + course, y_max + jeu) + paroi;

defo = 1.5*epaisseur_ressort*fleche/pow(xb-xr,2)*100;
force = 3*2000*(H*pow(epaisseur_ressort,3)/12)*fleche/pow(xb-xr,3);
echo(str("Fleche ", fleche, " mm ; deformation ", defo, " % ; poussee ~", force, " N (PETG)"));
if (defo > 1.2) echo("ATTENTION : ressort trop sollicite, allonger ou affiner");
assert(xr > 5, "Ressort trop long");
assert(xt + fente + 3 < x_bouche, "Ressort trop pres de la bouche");
assert(y_bosse > y_creux, "Pas de creux a cette position");

// crayon
yc = y_min - jeu - paroi - rc;          // axe du crayon
xc0 = x_bouche + sortie_crayon - crayon_longueur; // fond du logement
xcb = xc0 + 26;                         // bossage : tient aussi un crayon use
xcr = xcb - 20;                         // racine de la languette
xct = xcb + 5;
y_bas = crayon ? yc - rc - paroi_crayon : y_min - jeu - paroi;
xp2 = xt; xp1 = max(xct + 4, xp2 - longueur_creux); // creux du pouce
z_sep = fond + Hc/2 + 2.35 + 0.6;       // la cloison abaissee guide encore le manche
assert(!crayon || xc0 >= -jeu - paroi + 1.2, "Crayon trop long : augmenter sortie_crayon");
assert(!crayon || rainure < crayon_diametre - 1, "Rainure trop large : le crayon sortirait par le dessus");
// flancs : arcs de cercle tangents au dessus, jusqu'au bord du dessous
y_c = (y_bas + y_ext)/2 - decalage;
d_arc = (largeur_dessous - largeur_plat)/2;
R_arc = (d_arc*d_arc + H*H)/(2*H);
a_arc = atan2(d_arc, R_arc - H);        // angle au bord du dessous
function z_dessus(y) = let(u = max(0, abs(y-y_c) - largeur_plat/2)) H - R_arc + sqrt(R_arc*R_arc - u*u);
assert(R_arc >= d_arc, "Flancs plus raides que la verticale : reduire largeur_plat");
levre = z_dessus(yc - rainure/2) - zcr - sqrt(rc*rc - rainure*rainure/4);
assert(!crayon || levre >= 0.4, str("Levre du crayon trop mince (", levre, " mm) : augmenter largeur_plat"));
assert(min(z_dessus(yr), z_dessus(y_min-jeu)) >= fond + Hc + 0.5, "Toit trop mince au bord du couteau : augmenter largeur_plat");
assert(xo > xt + fente + 3, "Pont du toit trop etroit");
echo(str("Epaisseur ", H, " mm ; rayon des flancs ", R_arc, " mm ; angle au socle ", a_arc, " deg ; toit au bord ", min(z_dessus(yr), z_dessus(y_min-jeu))-fond-Hc, " mm", crayon ? str(" ; levre ", levre, " mm") : ""));

module couteau2d() { polygon(Pm); polygon(Pl); }
// trace laissee par une forme qui coulisse vers la boucle
module balaye(P) { polygon(P); for (i=[0:len(P)-1]) let(a=P[i], b=P[(i+1)%len(P)])
  if (abs(a[1]-b[1])>1e-4) polygon([a,b,b+[200,0],a+[200,0]]); }
module cavite2d() offset(r=jeu) { balaye(Pm); balaye(Pl); }

module ressort2d() {
  translate([xr-1,yr]) square([longueur_ressort+1, epaisseur_ressort]);
  hull() {
    translate([xb, y_creux-jeu-serrage+2]) circle(r=2);
    translate([xb-8, yr]) square([14, 0.5]);
  }
}
module decoupe2d() difference() {
  intersection() {
    union() {
      offset(r=fente) ressort2d();
      // logement arrondi : conge a la racine
      translate([xr, yr+epaisseur_ressort]) offset(r=0.8) offset(delta=-0.8)
        square([longueur_ressort+fente, course]);
    }
    translate([xr,-50]) square([200,200]);
  }
  ressort2d();
}
// section : dessus plat et deux arcs tangents
module section() let(n=40) polygon(concat(
  [for (i=[n:-1:0]) let(t=a_arc*i/n) [y_c - largeur_plat/2 - R_arc*sin(t), H - R_arc*(1-cos(t))]],
  [for (i=[0:n]) let(t=a_arc*i/n) [y_c + largeur_plat/2 + R_arc*sin(t), H - R_arc*(1-cos(t))]]));
module corps() {
  x0 = -jeu - paroi;
  intersection() {
    translate([x0,0,0]) rotate([90,0,90]) linear_extrude(x_bouche-x0) section();
    translate([0,0,-1]) linear_extrude(H+2) offset(r=rayon_coins) offset(delta=-rayon_coins)
      translate([x0, y_c-largeur_dessous/2]) square([x_bouche-x0, largeur_dessous]);
  }
}
module boite(x,e) translate([x, y_min-jeu-e, fond])
  cube([0.01, y_max-y_min+2*(jeu+e), Hc]);

// languette qui retient le crayon, dans la paroi exterieure
module languette2d() {
  translate([xcr-1, y_bas]) square([xct-xcr+1, paroi_crayon]);
  hull() {
    translate([xcb, yc-rc+2*jeu_crayon+serrage_crayon-1.5]) circle(r=1.5);
    translate([xcb-5, y_bas+paroi_crayon-0.5]) square([10, 0.5]);
  }
}
module decoupe_languette2d() difference() {
  intersection() {
    union() {
      offset(r=fente) languette2d();
      translate([xcr, y_bas-1.6]) square([xct-xcr+fente, 1.7]); // place pour flechir
    }
    translate([xcr, y_bas-5]) square([100, 50]);
  }
  languette2d();
}
module logement_crayon() {
  translate([xc0, yc, zcr]) rotate([0,90,0]) cylinder(r=rc, h=200);
  translate([x_bouche-1, yc, zcr]) rotate([0,90,0]) cylinder(r1=rc, r2=rc+0.4, h=1.01); // evasement limite : garde la paroi cote couteau
  hull() for (x=[xc0+rainure/2, x_bouche+50])
    translate([x, yc, zcr]) cylinder(d=rainure, h=H);
}

// profil en S : tangent au dessus et au fond du creux, sans arete vive
module cuvette(z, y1, y2) let(n=24, w=min(pente_creux, (xp2-xp1)/2-1))
  translate([0,y2,0]) rotate([90,0,0]) linear_extrude(y2-y1) polygon(concat(
    [for (i=[0:n]) [xp1+w*i/n, z+(H-z)*(1+cos(180*i/n))/2]],
    [for (i=[0:n]) [xp2-w+w*i/n, z+(H-z)*(1-cos(180*i/n))/2]],
    [[xp2,H+5],[xp1,H+5]]));
module creux() {
  cuvette(zcr-0.2, y_bas-40, yc+rc+0.05);          // crayon a decouvert jusqu'a mi-hauteur
  intersection() {                       // cloison abaissee, au droit de la fenetre
    cuvette(z_sep, yc, y_min-jeu+0.01);
    translate([xr,-50,0]) cube([xt+fente-xr, 100, 50]);
  }
}

module fourreau() difference() {
  union() {
    difference() {
      corps();
      translate([0,0,fond]) linear_extrude(Hc) cavite2d();
      // fenetre au-dessus du ressort : pas de pont a imprimer a cet endroit
      translate([xr, y_min-jeu, fond]) cube([xt+fente-xr, yr+0.01-(y_min-jeu), H]);
      hull() { boite(x_bouche-2,0); boite(x_bouche,1); }  // entree evasee
      // passage de la boucle : ni toit ni fond a cet endroit
      translate([xo, 0, fond]) linear_extrude(H) intersection() {
        translate([0,-50]) square(100); translate([-xo,0]) cavite2d(); }
      translate([xo, rivet0[1]*ky-largeur_boucle/2-1, -1]) cube([50, largeur_boucle+2, H+2]);
      if (crayon) logement_crayon();
      if (crayon && creux_pouce) creux();
      // pas de levre le long de la languette : elle s'imprimerait dans le vide
      if (crayon) translate([xcr, y_bas+paroi_crayon-0.01, zcr]) cube([xct+fente-xcr, yc-y_bas-paroi_crayon, H]);
    }
    intersection() {   // les ressorts suivent la courbe du dessus
      corps();
      linear_extrude(H) { ressort2d(); if (crayon) languette2d(); }
    }
  }
  translate([0,0,-1]) linear_extrude(H+2) { decoupe2d(); if (crayon) decoupe_languette2d(); }
}

fourreau();
if (montrer_couteau) %translate([0,0,fond+Hc/2-2.35]) linear_extrude(4.7) couteau2d();
if (montrer_couteau && crayon) %translate([xc0, yc, zcr]) rotate([0,90,0]) cylinder(d=crayon_diametre, h=crayon_longueur);

"""Rue de la République : rez-de-chaussée et étages redessinés façade par façade.
Cotes lues sur les photos Panoramax redressées (SOGEFI, octobre 2024, Licence Ouverte 2.0), commerces et teintes mis à jour avec
OpenStreetMap (ODbL, 27 décembre 2026) et les photos Fotoshi de @jlzimmermann (CC BY 4.0), consultées et non reproduites.
x : mètres depuis l'extrémité a du mur ; z : mètres au-dessus de la base du relevé (r['z0']). Enseignes en lettres neutres, sans logo."""
import os,numpy as np
SEC=dict(ligne='n').get(os.path.basename(os.getcwd()),'e')
hx=lambda s:np.array([int(s[i:i+2],16)/255 for i in(0,2,4)])
# intérieurs (shader vBoutique) et accents
K=dict(rayons=255,mode=1,chaussures=2,cosmetique=3,banque=4,fournil=5,vide=6,salle=7,affiche=8,super=9,optique=10,pharmacie=11,noir=12,etage=13)
AC=dict(n=0,rouge=1,orange=2,jaune=3,vert=4,sarcelle=5,bleu=6,rose=7)
NO,AN,BL='1D1E20','3A3B3D','F2F0EA'
# éléments : V vitrine · D porte vitrée · R rideau baissé · P porte pleine · N renfoncement aveugle · A panneau en applique · T lettres · F enseigne drapeau · S store · C pilastre à bossages · G arc · X caisson
def V(x0,x1,z1,k='rayons',c=NO,sol=.0,m=(),t=(),a='n',lu=1.,z0=None):return('V',x0,x1,z1,k,c,sol,m,t,a,lu,z0)
def D(x0,x1,z1,k='rayons',c=NO,a='n',lu=1.,t=None):m=(x0+x1)/2;return('V',x0,x1,z1,k,c,0.,(m,) if x1-x0>1.3 else (),(t,) if t else (),a,lu,None)
def R(x0,x1,z1,c='77797A',z0=None):return('R',x0,x1,z1,c,z0)
def P(x0,x1,z1,c='4A3426',t='porte_c',z0=None):return('P',x0,x1,z1,c,t,z0)
def N(x0,x1,z1,c='CFC5B0',z0=None):return('N',x0,x1,z1,c,z0)
def A(x0,x1,z0,z1,c,e=.07):return('A',x0,x1,z0,z1,c,e)
def T(x,z,s,h=.4,c=BL,p='b',e=.02,l=None,lu=.8):return('T',x,z,s,h,c,p,e,l,lu)
def F(x,z,s,bg=NO,c=BL,l=.75,h=.5,p='b'):return('F',x,z,s,bg,c,l,h,p)
def S(x0,x1,z,av,c,s=None,fg=BL,h=.16,p='b'):return('S',x0,x1,z,av,c,s,fg,h,p)
def C(x0,x1,z0,z1,e=.09):return('C',x0,x1,z0,z1,e)
def G(x0,x1,z1,fl,c=None):return('G',x0,x1,z1,fl,c)
def bande(x0,x1,z0,z1,c,s=None,h=.4,fg=BL,p='b',x=None,e=.10):return [A(x0,x1,z0,z1,c,e)]+([T((x0+x1)/2 if x is None else x,(z0+z1)/2,s,h,fg,p,e+.012,l=min(h*.8*len(s)+.5,x1-x0-.06) if x is None else None)] if s else [])
H,B,O_='garde_h','garde_b','garde_f'
FAC={
# ------------------------------------------------ côté ouest, du sud au nord (x croît vers le sud)
('g',1672):dict(L=64.2,mur='DDD0B6',gd={1:2},ch=5,e=[
 D(3.3,4.9,3.55,'salle',NO,'orange'),*bande(3.0,5.3,3.65,4.25,'E9E4D8','JU JU BE',.34,'C2552B','G'),N(5.95,7.2,3.65),V(8.4,9.7,3.65,'vide'),N(10.6,11.9,3.65),
 V(13.0,16.55,3.65,'cosmetique',NO,.35,(14.8,),(),'vert'),*bande(12.9,16.65,3.75,4.4,'2F6E57','Le petit vapoteur',.36,BL,'G'),
 V(19.3,23.0,3.65,'vide',AN,.3,(21.2,)),A(19.2,23.1,3.72,4.45,'E6DED0'),P(24.1,25.6,3.6,'8D8A82','porte_s'),V(27.0,28.1,3.65,'vide',AN,.6),
 V(31.0,33.4,3.3,'chaussures','8E4A5C',.3,(32.4,),(),'rose'),S(30.8,33.7,3.95,.8,'9C5468','Pink Shoes',BL,.2,'s'),*bande(30.9,33.5,3.35,3.75,'E8DCD6'),
 V(34.2,37.0,3.3,'optique','B79C86',.3,(35.6,)),V(37.6,39.9,2.6,'affiche',NO,.3,(),(),'rouge'),D(40.1,41.3,2.6,'optique'),*bande(37.4,41.5,2.7,3.6,'CDB9A2','Montres & Vous',.42,'33241C','s'),S(33.9,41.4,4.2,1.1,'E8E4DA','Montres & Vous','5B4A3C',.18,'s'),
 V(44.8,48.1,3.3,'salle',NO,.4,(46.4,)),V(48.7,51.6,3.3,'salle',NO,.4),S(44.6,48.2,3.65,.7,'45433F'),S(48.6,51.7,3.65,.7,'45433F'),T(46.0,4.1,'CÔTÉ SUSHI',.42,'F5F1E6','G',.04),
 D(54.1,55.7,3.75,'banque',AN,'n',.8),V(56.7,58.3,3.75,'banque',AN,.7,(),(),'bleu'),V(60.2,61.8,3.75,'banque',AN,.7,(),(),'bleu'),T(57.6,4.2,'BANQUE PALATINE',.32,'2E3B52','G',.03)]),
('g',9416):dict(L=24.5,mur='E0D6C0',gd={1:2,2:2},ch=5,bal=[(16.3,24.3,5.2,H,1.)],e=[
 V(3.8,7.0,3.42,'mode',NO,.45,(),(),'rouge'),*bande(3.75,7.05,3.46,4.05,AN,'MONOPRIX',.42,'A81510','G'),N(7.6,9.9,3.4,'D2C7B2'),V(11.0,14.4,3.42,'super',NO,.35,(13.2,),(),'rouge'),*bande(10.95,14.45,3.46,4.1,AN,'MONOPRIX',.42,'A81510','G'),
 V(17.8,18.6,4.0,'mode',NO,.35),D(20.2,23.2,3.35,'super',NO,'rouge'),*bande(19.4,23.3,3.42,4.15,AN,'MONOPRIX',.44,'A81510','G',None,.3)]),
('g',9424):dict(L=28.9,mur='F0ECE2',f='M',toit_=1,bd=[],et=[(13.6,15.6,1.05,[3.9,5.7,9.1,13.0,14.6,16.2,20.0,23.5,25.0,26.5],0),(6.6,8.3,1.5,[9.15,19.9],0),(9.6,12.0,1.5,[9.15,19.9],0)],bal=[],e=[
 V(1.25,7.15,3.65,'affiche','2B3240',.45,(3.15,5.15),(),'bleu',.7),A(1.2,7.2,3.68,4.6,'33363A',.03),V(8.0,10.9,3.65,'mode',NO,.4),A(7.95,10.95,3.68,4.6,'33363A',.03),
 V(11.8,17.8,3.65,'mode',NO,.12,(13.8,15.8),()),A(11.75,17.85,3.68,4.6,'33363A',.03),T(14.8,4.12,'H&M',.72,'A81510','R',.05),V(19.1,21.7,3.65,'mode',NO,.3),A(19.0,21.75,3.68,4.6,'33363A',.03),
 V(22.5,28.6,3.35,'super','4A4C4E',.05,(24.0,25.5,27.0),(),'rouge'),A(22.4,28.7,3.7,4.6,'33363A',.03),*bande(22.45,28.65,3.38,3.68,'B02A18','food · alimentation',.2,BL,'G',None,.05),T(25.5,4.15,'MONOPRIX',.6,'A81510','G',.05),
 ('X',0.05,28.85,5.25,.55,1.15,'7E8A84'),
 *[q for x0 in(1.35,11.95,22.5) for q in(V(x0,x0+5.3,8.5,'banque','55595A',0,(x0+1.35,x0+2.65,x0+3.95),(7.6,),'n',.5,6.2),V(x0,x0+5.3,12.3,'banque','55595A',0,(x0+1.35,x0+2.65,x0+3.95),(10.4,),'n',.5,9.0),G(x0,x0+5.3,12.3,2.1))]]),
('g',2863):dict(L=17.6,mur='DCD0B8',et=[(5.1,7.1,1.05,[1.3,3.1,4.9,7.1,9.3,11.7,14.0,16.5],0),(8.75,10.9,1.05,[1.7,4.9,7.1,9.3,13.6,16.5],0),(12.3,14.3,1.05,[1.7,4.9,7.1,9.3,13.6,16.5],0),(15.9,17.7,1.,[1.7,4.9,7.1,9.3,13.6,16.5],1)],bd=[4.75,8.2,11.8,15.4],
 bal=[(.1,14.3,4.85,'garde_h',.95,'E9E6DE'),(14.9,17.4,4.95,B,.6),(.1,3.5,8.6,H,.9,'E9E6DE'),(3.9,10.5,8.6,H,.95,'E9E6DE'),(12.1,15.2,8.6,H,.9,'E9E6DE'),(.1,3.5,12.15,H,.9,'E9E6DE'),(3.9,10.5,12.15,H,.95,'E9E6DE'),(12.1,15.2,12.15,H,.9,'E9E6DE')],e=[
 P(.2,1.1,3.3,'5A5048','porte_s'),V(2.5,4.95,3.35,'mode','E8E6DF',.45,(),(),'rose'),D(5.05,5.95,3.35,'mode','E8E6DF','rose'),V(6.05,7.5,3.35,'mode','E8E6DF',.45,(),(),'rose'),A(1.9,7.85,.35,4.25,'EDEBE4',.09),T(4.8,3.88,'Darjeeling',.34,'2A2624','s',.11),
 V(8.95,10.5,2.85,'salle','451013',.65,(),(),'rouge'),D(10.7,12.9,2.85,'salle','451013','rouge'),V(13.05,14.2,2.85,'salle','451013',.65,(),(),'rouge'),A(8.7,14.8,.35,3.6,'4E1216',.09),T(11.8,3.2,'NICOLAS',.34,'D9B25A','s',.11),S(6.7,17.0,4.35,1.0,'6E1518','NICOLAS','E8C56A',.2,'s'),P(15.7,17.1,3.0,'4E1216','porte_s')]),
('g',6027):dict(L=9.8,mur='DDD1B9',et=[(5.1,7.1,1.05,[1.2,3.6,7.3],0),(8.75,10.9,1.05,[1.2,3.6,7.3],0),(12.3,14.3,1.05,[1.2,3.6,7.3],0),(15.9,17.7,1.,[1.2,3.6,7.3],1)],bd=[4.75,8.2,11.8,15.4],bal=[(.1,8.2,4.85,H,.95,'E9E6DE'),(.3,5.0,8.6,H,.95,'E9E6DE'),(.3,5.0,12.15,H,.95,'E9E6DE')],e=[
 V(.2,2.4,3.15,'cosmetique','5B5A57',.15,(),(),'rouge'),D(2.9,4.75,3.0,'cosmetique','5B5A57','rouge'),V(4.95,7.6,3.15,'cosmetique','5B5A57',.15,(6.3,),(),'rouge'),A(.05,8.5,.3,4.3,'BDB7AC',.08),T(3.6,3.72,'free',.6,'AE1812','G',.1),S(.15,2.5,3.55,.55,'E2DDD0'),S(4.7,8.1,3.55,.55,'E2DDD0'),C(8.75,9.6,.5,4.6)]),
('g',2239):dict(L=15.8,mur='DCD2BC',et=[(5.8,7.5,.95,[2.4],0),(5.9,7.6,.95,[8.9,10.4,11.9,13.4],0),(9.3,11.0,.95,[2.4,8.9,10.4,11.9,13.4],0)],bd=[4.35,8.7],bal=[(.1,4.2,4.75,B,.55),(4.6,15.7,4.75,B,.25)],e=[
 N(.25,1.95,3.2),V(2.1,4.45,3.2,'optique','E8E4DA',.3,(),(),'vert'),T(2.4,3.65,"GÉNÉRALE D'OPTIQUE",.26,'4C4A46','G',.03),C(4.75,5.55,.5,4.2),V(6.75,8.3,2.95,'optique','D9D5CA',.15,(7.5,),(),'vert'),F(7.6,3.75,"GÉNÉRALE D'OPTIQUE",'1F4A41',BL,.9,.55,'G'),
 D(9.4,10.7,3.0,'cosmetique','E9E7E2','rose'),V(10.8,14.1,3.0,'cosmetique','E9E7E2',.12,(12.4,),(),'rose'),A(9.05,14.75,.3,3.05,'EFEDE8',.05),*bande(8.95,14.85,3.08,3.72,'F1EFEA','KIKO MILANO',.36,'6A4A86','G')]),
('g',7132):dict(L=21.6,mur='E2D9C6',ch=4,saute=[],gd={},e=[
 D(.35,1.9,2.55,'rayons',AN),V(2.05,4.0,2.55,'rayons',AN,.5),*bande(.1,4.3,2.6,2.92,'5E7383','LA HAVANE',.2,BL),*bande(.1,4.3,2.95,3.5,'E9E5DA','PRESSE   TABAC',.36,'C9452E'),S(.05,4.35,3.95,1.0,'2C5E8C','TABAC · PRESSE · LOTO',BL,.18),('K',4.3,3.7),
 V(4.65,5.3,3.2,'rayons',AN,1.7),V(5.95,9.55,3.0,'fournil','3B2A20',.6,(),(),'orange'),A(5.85,9.65,3.02,3.35,'3B2E27',.1),A(5.9,9.6,.5,1.12,'2A2320',.14),V(11.0,14.7,3.0,'fournil','3B2A20',.6,(),(),'orange'),A(10.9,14.8,3.02,3.35,'3B2E27',.1),A(10.95,14.75,.5,1.12,'2A2320',.14),T(10.27,2.75,'EDGAR',.2,'2A2320','r',.04,.95),
 S(5.8,14.85,3.5,1.1,'2E2A28','EDGAR · BOULANGERIE',BL,.2,'r'),P(15.35,16.35,3.15,'8C99A6','porte_s'),D(17.0,18.0,2.6,'banque','1F3E86','bleu'),V(18.15,20.2,2.6,'banque','1F3E86',.45,(),(),'bleu'),*bande(16.9,20.35,2.65,3.3,'22428C','CHANGE',.42,BL,'G'),S(16.7,20.4,3.6,.45,'2A50A0'),F(20.6,4.0,'CHANGE','1B2F66',BL,.75,.42,'G')]),
('g',6676):dict(L=22.8,mur='E4D8BE',et=[(6.9,9.0,1.05,[2.6,6.6,9.2,11.8,14.4,17.7,20.3],0),(11.0,13.0,1.05,[2.6,6.6,9.2,11.8,14.4,17.7,20.3],0),(14.6,16.1,1.,[1.8,4.3,6.7,9.2,11.8,14.4,17.7,20.3],1)],bd=[5.2,10.1,14.0],bal=[(.3,5.2,6.35,B,.9),(9.0,12.7,6.3,B,1.),(16.0,22.4,6.35,B,.95),(.3,5.2,10.6,B,.8),(16.0,22.4,10.6,B,.85)],e=[
 V(1.2,4.4,3.5,'banque','B9BDBE',0,(2.8,),(2.25,),'bleu',1.,1.95),A(5.6,8.75,.55,2.85,'16357C',.06),V(6.2,8.7,3.5,'banque','B9BDBE',0,(),(),'bleu',1.,2.95),P(10.15,12.95,4.35,'2B2622','porte_c'),V(14.3,17.2,3.5,'banque','B9BDBE',0,(15.7,),(2.25,),'bleu',1.,1.95),V(18.5,21.7,3.5,'banque','B9BDBE',0,(20.1,),(2.25,),'bleu',1.,1.95),
 *[q for a,b in((1.0,4.6),(5.9,8.8),(14.0,17.4),(18.2,21.9)) for q in(A(a,b,3.55,4.0,'A9ABAA',.3),A(a+.6,a+1.45,3.52,4.05,'14306E',.33),T(a+1.02,3.79,'LCL',.3,'F2CE4B','G',.345,.8))],F(22.1,3.85,'LCL','14306E','F2CE4B',.8,.55,'G'),
 A(.1,10.0,1.62,1.78,'EADFC8',.12),A(13.1,22.7,1.62,1.78,'EADFC8',.12),C(9.0,10.0,1.8,5.0),C(13.1,14.0,1.8,5.0),C(17.4,18.2,1.8,5.0)]),
('g',10239):dict(L=30.2,mur='DED4BF',saute=[0],gd={1:0,3:2},ch=7,bd=[7.35,11.3,15.1,18.9],bal=[(.2,12.2,7.75,H,.95),(20.4,27.1,7.75,H,.95)],e=[
 *[q for x0,x1 in((.3,3.2),(4.25,7.7),(8.75,12.1),(13.3,16.9),(17.8,21.4),(22.45,26.1)) for q in(V(x0,x1,6.55,'vide' if x0 in(13.3,) else 'banque','6D7377',0,((x0*2+x1)/3,(x0+2*x1)/3),(5.6,),'n',.35,4.65),G(x0,x1,6.55,.95))],
 *[C(a,b,.5,6.9) for a,b in((3.3,4.15),(7.8,8.65),(12.2,13.2),(17.0,17.7),(21.5,22.35),(26.2,27.1))],
 V(.3,3.2,3.6,'cosmetique','23262C',.3,(),(),'rose'),D(4.3,7.65,3.6,'cosmetique','23262C','rose'),V(8.75,12.1,3.6,'cosmetique','23262C',.3,(10.4,),(),'rose'),*[A(a,b,3.68,4.5,'262A32',.05) for a,b in((.3,3.2),(4.25,7.7),(8.75,12.1))],T(5.97,4.1,'RITUALS',.4,'F3EFE6','s',.07),T(10.4,4.1,'RITUALS',.4,'F3EFE6','s',.07),
 V(13.3,16.9,3.6,'vide','C6CED1',.3,(14.5,)),A(13.3,16.9,3.68,4.5,'CDD5D6',.05),D(17.85,19.4,3.6,'cosmetique','B8791F','jaune'),V(19.5,21.35,3.6,'cosmetique','B8791F',.3,(),(),'jaune'),*bande(17.8,21.4,3.68,4.5,'E3A62C',"L'OCCITANE",.36,'3A2A16','s',None,.05),
 V(22.5,23.6,3.2,'fournil','2B2522'),V(23.7,26.05,3.2,'fournil','2B2522',.6),A(22.4,26.15,3.25,3.7,'2F2925',.06),*bande(22.4,26.15,3.72,4.55,'2B2522','MARIE BLACHÈRE',.34,BL,'s',None,.09),S(22.2,26.4,3.45,1.3,'2B2522','BOULANGERIE · SANDWICHERIE',BL,.17,'s'),P(27.5,28.95,3.9,'8A5A36','porte_c')]),
('g',2280):dict(L=20.8,mur='E3D8C1',gd={1:2},ch=5,e=[
 V(.8,4.35,3.6,'vide',AN,.2,(2.2,)),A(.75,4.4,3.63,4.5,'3B3C3E',.04),V(5.25,8.8,3.6,'vide',AN,.2,(7.0,)),A(5.2,8.85,3.63,4.5,'3B3C3E',.04),P(10.1,11.15,3.75,'6F7275','porte_s'),
 V(12.0,14.55,3.6,'mode',NO,.25),D(14.65,15.55,3.6,'mode'),*bande(11.95,15.6,3.68,4.45,'EFECE4','N&S',.34,'1D1D1D','b',None,.04),V(16.55,17.6,3.6,'mode',NO,.25),D(17.7,18.7,3.6,'mode'),V(18.8,20.05,3.6,'mode',NO,.25),*bande(16.5,20.1,3.68,4.45,'EFECE4','N&S',.34,'1D1D1D','b',None,.04),S(11.9,15.65,3.68,.95,'8C8E90'),S(16.45,20.15,3.68,.95,'8C8E90'),F(20.45,4.3,'N&S','EFECE4','1D1D1D',.6,.35),
 *[C(a,b,.6,4.55,.07) for a,b in((.12,.65),(4.5,5.1),(9.0,9.8),(11.3,11.85),(15.75,16.35))]]),
('g',2861):dict(L=12.8,mur='ECE6DA',gd={0:0},bal=[(.9,11.9,4.3,H,.85)],bd=[4.1,7.6,11.1,13.7,17.2],e=[
 D(3.2,5.35,3.5,'salle','2B2A28','jaune'),N(1.35,3.05,3.5,'E3DDD0'),G(1.3,5.4,3.5,.85),T(3.2,3.85,'HÔTEL REGINA',.32,'2B2A28','G',.05),F(5.9,3.7,'HÔTEL','1C1D1F',BL,.62,.8,'G'),
 V(7.25,8.55,3.35,'cosmetique','2C4A33',.12,(),(2.55,),'vert'),D(8.6,10.0,3.35,'cosmetique','2C4A33','vert',1.,2.55),V(10.05,11.25,3.35,'cosmetique','2C4A33',.12,(),(2.55,),'vert'),G(7.2,11.3,3.38,.95),A(7.3,11.2,2.5,2.92,'2C4A33',-.05),T(9.25,2.71,'YVES ROCHER',.26,BL,'G',-.03)]),
('g',3772):dict(L=17.6,mur='E6DECB',gd={0:0,2:2},bd=[4.3,8.2,10.8,13.4,15.9],bal=[(.1,17.4,4.45,H,1.)],e=[
 V(1.0,2.3,3.1,'optique','4B3F36',.25),D(2.4,4.4,3.1,'optique','4B3F36'),V(5.8,7.1,3.1,'optique','4B3F36',.3),V(8.55,9.5,3.1,'optique','4B3F36',.3),A(.1,9.75,.35,4.25,'F1EDE3',.05),T(2.4,3.65,'ACUITIS',.46,'2A3040','G',.07),T(7.1,3.62,"Maison d'Optique et d'Audition",.24,'2A3040','s',.07,4.6),
 V(11.5,13.0,3.0,'chaussures','3E4448',.3),D(13.1,14.6,3.0,'chaussures','3E4448'),V(14.7,16.4,3.0,'chaussures','3E4448',.3),A(9.85,17.4,.35,4.15,'5E686D',.09),T(13.4,3.55,'MEPHISTO',.42,BL,'G',.11)]),
# ------------------------------------------------ côté est, du sud au nord
('g',4582):dict(L=7.9,mur='DDD2BA',saute=[0],bd=[5.2,8.1,12.2,15.1],et=[(5.6,7.4,1.05,[1.3,3.2,6.6],2),(8.6,10.3,1.05,[1.3,3.2,6.6],1),(11.7,13.2,1.,[1.3,3.2,6.6],1)],e=[
 V(.35,2.1,2.6,'chaussures',NO,.12),D(2.2,3.3,2.6,'chaussures'),*bande(.25,4.1,2.65,3.15,'1F1D1C','Cardel Chaussures',.3,'E8E2D2','s'),S(.2,4.2,3.5,.6,'E3E0D8'),G(.25,4.25,3.2,.01,'DDD2BA'),F(6.9,4.3,'Cardel','1F1D1C','E8E2D2',1.1,.45,'s'),P(5.8,7.3,2.5,'8D8577','porte_s'),V(6.3,7.1,3.6,'vide',NO,0,(),(),'n',.3,3.05)]),
('g',7528):dict(L=5.6,mur='D9CDB4',f='P',et=[(3.5,5.2,.95,[1.0,2.9],1),(7.0,8.8,.95,[1.0,2.9,4.6],1),(10.0,11.8,.95,[1.0,2.9,4.6],1)],bd=[3.1],e=[
 N(.4,1.75,2.4,'CFC4AF',1.1),D(2.65,4.5,2.35,'salle',NO,'jaune'),S(2.0,5.5,3.05,.9,'35363A','Le Central · Bar · Vins · Cocktails',BL,.15),T(4.55,4.75,'HÔTEL',.34,'2B2824','G',.03),T(4.55,4.2,'CENTRAL',.34,'2B2824','G',.03)]),
('g',7355):dict(L=5.3,mur='CFC4AE',f='P',gd={0:1},e=[D(.9,2.7,2.45,'salle',NO,'jaune'),V(2.8,5.1,2.45,'salle',NO,.5,(3.9,),(),'jaune'),A(.1,5.2,2.95,3.25,'E8E6E0',.12),S(1.7,5.25,3.3,1.5,'16357C',"L'OLYMPIC",BL,.2,'G'),F(.6,3.6,'BAR','16357C',BL,.6,.35,'G'),('K',1.5,3.6)]),
('g',9743):dict(L=6.5,mur='CEC3AE',f='P',e=[V(.3,1.7,2.4,'salle',NO,.5,(),(),'jaune'),S(.05,2.2,3.0,1.4,'16357C','BAR · TABAC',BL,.2,'G'),V(2.4,4.2,2.6,'vide','6F6048',.3),V(4.4,5.7,2.6,'affiche','6F6048',.5,(),(),'orange',.3),A(2.2,5.95,.4,3.3,'8E7F66',.06)]),
('g',2387):dict(L=12.7,mur='DCD0B6',bd=[3.75,7.8,11.0,14.2],e=[
 *[q for a,b,k in((1.1,2.75,'V'),(3.75,5.4,'D'),(6.5,8.2,'V')) for q in((D(a,b,2.95,'pharmacie','8C2616','rouge') if k=='D' else V(a,b,2.95,'pharmacie','8C2616',.2,(),(),'rouge')),A(a,b,2.97,3.32,'9A2A18',.02))],
 P(9.6,10.95,3.35,'CFC8B4','porte_v'),T(2.75,4.2,'PRINCIPALE',.42,'3A3732','G',.05),T(6.95,4.2,'PHARMACIE',.42,'3A3732','G',.05),('+',11.6,4.1),A(4.72,4.86,3.95,4.45,'3F9A4E',.05),A(4.54,5.04,4.13,4.27,'3F9A4E',.052)]),
('g',10):dict(L=12.3,mur='DDD6C8',f='M',bd=[4.25,9.0,13.5],e=[
 D(.4,1.2,2.45,'banque','5A5C5E'),V(1.55,3.45,2.4,'super','4E5153',.12,(),(),'sarcelle'),V(5.05,5.95,2.4,'super','4E5153',.12,(),(),'sarcelle'),D(6.05,8.6,2.7,'super','4E5153','sarcelle'),V(8.7,9.8,2.4,'super','4E5153',.12,(),(),'sarcelle'),*[A(a,b,2.42,2.82,'3B3E40',.02) for a,b in((1.55,3.45),(5.05,5.95),(8.7,9.8))],*[A(a,b,.5,.85,'3FA39A',-.12) for a,b in((1.6,3.4),(5.1,5.9),(8.75,9.75))],
 A(.1,11.1,2.88,4.2,'E4DED2',.1),T(7.85,3.42,'normal',.46,'1E1E1E','G',.12),T(4.2,4.6,'UXCO RÉPUBLIQUE',.28,'4A4844','G',.03)]),
('g',7066):dict(L=6.2,mur='C6B697',f='C',e=[V(.2,2.95,2.75,'super','3B3E40',.15,(1.6,),(),'sarcelle'),A(.15,3.0,2.78,3.1,'3B3E40',.02),A(.25,2.9,.5,.85,'3FA39A',-.12),V(3.8,4.5,2.7,'super','3B3E40',.15,(),(),'sarcelle'),G(3.8,4.5,2.7,.3),F(5.6,3.3,'normal','1E1E1E',BL,1.0,.32,'G')]),
('g',4850):dict(L=5.8,mur='E6DFD0',f='M',bal=[(.1,4.7,5.25,O_,.8)],e=[R(.35,4.05,2.85,'57595B'),A(.15,4.15,2.9,3.95,'1D1E20',.1)]),
('g',6603):dict(L=7.8,mur='EAE2D0',f='P',e=[V(.2,5.5,2.85,'vide',NO,.12,(1.6,2.9,4.2),(2.55,)),A(.1,5.6,2.88,3.1,NO,.12),V(6.4,6.85,2.6,'vide',NO,.3)]),
('g',9865):dict(L=10.4,mur='EFE8D9',f='M',e=[*[q for a,b in((.25,2.75),(3.4,5.1),(5.75,8.35)) for q in(V(a,b,2.85,'vide',AN,.15,((a+b)/2,)),)],('g',.25,2.75,2.95,1.45),('g',5.75,8.35,2.95,1.45),V(9.3,10.2,3.4,'vide','5E7F78',.4)]),
('g',9961):dict(L=5.9,mur='E0D8C6',f='M',e=[V(.15,4.15,3.3,'banque','4A3F3A',.18,(1.0,1.95,3.0),(2.55,),'vert'),D(4.25,5.15,3.3,'banque','4A3F3A','vert',1.,2.55),*bande(.1,5.3,3.35,4.3,'4A3F3A','Groupama',.46,BL,'G')]),
('g',4901):dict(L=59.1,mur='DCCFB3',ch=6,bal=[(18.3,23.0,5.2,B,1.)],e=[
 D(1.35,2.25,3.2,'cosmetique',NO,'vert'),V(2.35,3.7,3.2,'cosmetique',NO,.1,(),(),'vert'),A(1.2,3.8,.35,3.28,'1F2022',.07),*bande(1.2,3.8,3.3,4.2,'1F2022','LUSH',.44,BL,'G'),
 V(4.15,5.95,3.2,'optique','D3CCBE',.35,(),(),'rose'),D(6.05,7.0,3.2,'optique','D3CCBE','rose'),V(7.1,9.05,3.2,'optique','D3CCBE',.35,(),(),'rose'),A(3.92,9.45,.35,4.15,'CFC7B7',.08),T(6.6,3.72,"claire's",.44,'6E4A8C','G',.1),
 V(11.05,12.55,3.2,'mode',NO,.12),D(12.65,13.65,3.2,'mode'),V(13.75,15.2,3.2,'mode',NO,.12),*bande(11.0,15.3,3.28,4.15,'1F2022','CALZEDONIA',.42,BL,'G'),
 D(15.65,16.9,2.7,'salle',AN,'orange'),V(17.0,18.25,2.7,'fournil',AN,.55,(),(),'orange'),*bande(15.55,18.35,2.75,3.3,'2E2F31','ISTANBUL EXPRESS',.24,'E8D9B0'),A(15.55,18.35,3.34,4.0,'8B9092',.14),
 P(19.75,21.65,4.15,'5B4A38','porte_c'),G(19.75,21.65,4.15,.6),C(18.6,19.4,.5,4.9),C(21.9,22.75,.5,4.9),
 V(23.1,25.0,2.75,'optique',NO,.12,(),(),'jaune'),D(25.1,26.5,2.75,'optique',NO,'jaune'),V(26.6,27.35,2.75,'optique',NO,.12),*[A(23.0,27.5,2.8+.12*k,2.89+.12*k,'222325',.1) for k in range(8)],T(25.25,3.4,'MISTRAL VAPE',.42,'E9EAEA','G',.115),T(25.25,2.98,'CIGARETTE ÉLECTRONIQUE',.15,'E9EAEA','G',.115),
 V(27.75,30.0,2.8,'fournil','2E4A3C',.5,(),(),'vert'),A(27.65,30.1,2.85,3.35,'2E4A3C',.09),S(27.65,30.1,3.75,.8,'D9D6CC'),C(30.7,31.6,.5,5.),C(32.1,33.0,.5,5.),
 D(33.2,35.4,3.1,'super','5A6068','vert',1.,2.5),V(35.5,38.0,3.1,'super','5A6068',.1,(36.8,),(2.5,),'vert'),S(33.1,35.5,3.45,.55,'23694A'),S(35.6,38.1,3.45,.55,'23694A'),T(35.9,4.15,'Carrefour city',.52,'1F6B4C','G',.05),F(31.75,3.9,'City','1F6B4C',BL,.75,.5,'G'),
 D(39.0,41.4,3.0,'salle','2F3230','jaune'),C(41.7,43.0,.5,5.),N(43.6,45.0,3.1,'4E3020'),D(45.1,47.3,3.1,'salle','2F3230','jaune'),N(47.4,48.7,3.1,'4E3020'),T(46.2,3.85,"McDonald's",.5,'4A4B4D','G',.06),F(42.3,3.7,"McDonald's",'2F4A3A','F0C64A',.85,.5,'G'),
 V(49.9,51.4,3.2,'cosmetique',NO,.25,(),(),'rouge'),V(52.0,54.6,3.2,'cosmetique',NO,.25,(),(),'rouge'),D(55.3,57.3,3.2,'cosmetique',NO,'rouge'),*[A(57.4,58.2,.45+.4*k,.65+.4*k,NO if 1 else BL,.04) for k in range(7)],A(57.4,58.2,.4,3.2,'F2F1EC',.03),*bande(49.6,58.5,3.28,4.35,'DCD2BF','SEPHORA',.42,'55575A','G',53.4,.06),F(49.35,4.2,'SEPHORA','3C4246',BL,.8,.45,'G')]),
('g',4975):dict(L=23.9,mur='DFCBA0',bd=[4.0,7.4,10.6,13.9],gd={0:1,1:1},e=[
 V(.95,4.3,3.15,'affiche',NO,.15,(),(),'orange',.7),D(5.4,6.5,3.1,'salle','3F5A64','vert'),V(7.4,10.8,3.1,'fournil','3F5A64',.5,(),(),'vert'),A(4.55,11.85,.45,3.7,'46585F',.07),A(7.35,10.85,.45,1.15,'6B4F34',.14),S(7.3,11.8,3.75,1.0,'E7DFC9','STREET FOOD','4A463C',.22),*bande(4.7,7.2,3.14,3.55,'1F2324',"WHAT'S YOUR NEM ?",.24,BL,'G',None,.1),
 D(12.95,14.3,3.15,'rayons',NO),V(14.4,16.45,3.15,'affiche',NO,.25,(),(),'jaune'),V(19.8,20.4,3.15,'rayons',NO,.1),V(20.5,23.2,3.15,'affiche',NO,.25,(),(),'jaune'),A(12.0,23.8,3.25,3.78,'2A2A2A',.12),T(14.9,3.52,'fnac',.4,BL,'G',.135),T(21.7,3.52,'fnac',.4,BL,'G',.135),A(17.3,19.2,1.2,2.7,'2A2A2A',.06),T(18.25,1.95,'fnac',.46,BL,'G',.075)]),
('g',10106):dict(L=28.7,mur='D6C8A8',et=[(8.45,11.2,1.15,[2.1,6.05,10.2,13.95,18.0,22.0,26.2],0),(13.1,14.8,1.05,[2.1,6.05,10.2,13.95,18.0,22.0,26.2],1),(16.3,17.6,1.,[2.1,6.05,10.2,13.95,18.0,22.0,26.2],0)],bd=[7.3,12.4,15.6],cad='cad_f',ch=30,
 bal=[(.6,3.6,8.1,B,.95),(4.5,7.6,8.1,B,.95),(8.6,11.8,8.1,B,.95),(12.2,16.0,8.1,B,1.25),(16.4,19.6,8.1,B,.95),(20.4,23.6,8.1,B,.95),(24.5,27.8,8.1,B,.95)],e=[
 *[q for a,b,t in((.75,3.45,'V'),(4.75,7.4,'D'),(8.8,11.6,'V'),(16.85,19.4,'V'),(20.75,22.3,'D'),(24.75,26.9,'V')) for q in((D if t=='D' else V)(a,b,3.5,'vide',AN),V(a,b,6.4,'banque','5A4334',0,((a*2+b)/3,(a+2*b)/3),(),'n',.4,4.9),G(a,b,6.4,.75))],
 A(.7,3.5,3.55,4.45,'44474B',.05),A(4.7,7.45,3.55,4.45,'D8D0BE',.05),A(8.75,11.65,3.55,4.45,'44474B',.05),A(16.8,19.45,3.7,4.45,'D3C7AC',.04),A(20.7,23.5,3.7,4.45,'D3C7AC',.04),A(24.7,27.0,3.7,4.45,'D3C7AC',.04),
 P(12.95,14.95,5.2,'5E3F24','porte_c'),G(12.95,14.95,5.2,.95),F(12.4,3.6,'HÔTEL DANIELI','1C1D1F',BL,.6,.75,'G'),*[C(a,b,.5,6.9,.2) for a,b in((.1,.6),(3.85,4.6),(7.8,8.6),(11.95,12.8),(15.1,15.9),(15.95,16.7),(19.8,20.6),(23.7,24.55),(27.3,28.1))]]),
('g',5482):dict(L=11.6,mur='DDD3BF',bal=[(.1,11.5,5.3,H,1.)],bd=[9.8,14.2],e=[
 V(1.05,3.4,2.85,'chaussures',AN,.12),D(3.95,5.45,2.85,'chaussures',AN),V(6.0,8.7,2.85,'chaussures',AN,.12),A(.95,9.4,.35,3.85,'EDE8DC',.08),T(4.9,3.38,'éram',.46,'2A2A2A','G',.1),A(1.1,9.1,3.88,4.02,'4A4B4B',.2),P(9.7,10.5,3.0,'8F877A','porte_s')]),
('g',2839):dict(L=12.6,mur='E3D9C4',f='M',bd=[4.1,7.9,11.7],e=[
 V(1.1,4.0,2.75,'banque','6E7780',.12,(2.5,),(),'sarcelle'),D(5.45,6.75,2.9,'banque','6E7780','sarcelle'),V(8.3,11.0,2.75,'banque','6E7780',.12,(9.7,),(),'sarcelle'),*[A(a,b,2.77,2.95,'1F7F8C',.02) for a,b in((1.1,2.5),(8.3,9.6))],*[A(a,b,2.77,2.95,'25408C',.02) for a,b in((2.5,4.0),(9.6,11.0))],A(1.05,4.15,3.2,3.35,'25408C',.12),A(8.25,11.2,3.2,3.35,'25408C',.12),*bande(5.35,7.1,2.98,3.65,'2A8794','CIC',.42,BL,'G',None,.4)]),
('g',4979):dict(L=8.3,mur='DDD2BC',bd=[4.4,7.9,10.5,13.1,15.7],bal=[(.1,8.2,4.75,O_,.95)],gd={0:0},e=[
 V(.2,2.3,3.0,'cosmetique','3C3E42',.12,(1.3,),(),'rouge'),D(2.4,3.0,3.0,'cosmetique','3C3E42','rouge'),V(3.1,5.2,3.0,'cosmetique','3C3E42',.12,(),(),'rouge'),A(.05,5.45,.35,4.0,'3C3E42',.08),T(2.8,3.5,'SFR',.5,BL,'G',.1),F(5.75,3.55,'SFR','D2342A',BL,.9,.55,'G'),V(5.95,7.95,2.55,'vide','8A857C',.2),A(5.6,8.2,.35,3.9,'8F8A80',.07)]),
('g',7097):dict(L=16.2,mur='E0D3B6',bd=[5.0,10.1,13.7],bal=[(.1,16.1,5.35,H,1.)],e=[
 D(1.5,2.8,3.2,'banque',NO,'orange'),V(1.5,2.8,4.25,'vide','D9D6CC',0,(),(),'n',.5,3.6),*bande(1.45,2.85,3.24,3.56,'D9582E','EXPERTS COMPTABLES',.13,BL,'G',None,.02),G(1.5,2.8,4.25,.55),
 V(4.4,6.3,4.15,'vide','3F4A46',.05,(),(2.9,)),P(7.1,8.15,4.0,'2E2B28','porte_s'),V(9.8,11.55,4.1,'affiche','3F4A46',.1,(),(2.9,),'rose',.3),V(12.75,14.7,4.1,'affiche','3F4A46',.1,(),(2.9,),'rose',.3),*[C(a,b,.5,4.6,.08) for a,b in((.35,1.35),(2.95,4.2),(6.45,6.95),(9.2,9.7),(11.75,12.6),(14.9,15.7))]]),
('g',3759):dict(L=16.8,mur='E4DCCA',f='M',bd=[8.5,12.0,15.5],bal=[(.1,16.7,4.85,O_,1.1)],e=[
 V(.7,2.6,2.8,'optique',AN,.15),D(2.7,3.7,2.8,'optique',AN),V(3.8,4.7,2.8,'optique',AN,.15),A(.1,5.2,.35,4.3,'E9E1CF',.05),T(2.6,3.35,'Antoine Boucault',.34,'1F1D1B','s',.07),T(2.6,3.0,'OPTICIENS',.13,'1F1D1B','G',.07),
 V(6.9,8.5,3.25,'affiche','2E3A3A',.5,(),(),'rose',1.),D(11.15,14.1,3.25,'pharmacie','2E3A3A','vert'),A(6.5,9.25,.35,3.33,'2E3A3A',.08),A(9.27,10.85,.35,3.33,'E9E1CF',.04),A(10.9,15.4,.35,3.33,'2E3A3A',.08),A(6.5,15.4,3.34,3.41,'C2392F',.12),*bande(6.5,15.4,3.42,4.1,'2B3737','GRANDE PHARMACIE GRÉGOIRE',.36,BL,'G',11.0),('+',16.0,3.2)]),
('c',270):dict(L=10.6,mur='E3DDD0',f='M',bd=[4.9,7.8,11.7],gd={0:1},e=[
 V(.2,1.15,3.0,'optique','4A4038',.15),D(1.85,3.15,3.0,'optique','4A4038'),A(.1,3.6,.35,4.0,'EFEBE2',.05),T(1.75,3.62,'Bijou Brigitte',.32,'5A4636','s',.07),D(4.4,5.15,2.75,'salle','8A6A34','jaune'),A(3.85,5.6,.35,3.7,'262423',.07),S(3.7,5.7,3.95,1.2,'2A2B2D','HIÉLY','DCE8D8',.16),T(4.7,4.55,'HIÉLY LUCULLUS',.36,'3A3632','G',.04),V(6.1,8.15,3.0,'mode','D9D5CA',.3)]),
('c',264):dict(L=11.5,mur='E4DAC6',f='C',bd=[5.0,7.8,10.7,13.6],e=[
 V(1.2,4.0,3.05,'mode','E9E6DF',.25,(),(),'rouge'),D(5.0,7.3,3.05,'mode','4A4C4E','rouge',1.,2.6),V(8.2,10.9,3.05,'mode','E9E6DF',.25,(),(),'rouge'),A(.25,11.25,.35,4.6,'F2F0EA',.05),T(6.2,3.95,'TEZENIS',.56,'3D3F42','G',.07),T(6.9,3.52,'lingerie',.2,'3D3F42','G',.07),F(10.9,3.9,'TEZENIS',NO,BL,.7,.4,'G')]),
('c',262):dict(L=10.4,mur='E0D6C2',f='M',bd=[7.0,13.6],e=[
 V(.9,2.95,2.95,'chaussures','8C8780',.1),D(3.1,4.2,2.6,'chaussures','8C8780'),V(4.3,5.35,2.95,'chaussures','8C8780',.1),D(5.5,6.6,2.6,'chaussures','8C8780'),V(6.75,10.2,2.95,'chaussures','8C8780',.1,(8.5,)),A(.15,10.3,3.0,3.5,'8D8578',.12),*bande(5.4,6.72,2.62,2.98,'D9D4C8','CANON SHOES',.2,'2B4A8C','G',None,.13),*bande(2.99,4.27,2.62,2.98,'D9D4C8','CANON SHOES',.2,'2B4A8C','G',None,.13)]),
('c',2856):dict(L=12.6,mur='DDD3BE',bd=[8.8,12.9],bal=[(.1,12.5,4.45,H,1.)],gd={0:0},e=[
 V(2.1,6.2,3.05,'fournil','6E5A44',.85,(),(),'rose'),A(2.0,6.3,.45,1.05,'3A2E27',.12),S(2.0,12.5,4.05,1.1,'C9CED2','LE FESTIVAL DES GLACES','3B4654',.2),T(4.15,3.27,'GELATERIA · GLACES À EMPORTER',.16,'5A4632','G',.04),D(7.5,8.8,3.2,'salle','A0714A','jaune'),V(9.85,12.4,3.1,'salle','A0714A',.55,(10.7,11.55),(2.45,),'jaune')]),
}
from facades_teint import FAC # rue des Teinturiers
import facades_carr;FAC={**FAC,**facades_carr.FAC} # rue Carreterie
GEN=dict(mode='clothes boutique fashion tailor bag leather fabric second_hand variety_store sports',chaussures='shoes',cosmetique='cosmetics perfumery beauty hairdresser massage soap e-cigarette mobile_phone electronics',banque='bank insurance estate_agent travel_agency bureau_de_change office',fournil='bakery pastry confectionery chocolate ice_cream fast_food deli butcher cheese',salle='restaurant cafe bar pub hotel wine_bar nightclub',super='supermarket convenience greengrocer alcohol wine tobacco newsagent',optique='optician jewelry watches hearing_aids',pharmacie='pharmacy chemist')
GEN={g:k for k,v in GEN.items() for g in v.split()}
def genre(nm):
    """type d'intérieur d'un commerce OSM, codé dans la teinte de la vitre"""
    k=GEN.get(nm['g']) if nm else None
    if k is None:return None
    q=sum(map(ord,nm['nom']));return(K[k]/255,.35+.65*((q*37)%100)/100,(q%8)/255)
def degage(INST,W):
    """retire les stores supposés devant les façades redessinées"""
    M=[W[i] for (s,i) in FAC if s==SEC and i<len(W)];n=0
    if not M:return
    for k in [k for k in INST if k.startswith('store_')]:
        o=[]
        for q in INST[k]:
            p=np.array(q[:2]);d=min((abs((p-w['a'])@w['N'])+max(0,-(p-w['a'])@((w['c']-w['a'])/w['L']),(p-w['a'])@((w['c']-w['a'])/w['L'])-w['L']) for w in M),default=9)
            if d<1.6:n+=1
            else:o.append(q)
        INST[k]=o
    print('stores supposés retirés rue de la République',n)
def bati(W):
    """teinte et famille imposées par immeuble"""
    R={}
    for (s,i),q in FAC.items():
        if s==SEC and i<len(W):
            assert abs(W[i]['L']-q['L'])<.35,(i,W[i]['L'],q['L']);d=dict(f=q.get('f','H'),mur=hx(q['mur']),taille=q.get('f','H') in 'HC');
            if 'taille' in q:d['taille']=bool(q['taille'])
            for k in('cad','volet','porte','fen'):
                if k in q:d[k]=q[k]
            R[W[i]['b']]=d
    return R
def etages(q,r):
    r=dict(r,rdc=[]) if r else dict(etages=[],rdc=[],bandeaux=[])
    if 'et' in q:r['etages']=[dict(z0=e[0],z1=e[1],w=e[2],fen=[(x,e[2],1) for x in e[3]],garde=e[4],**(dict(volet=1,clos=e[5]>1) if len(e)>5 and e[5] else {})) for e in sorted(q['et'],key=lambda e:e[:3])]
    else:
        E=[{k:v for k,v in e.items() if k!='volet'} for e in r['etages']]
        for k,g in q.get('gd',{}).items():
            if k<len(E):E[k]['garde']=g
        r['etages']=[e for k,e in enumerate(E) if k not in q.get('saute',())]
    if 'bd' in q:r['bandeaux']=q['bd']
    return r
def rdc(s,S_,q,L,u,an,Q,pied,ouvre,O,z,cl,col,mat,f):
    """pose les éléments de la description ; z = altitude de la base du relevé"""
    bl=lambda x0,x1,z0,z1,c,e,y=0.:s.bloc(Q((x0+x1)/2,y+e/2),an,(x1-x0)/2,abs(e)/2,z+z0,z+z1,c)
    def cadre(x0,x1,za,zb,c,m,t):
        E=.055;y=-.15
        for a,b in((x0,x0+E),(x1-E,x1)):s.bloc(Q((a+b)/2,y+.045),an,(b-a)/2,.045,za,zb,c)
        for a,b in((za,za+E),(zb-E,zb)):s.bloc(Q((x0+x1)/2,y+.045),an,(x1-x0)/2-E,.045,a,b,c)
        for x in m:s.bloc(Q(x,y+.04),an,.028,.04,za+E,zb-E,c)
        for h in t:s.bloc(Q((x0+x1)/2,y+.04),an,(x1-x0)/2-E,.04,z+h-.03,z+h+.03,c)
    def signe(x,h,t,l,ht,c,p,e,lu,g='dev',**k):s.SIG.append(dict(nom=t,g=g,p=[*map(float,Q(x,e)),float(z+h)],an=an,l=float(l),h=float(ht*1.25),col=[.5,.5,.5],fond=0,vu=1,fg=np.round(hx(c),3).tolist(),pol=p,ht=float(ht),lu=float(lu),**k))
    EL=q['e'];rate=[]
    for e in EL: # percements d'abord
        k=e[0]
        if k in 'VRPN' and len(k)==1:
            x0,x1,z1=e[1:4];g=pied((x0+x1)/2);x0,x1=max(x0,.13),min(x1,L-.13);zb=z+z1
            z0=dict(V=lambda:e[11],R=lambda:e[5],P=lambda:e[6],N=lambda:e[5])[k]();za=g+.02+(e[6] if k=='V' else 0) if z0 is None else z+z0
            if not ouvre(x0,x1,za,zb,.04):rate.append((k,x0,x1,round(za-z,2),z1));continue
            m=(x0+x1)/2;w=x1-x0;h=zb-za
            if k=='V':
                c=hx(e[5]);s.pose('vitre_b',Q(m,-.18),za,an,(1,w,h),1,(K['etage' if z0 is not None and z0>4 else e[4]]/255,e[10],AC[e[9]]/255));cadre(x0,x1,za,zb,c,e[7],e[8])
                if e[6]==0 and z0 is None:bl(x0,x1,za-z-.02,za-z+.05,hx('9A9488'),-.16)
            elif k=='R':s.pose('porte_r',Q(m,-.16),za,an,(1,w,h),1,hx(e[4]))
            elif k=='P':s.pose(e[5],Q(m,-.2),za,an,(1,w,h),1,hx(e[4]))
            else:s.pose('bloc',Q(m,-.24),za,an,(.06,w,h),1,hx(e[4]))
    def panneau(x0,x1,z0,z1,c,ep):
        """plaque en applique, découpée au droit des baies"""
        X=sorted({x0,x1,*[min(max(o[j],x0),x1) for o in O if len(o)==4 and o[2]<z+z1-.01 and o[3]>z+z0+.01 for j in(0,1)]})
        for a,b in zip(X[:-1],X[1:]):
            if b-a<.015:continue
            m=(a+b)/2;Z=[z0]
            for o in sorted([o for o in O if len(o)==4 and o[0]<m<o[1]],key=lambda o:o[2]):Z+=[min(max(o[2]-z,z0),z1),min(max(o[3]-z,z0),z1)]
            Z.append(z1)
            for i in range(0,len(Z),2):
                if Z[i+1]-Z[i]>.015:s.pose('panneau',Q(m,ep/2),z+Z[i],an,(ep,b-a,Z[i+1]-Z[i]),1,c)
    for e in EL:
        k=e[0]
        if k=='A':
            x0,x1,z0,z1,c,ep=e[1:]
            if ep<0:s.bloc(Q((x0+x1)/2,ep),an,(x1-x0)/2,.02,z+z0,z+z1,hx(c))
            else:panneau(max(x0,.0),min(x1,L),max(z0,pied((x0+x1)/2)-z-.05) if z0<.7 else z0,z1,hx(c),ep)
        elif k=='T':x,h,t,ht,c,p,ep,l,lu=e[1:];signe(x,h,t,l or min(L,ht*.8*len(t)+.5),ht,c,p,ep+.004,lu)
        elif k=='F':x,h,t,bg,c,l,ht,p=e[1:];s.SIG.append(dict(nom=t,g='drapeau',p=[*map(float,Q(min(x,L-.05),.12+l/2)),float(z+h)],an=an,l=float(l),h=float(ht),col=np.round(hx(bg),3).tolist(),fond=1,vu=1,fg=np.round(hx(c),3).tolist(),pol=p,lu=.8))
        elif k=='S':
            x0,x1,h,av,c,t,fg,ht,p=e[1:];hh=.26+.28*av;s.pose('banne',Q((x0+x1)/2,.03),z+h,an,(av,x1-x0,hh),1,hx(c))
            if t:signe((x0+x1)/2,h-hh*(1-.13/hh)+.0,t,x1-x0-.1,ht,fg,p,av+.05,.3)
        elif k=='C':
            x0,x1,z0,z1,ep=e[1:];z0=max(z0,pied((x0+x1)/2)-z-.05);bl(x0-.05,x1+.05,z0,z0+.55,cl*.95,ep+.05);n=max(1,int(round((z1-z0-.8)/.42)));hh=(z1-z0-.8)/n
            for i in range(n):bl(x0,x1,z0+.55+i*hh+.012,z0+.55+(i+1)*hh-.012,cl*(1. if i%2 else .97),ep*(1. if i%2 else .72))
            bl(x0-.06,x1+.06,z1-.25,z1-.1,cl,ep+.07);bl(x0-.1,x1+.1,z1-.1,z1,cl,ep+.12)
        elif k=='G':x0,x1,z1,fl,c=e[1:];s.pose('cad_ep',Q((x0+x1)/2),z+z1-fl,an,(1,x1-x0,fl),1,col if c is None else hx(c)) if fl>.05 else None
        elif k=='g':x0,x1,z1,fl=e[1:];s.pose('cad_ar',Q((x0+x1)/2),z+z1,an,(1,x1-x0,fl),1,cl)
        elif k=='X': # marquise de zinc sur toute la longueur
            x0,x1,h,hh,av,c=e[1:];s.pose('banne',Q((x0+x1)/2,.02),z+h+hh+.2,an,(av,x1-x0,hh),1,hx(c));bl(x0,x1,h-.05,h+.1,hx('E9E5DB'),av*.9)
        elif k in('+','K'):s.SIG.append(dict(nom='Pharmacie' if k=='+' else 'Tabac',g='croix' if k=='+' else 'carotte',p=[*map(float,Q(min(e[1],L-.1),.62)),float(z+e[2])],an=an,l=.8,h=.8,col=[.1,.3,.2],fond=1,vu=1))
    for b in q.get('bal',()): # balcons filants, à leur vraie longueur
        x0,x1,h,gt,av=b[:5];c=cl if gt=='garde_b' else hx(b[5]) if len(b)>5 else hx('1E2022');x0,x1=max(x0,.02),min(x1,L-.02);n=max(1,int(round((x1-x0)/1.4)));w=(x1-x0)/n;s.pose('dalle',Q((x0+x1)/2),z+h,an,(av/.86,x1-x0,1),1,cl);hg=.95
        for i in range(n):s.pose(gt,Q(x0+(i+.5)*w,av-.09 if gt!='garde_b' else av-.16),z+h,an,(1,w,hg),1,c)
        for x,sg in((x0+.03,0),(x1-.03,0)):
            if av>.4:s.pose(gt,Q(x,av/2-.02),z+h,an+np.pi/2,(1,max(.2,av-.12),hg),1,c)
        for i in range(n+1):
            xc=min(x1-.14,max(x0+.14,x0+i*w))
            if any(e[0]=='T' and abs(xc-e[1])<(e[8] or e[4]*.62*len(e[3]))/2+.2 and h-1.<e[2]+e[4]/2 and e[2]<h for e in EL):continue
            s.pose('console',Q(xc),z+h-.18,an,(min(1.,av),1,.8),1,cl)
    if rate:print('devanture',SEC,'percements refusés',rate)
def protos(M):
    P={};K1=(1.,1.,1.)
    m=M();n=8 # banne : toile tendue et lambrequin (x avancée 1, z 0 -> -1)
    m.add([[0,-.5,0],[1,-.5,-.52],[1,.5,-.52],[0,.5,0]],[[0,1,2],[0,2,3]],K1);m.add([[1,-.5,-.52],[1,-.5,-1],[1,.5,-1],[1,.5,-.52]],[[0,1,2],[0,2,3]],(.94,.94,.94))
    m.add([[.0,-.5,-.02],[.99,-.5,-.55],[.99,.5,-.55],[.0,.5,-.02]],[[0,2,1],[0,3,2]],(.55,.55,.55))
    for y,g in((-.5,1),(.5,0)):m.add([[0,y,0],[1,y,-.52],[0,y,-.10]],[[0,2,1] if g else [0,1,2]],(.85,.85,.85))
    P['banne']=m.fin()
    m=M();m.box((0,0,.5),(1,1,1),K1,True);P['panneau']=m.fin()
    m=M();h=1/26 # rideau à lames
    for i in range(26):m.add([[.0,-.5,i*h],[.0,.5,i*h],[.022,.5,(i+.35)*h],[.022,-.5,(i+.35)*h],[.0,.5,(i+1)*h],[.0,-.5,(i+1)*h]],[[0,1,2],[0,2,3],[3,2,4],[3,4,5]],(.92,.92,.92) if i%2 else K1)
    P['porte_r']=m.fin()
    def arc(m,plein):
        t=np.linspace(0,np.pi,17);p=[(.5*np.cos(a),np.sin(a)) for a in t]
        for (y0,z0),(y1,z1) in zip(p[:-1],p[1:]):
            if plein: # écoinçons au nu du mur, puis intrados
                m.add([[.004,y0,z0],[.004,y0,1.03],[.004,y1,1.03],[.004,y1,z1]],[[0,1,2],[0,2,3]],(.96,.96,.96));m.add([[.0,y0,z0],[-.3,y0,z0],[-.3,y1,z1],[0,y1,z1]],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],(.72,.72,.72))
            q=lambda y,z,r:(y*(1+r),z*(1+r*.55)+(0));a0,b0=q(y0,z0,.13),q(y1,z1,.13)
            m.add([[.06,y0,z0],[.06,*a0],[.06,*b0],[.06,y1,z1]],[[0,1,2],[0,2,3]],K1);m.add([[.0,*a0],[.0,*b0],[.06,*b0],[.06,*a0]],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],(.85,.85,.85));m.add([[.0,y0,z0],[.06,y0,z0],[.06,y1,z1],[.0,y1,z1]],[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],(.8,.8,.8))
        m.box((.05,0,1.04),(.14,.09,.20),K1,True)
    m=M();arc(m,True);P['cad_ep']=m.fin();m=M();arc(m,False);P['cad_ar']=m.fin()
    m=M() # balustrade de pierre
    m.box((.0,0,.06),(.24,1,.12),K1,True);m.box((.0,0,.93),(.26,1,.14),K1,True)
    for y in np.linspace(-.42,.42,6):m.rev([(.045,.12),(.075,.22),(.075,.36),(.035,.58),(.035,.72),(.06,.86)],6,(.95,.95,.95),(0,y))
    P['garde_b']=m.fin();return P

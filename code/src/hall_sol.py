"""Sol du hall de l'université et de son seuil : dalles de pierre au lieu des pavés de la rue (retouche de pave.png du secteur est, à relancer après revet)."""
import cv2,numpy as np
H=394;Q=[(177.,187.6),(193.5,190.4),(196.5,194.),(193.,213.),(175.5,210.),(176.5,193.)];p='site/data/est/pave.png';I=cv2.imread(p,cv2.IMREAD_UNCHANGED);n=I.shape[0]
cv2.fillPoly(I,[np.array([[(x+H)/(2*H)*n,(H-y)/(2*H)*n] for x,y in Q]).round().astype('i4')],[0,153,90]);cv2.imwrite(p,I) # bleu libre, vert direction de pose, rouge matière 3 x 30

"""Retouches du terrain du centre, à relancer après sol.py : parvis de Saint-Agricol et voie est de la porte du Rocher.
Sans effet si elles sont déjà faites."""
import pickle,eglises,portes_ville
T=pickle.load(open('data/terrain.pkl','rb'));T=portes_ville.sol_rocher(eglises.sol_agricol(T));pickle.dump(T,open('data/terrain.pkl','wb'))

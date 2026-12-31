"""Données IGN et OpenStreetMap du carré de la porte de la Ligne"""
import sys,os;sys.path.insert(0,'voies');from secteurs import S
s=open('ouest/acq.py',encoding='utf8').read();os.chdir('ligne');exec(compile(s.replace('844258,6318550','%d,%d'%S['ligne']['o']),'ligne','exec'),globals())

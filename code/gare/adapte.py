import re,glob,shutil,os
# secteur 2 : même chaîne, carré de 784 m (demi-côté 392), origine L93 (844950, 6317858)
KEEP={'acq2.py','osm2.py','lidar2.py','sfm2.py','lot.sh'}
for f in glob.glob('../src/*.py'):
    n=os.path.basename(f);s=open(f,encoding='utf8').read()
    s=s.replace('845000','844950').replace('6318600','6317858').replace('6318700','6317958')
    if n in('build_geo.py','terrain.py','rasters.py','walls.py','toits.py','roofs.py','solmasque.py','rue.py','export.py','scene.py','ombres.py','aplanit.py','facades.py','fac.py','georef2.py'):
        for a,b in(('-430,-420,800,820','-472,-462,884,984'),('box(-430,-420,370,480)','box(-472,-462,412,522)'),('480-352','522-394'),('int(420+352)','int(462+394)'),('int(430+352)','int(472+394)'),('420-352','462-394'),('430-352','472-394'),('[68:772,78:782]','[68:856,78:866]'),('-352+430','-394+472'),('int(y+420),int(x+430)','int(y+462),int(x+472)')):s=s.replace(a,b)
        for a,b in((r'\b430\b','472'),(r'\b420\b','462'),(r'\b352\b','394'),(r'\b704\b','788'),(r'\b703\b','787'),(r'\b3520\b','3940'),(r'\b1408\b','1576'),(r'\b701\b','785'),(r'349\.75','391.75'),(r'\b350\b','392'),(r'\b351\b','393'),(r'\b349\b','391'),(r'\b348\b','390'),(r'\b365\b','407'),(r'\b351\.','393.'),(r'\b350\.','392.')):s=re.sub(a,b,s)
    open('src/'+n,'w',encoding='utf8').write(s)

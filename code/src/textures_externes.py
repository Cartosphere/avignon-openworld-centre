"""Sort les images des deux modèles : tx/ (pleine définition) et tx_l/ (moitié, pour téléphone). Géométrie inchangée.
Usage : python src/textures_externes.py <dossier source> <dossier visite/data>"""
import struct,json,io,sys,os,hashlib
from PIL import Image
S,D=sys.argv[1:3];Image.MAX_IMAGE_PIXELS=None
for sub in(sys.argv[3].split(',') if len(sys.argv)>3 else('','gare/','est/','ouest/')):
    b=open(f'{S}/{sub}avignon.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=20+n+8;bv=j['bufferViews'];out=[];w={};data=bytearray();tot=[0,0]
    for k in('tx','tx_l'):os.makedirs(f'{D}/{sub}{k}',exist_ok=True)
    vi={g['bufferView'] for g in j['images'] if 'bufferView' in g}
    for i,g in enumerate(j['images']):
        v=bv[g.pop('bufferView')];d=b[B+v.get('byteOffset',0):][:v['byteLength']];nom=f'{i:02d}.jpg';open(f'{D}/{sub}tx/{nom}','wb').write(d);im=Image.open(io.BytesIO(d));t=max(im.size);k=.5 if t>600 else 1
        o=io.BytesIO();im.resize([max(4,round(x*k)) for x in im.size],Image.LANCZOS).save(o,'JPEG',quality=84,subsampling=0 if k==1 else 2);open(f'{D}/{sub}tx_l/{nom}','wb').write(o.getvalue());g['uri']='tx/'+nom;tot[0]+=len(d);tot[1]+=len(o.getvalue())
    for i,v in enumerate(bv):
        if i in vi:continue
        while len(data)%4:data.append(0)
        o=v.get('byteOffset',0);v['byteOffset']=len(data);data+=b[B+o:B+o+v['byteLength']];w[i]=len(out);out.append(v)
    while len(data)%4:data.append(0)
    for a in j['accessors']:
        if 'bufferView' in a:a['bufferView']=w[a['bufferView']]
    j['bufferViews']=out;j['buffers']=[{'byteLength':len(data)}];t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
    open(f'{D}/{sub}avignon.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(t)+len(data))+struct.pack('<I4s',len(t),b'JSON')+t+struct.pack('<I4s',len(data),b'BIN\0')+data);print(sub or '/',len(data)//1000,'ko, textures',[x//1000 for x in tot])

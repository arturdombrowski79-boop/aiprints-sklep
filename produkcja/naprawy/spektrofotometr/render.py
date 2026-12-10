import numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from stl import mesh
fig=plt.figure(figsize=(14,10))
for i,(f,t,v) in enumerate([('zaczep-C-kopia.stl','C – kopia odłamka (widełki), izometria',(22,-55)),('zaczep-C-kopia.stl','C – widok z przodu (stopień, łuk ramienia)',(0,-90)),('zaczep-A-nakladka.stl','A – nakładka z ramieniem i haczykiem',(20,-60)),('zaczep-A-nakladka.stl','A – widok z boku (szczelina na ściankę)',(0,0)),('zaczep-B-szyna.stl','B – szyna do wklejenia odłamka',(35,-50))]):
    m=mesh.Mesh.from_file(f); ax=fig.add_subplot(2,3,i+1,projection='3d')
    n=m.normals/ (np.linalg.norm(m.normals,axis=1)[:,None]+1e-9); sh=0.35+0.65*np.clip(n@np.array([0.4,-0.5,0.77]),0,1)
    pc=Poly3DCollection(m.vectors,facecolors=[(0.95*s,0.45*s,0.15*s) for s in sh],edgecolor='none'); ax.add_collection3d(pc)
    p=m.vectors.reshape(-1,3); c=(p.max(0)+p.min(0))/2; r=(p.max(0)-p.min(0)).max()/2
    ax.set_xlim(c[0]-r,c[0]+r);ax.set_ylim(c[1]-r,c[1]+r);ax.set_zlim(c[2]-r,c[2]+r)
    ax.view_init(*v); ax.set_title(t,fontsize=10); ax.set_xlabel('mm')
plt.suptitle('Zaczep czujnika koloru HP Latex – projekt do druku 3D (wymiary szacunkowe – zmierz!)')
plt.tight_layout(); plt.savefig('podglad.png',dpi=130)

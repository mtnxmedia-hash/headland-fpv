"""Turn the downloads from fetch.py into the game's terrain file: python3 bake.py <work folder> <out.js>
The road is carved smooth, and a tree is placed wherever the photo shows one. <work folder>/bake.jpg is a preview."""
import json,base64,numpy as np,tifffile,sys
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image
DIR,OUT=sys.argv[1:3];m=json.load(open(DIR+'/meta.json'));bb=m['bb'];SZ=bb[2]-bb[0];N=400;CELL=SZ/N
Z=tifffile.imread(DIR+'/dem.tif').astype(float);I=tifffile.imread(DIR+'/img.tif').astype(float);px=SZ/800
W=np.array(m['way'])
S=np.r_[0,np.cumsum(np.hypot(*np.diff(W,axis=0).T))]
s=np.arange(m['A'],m['B']+1,2.);E=np.c_[np.interp(s,S,W[:,0]),np.interp(s,S,W[:,1])]
cx,cy=(bb[0]+bb[2])/2,(bb[1]+bb[3])/2;P=np.c_[E[:,0]-cx,cy-E[:,1]] # game metres: x east, z south
P=np.c_[nd.gaussian_filter1d(P[:,0],3.5,mode='nearest'),nd.gaussian_filter1d(P[:,1],3.5,mode='nearest')] # round the mapped corners off
q=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];L=q[-1];n=int(L/2);u=np.linspace(0,L,n);P=np.c_[np.interp(u,q,P[:,0]),np.interp(u,q,P[:,1])]
smp=lambda A,x,z,k:nd.map_coordinates(A,[(z+SZ/2)/k,(x+SZ/2)/k],order=1,mode='nearest')
H=nd.gaussian_filter1d(np.median([smp(Z,P[:,0]+a,P[:,1]+b,px) for a in(-1.5,0,1.5) for b in(-1.5,0,1.5)],axis=0),7,mode='nearest')
gx,gz=np.meshgrid(np.arange(N+1)*CELL-SZ/2,np.arange(N+1)*CELL-SZ/2)
G=smp(Z,gx.ravel(),gz.ravel(),px).reshape(gx.shape)
tree=cKDTree(P);dist,idx=tree.query(np.c_[gx.ravel(),gz.ravel()],k=6)
w=1/(dist**2+1);h=(H[idx]*w).sum(1)/w.sum(1);D=dist[:,0];t=np.clip((D-8.6)/(17-8.6),0,1);t=t*t*(3-2*t)
G2=(h*(1-t)+G.ravel()*t).reshape(G.shape);base=np.floor(G2.min());print('road',round(L),'m, height',H[0].round(),'to',H[-1].round(),'cut/fill near road',np.abs(G2-G)[(D<8).reshape(G.shape)].mean().round(2),'m; steepest grade',(np.abs(np.gradient(H,L/(n-1))).max()*100).round(1),'%')
# photo: colour and what grows where
ip=I.shape[0]/(SZ+px);def_=lambda x,z:((z+SZ/2+px/2)*ip,(x+SZ/2+px/2)*ip)
r,g,b,ir=[nd.gaussian_filter(I[...,k],1.2) for k in range(4)];lum=(r+g+b)/3;nv=(ir-r)/(ir+r+1);green=g-(r+b)/2
con=(lum<72)&(nv>.02);loc=nd.uniform_filter(lum,45);tex=np.sqrt(np.maximum(nd.uniform_filter(lum**2,11)-nd.uniform_filter(lum,11)**2,0));leaf=(lum>=62)&(green>10)&(nv>.22)&(tex>11)&(lum<112)
con=nd.gaussian_filter(con.astype(float),3);leaf=nd.gaussian_filter(leaf.astype(float),3)
at=lambda A,x,z:nd.map_coordinates(A,def_(x,z),order=1,mode='nearest')
# ground colour: the photo with the dark tree tops painted out from the open ground around them
op=(nd.maximum_filter(con,9)<.12)&(lum>78)&(nd.maximum_filter(leaf,5)<.5);ii=nd.distance_transform_edt(~op,return_distances=False,return_indices=True)
col=np.stack([nd.gaussian_filter(nd.gaussian_filter(I[...,k],1.5)[ii[0],ii[1]],np.where(1,7,7)[()]) for k in range(3)],-1)
sharp=np.stack([nd.gaussian_filter(I[...,k],1.5) for k in range(3)],-1);m_=nd.gaussian_filter(op.astype(float),4)[...,None]**2;col=col*(1-m_)+sharp*m_
C=np.stack([at(col[...,k],gx.ravel(),gz.ravel()) for k in range(3)],-1);bad=~np.isfinite(C).all(1)|(C.sum(1)<60);C[bad]=[96,92,70]
ff=np.clip(at(nd.gaussian_filter(con,7),gx.ravel(),gz.ravel())*1.5,0,1)[:,None];C=C*np.array([.70,.68,.62]);C=C*(1-ff*.85)+np.array([62,55,39])*ff*.85;C=C.clip(0,255);im=Image.fromarray(C.reshape(N+1,N+1,3).astype('uint8')).quantize(48,method=Image.MEDIANCUT,dither=0);pal=np.array(im.getpalette()[:48*3]).reshape(-1,3);ci=np.array(im)
# trees by spacing: thick beside the road, thinner far off
rng=np.random.default_rng(4);out=[];cell={}
c=np.c_[rng.uniform(-SZ/2+6,SZ/2-6,420000),rng.uniform(-SZ/2+6,SZ/2-6,420000)];dd=tree.query(c)[0];a=at(con,c[:,0],c[:,1]);l=at(leaf,c[:,0],c[:,1])
for i in np.argsort(dd):
    if dd[i]<8.4:continue
    k=0 if a[i]>.45 else 1 if l[i]>.35 else -1
    if k<0:continue
    sp=(3.8 if dd[i]<30 else 4.6 if dd[i]<90 else 6)*(1.25 if k else 1);x,z=c[i];o=int(x//sp),int(z//sp)
    if any((x-X)**2+(z-Y)**2<sp*sp for e in range(-1,2) for f in range(-1,2) for X,Y in cell.get((sp,o[0]+e,o[1]+f),())):continue
    cell.setdefault((sp,*o),[]).append((x,z));out.append((x,z,k,dd[i]))
O=np.array(out);print('trees',len(O),'conifer',int((O[:,2]==0).sum()),'within 30 m',int((O[:,3]<30).sum()))
# the mountains around it: 40 m grid, 3.6 km across, with more forest out to the fog
FZ=tifffile.imread(DIR+'/fdem.tif').astype(float);FI=np.load(DIR+'/fimg.npy').astype(float);FS=3600.;FN=90;fx,fz=np.meshgrid(np.linspace(-1800,1800,FN+1),np.linspace(-1800,1800,FN+1))
fs=lambda A,x,z:nd.map_coordinates(A,[(z+1800)/FS*A.shape[0]-.5,(x+1800)/FS*A.shape[1]-.5],order=1,mode='nearest')
FH=fs(FZ,fx.ravel(),fz.ravel()).reshape(fx.shape);have=FI[...,:3].sum(-1)>0
# match this photo set to the detailed one where they overlap
ax,az=np.meshgrid(np.linspace(-580,580,150),np.linspace(-580,580,150));ax,az=ax.ravel(),az.ravel();for_=[(np.stack([at(nd.gaussian_filter(I[...,k],6),ax,az) for k in range(3)],-1).mean(0)),np.stack([fs(FI[...,k],ax,az) for k in range(3)],-1).mean(0)];FI=(FI*(for_[0]/for_[1])).clip(0,255)
fl=FI.mean(-1);fcon=nd.gaussian_filter(((fl<70)&(FI[...,1]>=FI[...,0]*.97)&have).astype(float),2);print('forest share, detailed vs wide photo',at(con,ax,az).mean().round(2),fs(fcon,ax,az).mean().round(2))
c=np.c_[rng.uniform(-1790,1790,200000),rng.uniform(-1790,1790,200000)];r_=np.abs(c).max(1);c=c[(r_>SZ/2)];r_=np.abs(c).max(1);f=fs(fcon,c[:,0],c[:,1]);cell={};no=0
for i in np.argsort(r_):
    if f[i]<.45 or no>13000:continue
    sp=9 if r_[i]<800 else 13 if r_[i]<1150 else 19;x,z=c[i];o=int(x//sp),int(z//sp)
    if any((x-X)**2+(z-Y)**2<sp*sp for e in range(-1,2) for g_ in range(-1,2) for X,Y in cell.get((sp,o[0]+e,o[1]+g_),())):continue
    cell.setdefault((sp,*o),[]).append((x,z));out.append((x,z,0,999));no+=1
O=np.array(out);print('far trees',no,'photo coverage',have.mean().round(2))
FC=np.stack([fs(nd.gaussian_filter(FI[...,k],5),fx.ravel(),fz.ravel()) for k in range(3)],-1)*np.array([.70,.68,.62]);q_=np.clip(fs(nd.gaussian_filter(fcon,5),fx.ravel(),fz.ravel())*1.4,0,1)[:,None];FC=FC*(1-q_*.8)+np.array([58,56,40])*q_*.8;fq=((FC[:,None,:]-pal[None])**2).sum(-1).argmin(1).astype('u1')
b64=lambda a:base64.b64encode(a.tobytes()).decode()
hh=np.round((G2-base)*100).astype('int32');dl=np.diff(np.c_[np.zeros(N+1,'int32'),hh],axis=1);dl[1:,0]=np.diff(hh[:,0]);assert abs(dl).max()<32768
js=dict(size=SZ,cells=N,base=float(base),h=b64(dl.astype('<i2')),pal=[int(v) for v in pal.ravel()],c=b64(ci.astype('u1')),t=b64(np.round((O[:,:2]+1800)*18).astype('<u2')),k=b64(O[:,2].astype('u1')),far=dict(size=FS,cells=FN,h=b64(np.round((FH-base)*10).astype('<i2')),c=b64(fq)),road=[[round(float(x),1),round(float(z),1)] for x,z in P[::4]])
open(OUT,'w').write('// Real terrain above Cedar City, Utah. Height and colour from USGS 3DEP and NAIP (public domain).\n// Road line (c) OpenStreetMap contributors, ODbL: openstreetmap.org/copyright. Made by tools/terrain.\n(window.HEADLAND_TERRAIN=window.HEADLAND_TERRAIN||{}).cedar='+json.dumps(js,separators=(',',':'))+';\n')
import os;print('file KB',os.path.getsize(OUT)//1024)
# meadow for the drone pad: flattest open spot well inside the loop
o=[(np.ptp(G2[j-3:j+4,i-3:i+4]),gx[j,i],gz[j,i]) for j in range(40,360,4) for i in range(40,360,4) if 25<D.reshape(G.shape)[j,i]<70 and at(con,np.array([gx[j,i]]),np.array([gz[j,i]]))[0]<.03];print('pads',[[round(float(v),1) for v in q] for q in sorted(o)[:5]])
prev=pal[ci].astype('uint8');sh=np.clip(.75+(np.gradient(G2,CELL)[0]-np.gradient(G2,CELL)[1])*.6,.35,1.3)[...,None];v=(prev*sh).clip(0,255).astype('uint8');im=Image.fromarray(v).resize((1000,1000));
from PIL import ImageDraw
dr=ImageDraw.Draw(im);f=1000/SZ
for x,z,k,_ in O:X,Y=(x+SZ/2)*f,(z+SZ/2)*f;dr.ellipse([X-1.6,Y-1.6,X+1.6,Y+1.6],fill=(24,54,38) if k==0 else (96,130,52))
dr.line([((x+SZ/2)*f,(z+SZ/2)*f) for x,z in P],fill=(170,168,166),width=7);im.save(DIR+'/bake.jpg')

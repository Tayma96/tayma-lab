"""uygula.py : hareket.npz -> ayni kemik adli iskelet (mixamorig*).
Blender icinde: import uygula; uygula.uygula(armature, zemin=None)   zemin: f(x,y)->z (engebeli arazi; butun beden yumusakca kalkar)
Komut: blender -b MODEL.blend -P uygula.py -- CIKTI.blend
Iskelet orani farkliysa kalca yuksekligi oranla olceklenir; ayak kilidi yalniz ayni oranda tam tutar (A, B, C ayni)."""
import bpy,sys,os,numpy as np
from mathutils import Matrix,Quaternion
H=os.path.dirname(os.path.abspath(__file__))+'/'
def egri(act,slot,yol,n,T,V,grup):
    from bpy_extras import anim_utils
    bag=anim_utils.action_ensure_channelbag_for_slot(act,slot)
    for i in range(n):
        fc=bag.fcurves.ensure(yol,index=i,group_name=grup); fc.keyframe_points.clear(); fc.keyframe_points.add(len(T)); co=np.empty(2*len(T)); co[::2]=T; co[1::2]=V[:,i]; fc.keyframe_points.foreach_set('co',co); fc.keyframe_points.foreach_set('interpolation',[1]*len(T)); fc.update()
def eylem(o,ad):
    a=bpy.data.actions.new(ad); s=a.slots.new('OBJECT',o.name); ad_=o.animation_data_create(); ad_.action=a; ad_.action_slot=s; return a,s
def uygula(r,zemin=None,npz=H+'hareket.npz'):
    z=np.load(npz); T=z['kare'].astype(float); hz=float(z['kalca_boyu']); b0=r.data.bones['mixamorigHips']; k=b0.head_local.z/hz; kal=z['kalca']*k
    if zemin:
        g=np.array([zemin(x,y) for x,y in z['konum'][:,0,:2]]); w=np.hanning(25);w/=w.sum(); g=np.convolve(np.pad(g,12,'edge'),w,'valid'); M=np.array(z['rest'][0][:3,:3]); M/=np.linalg.norm(M,axis=0); kal=kal+np.outer(g,M[2])
    a,s=eylem(r,'GK_sahne02'); eksik=[]
    for j,n in enumerate(z['kemik']):
        n=str(n); pb=r.pose.bones.get(n)
        if pb is None: eksik.append(n); continue
        pb.rotation_mode='QUATERNION'; egri(a,s,f'pose.bones["{n}"].rotation_quaternion',4,T,z['dortlu'][:,j],n)
        if j==0: egri(a,s,f'pose.bones["{n}"].location',3,T,kal,n)
    def bos(ad,bicim='PLAIN_AXES'):
        e=bpy.data.objects.get(ad) or bpy.data.objects.new(ad,None); e.empty_display_size=.05; e.empty_display_type=bicim
        if not e.users_collection: bpy.context.scene.collection.objects.link(e)
        return e
    e=bos('GK_goz_hedef','SPHERE'); a,s=eylem(e,'GK_goz_hedef'); egri(a,s,'location',3,T,z['goz_hedef'],'goz')
    for K,nm in(('L','Left'),('R','Right')): # ayakkabi: ayak kemigine gore; ayakkabi nesnesi buna baglanir (koca ayakkabi topuktan ayrilir)
        e=bos('GK_ayakkabi_'+K); e.parent=r; e.parent_type='BONE'; e.parent_bone=f'mixamorig{nm}Foot'; e.rotation_mode='QUATERNION'; L=r.data.bones[e.parent_bone].length; a,s=eylem(e,'GK_ayakkabi_'+K); t=z[f'ayakkabi_{K}_t'].copy(); t[:,1]-=L; egri(a,s,'location',3,T,t,'a'); q=np.array([Matrix(m).to_quaternion() for m in z[f'ayakkabi_{K}_R']]); 
        for i in range(1,len(q)): q[i]*=-1 if q[i]@q[i-1]<0 else 1
        egri(a,s,'rotation_quaternion',4,T,q,'a')
    sc=bpy.context.scene; sc.render.fps=24; sc.frame_start=1; sc.frame_end=1718
    if eksik: print('EKSIK KEMIK',eksik)
    return z
def denetle(r,z,kareler=(1,90,181,390,780,960,1080,1104,1155,1260,1330,1540,1640)):
    e=0
    for f in kareler:
        bpy.context.scene.frame_set(f); i=f-int(z['kare'][0])
        for j,n in enumerate(z['kemik']): e=max(e,(r.matrix_world@r.pose.bones[str(n)].head-__import__('mathutils').Vector(z['konum'][i,j])).length)
    print('en buyuk eklem farki mm',round(e*1000,2)); return e
if __name__=='__main__':
    r=[o for o in bpy.data.objects if o.type=='ARMATURE' and 'mixamorigHips' in o.data.bones][0]; z=uygula(r); denetle(r,z); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)

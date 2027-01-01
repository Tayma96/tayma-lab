"""sahne_yeni.py -- CIKTI.png [W H SPP KARE_EL] [blend=YOL] : yeni pencereyi ormana koyar. Üç saydam katman (kat/0,1,2) ayrı düzlemlerde durur, ışığı çevreye ve ele vurur."""
import bpy,sys,os,math; from mathutils import Vector
D='/tmp/claude-0/s/112814600807/scratchpad/s2/stat'; sys.path[:0]=[D,D+'/../../s1']
a=sys.argv[sys.argv.index('--')+1:]; kw=dict(x.split('=',1) for x in a if '=' in x); a=[x for x in a if '=' not in x]; W,H,SPP,KE=[int(x) for x in (a[1:5]+['960','540','32','60'][len(a)-1:])]
bpy.ops.wm.open_mainfile(filepath=D+'/orman.blend'); sc=bpy.context.scene
def pencere(ad,klasor,yer,yon=(0,0,0),en=1.28,kare=None,guc=1.0,isik=9.0,renk=((.30,.66,1),(.50,.30,1))):
    """klasor/0..2/f_0001.png: arka, cam, yazı. kare=N ise N karelik dizi oynar."""
    col=bpy.data.collections.new(ad); bpy.context.scene.collection.children.link(col); kok=bpy.data.objects.new(ad+' kok',None); col.objects.link(kok); kok.location=yer; kok.rotation_euler=yon; h=en*9/16
    for i,(dz,g) in enumerate(((.055,.9),(0,1.0),(-.028,1.25))): # -y izleyiciye bakar
        im=bpy.data.images.load(f'{klasor}/{i}/f_0001.png'); m=bpy.data.materials.new(f'{ad} kat{i}'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
        t=n.new('ShaderNodeTexImage'); t.image=im; t.extension='CLIP'; e=n.new('ShaderNodeEmission'); tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); o=n.new('ShaderNodeOutputMaterial')
        if kare: im.source='SEQUENCE'; t.image_user.frame_duration=kare; t.image_user.use_auto_refresh=True
        e.inputs['Strength'].default_value=guc*g; l.new(t.outputs['Color'],e.inputs['Color']); l.new(t.outputs['Alpha'],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); son=e.outputs[0]
        if i==1: # cam: ışık yanında ince parlak yansıma
            gl=n.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.12; fr=n.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.35; m2=n.new('ShaderNodeMixShader'); l.new(fr.outputs[0],m2.inputs[0]); l.new(son,m2.inputs[1]); l.new(gl.outputs[0],m2.inputs[2]); son=m2.outputs[0]
        l.new(son,mx.inputs[2]); l.new(mx.outputs[0],o.inputs['Surface']); m.cycles.emission_sampling='NONE'
        me=bpy.data.meshes.new(f'{ad} kat{i}'); x,z=en/2,h/2; me.from_pydata([(-x,dz,-z),(x,dz,-z),(x,dz,z),(-x,dz,z)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[k],'uv',q) for k,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; me.materials.append(m); ob=bpy.data.objects.new(f'{ad} kat{i}',me); col.objects.link(ob); ob.parent=kok; ob.visible_shadow=False; ob.visible_diffuse=False
    for s,(yy,rx,r,k) in enumerate(((-.07,math.pi/2,renk[0],1),(.09,-math.pi/2,renk[1],.9))): # öne (yüze, ele) ve arkaya vuran ışık
        L=bpy.data.lights.new(f'{ad} isik{s}','AREA'); L.shape='RECTANGLE'; L.size=en*.8; L.size_y=h*.75; L.energy=isik*k; L.color=r; ob=bpy.data.objects.new(L.name,L); col.objects.link(ob); ob.parent=kok; ob.location=(0,yy,0); ob.rotation_euler=(rx,0,0); ob.visible_camera=False
    return kok
if __name__=='__main__':
    kalan={'Pencere Durum Kok','Pencere Durum Nefes','Pencere Durum Dokunus'}
    sil=set(bpy.data.collections['Pencere Durum'].all_objects)|{o for o in bpy.data.objects if o.name.startswith('Pencere Durum') or any(x and x.name.startswith('Pencere Durum') for x in (o.parent,))}|{o for o in bpy.data.objects if o.type=='FONT'}
    for o in sil:
        if o.name in kalan or o.name.startswith(('El','Gomlek')): continue
        if o.animation_data: o.animation_data_clear()
        o.scale=(0,0,0); o.hide_render=True
    sc.view_settings.look='AgX - Medium High Contrast'
    while len(sc.compositor_effects): sc.compositor_effects.remove(sc.compositor_effects[0])
    sc.frame_set(KE); P=pencere('Sistem penceresi',D+'/yeni/kat',(-.04,.02,1.17),(math.radians(-3),0,math.radians(-9)),isik=float(kw.get('isik',5)),guc=float(kw.get('guc',1.25)))
    c=sc.camera
    for k in list(c.constraints): c.constraints.remove(k)
    c.animation_data_clear(); c.parent=None; c.location=eval(kw.get('kam','(.42,-1.72,1.13)')); h=Vector(eval(kw.get('hedef','(.03,0,1.09)'))); c.rotation_mode='XYZ'; c.rotation_euler=(h-c.location).to_track_quat('-Z','Y').to_euler(); c.data.lens=float(kw.get('lens',35)); c.data.dof.focus_object=None; c.data.dof.focus_distance=(h-c.location).length; c.data.dof.aperture_fstop=3.2
    import pencere as eski; eski.parlama(sc,.8,.14,.5,'Yeni parlama')
    if 'blend' in kw: bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=kw['blend'],compress=True)
    import common; common.render(a[0],W,H,SPP,None,float(kw.get('poz',.9)))

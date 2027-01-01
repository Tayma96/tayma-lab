import bpy,json,sys,math
from mathutils import Matrix,Vector
S='/tmp/claude-0/s/112814600807/scratchpad'; D=S+'/s1/gokturk/'
bpy.ops.wm.open_mainfile(filepath=D+'_1.blend'); arm=bpy.data.objects['Skeleton']
for b,m in json.load(open(D+'_poz.json')).items(): arm.pose.bones[b].matrix_basis=Matrix(m)
def box(n,lo,hi):
    bpy.ops.mesh.primitive_cube_add(size=1,location=[(a+b)/2 for a,b in zip(lo,hi)]); o=bpy.context.object; o.scale=[b-a for a,b in zip(lo,hi)]; o.name=n; return o
t=box('t',(-.55,-.95,.71),(.55,-.20,.74)); box('s',(-.21,-.22,.41),(.21,.22,.45)); box('cake',(-.07,-.59,.74),(.11,-.41,.82)); box('ph',(-.335,-.675,.74),(-.265,-.525,.748))
bpy.ops.mesh.primitive_cylinder_add(radius=.038,depth=.09,location=(-.20,-.40,.785),vertices=48)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.show_cavity=True; sc.display.shading.color_type='RANDOM'; sc.render.resolution_x=640; sc.render.resolution_y=480
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.clip_start=.01
for n in ('Fitted body','Eller'): bpy.data.objects[n].hide_render=True
V=dict(on=((0,-2.6,1.15),(0,0,.85),50),yan=((2.6,-.1,.95),(0,-.15,.85),50),sag=((-2.6,-.1,.95),(0,-.15,.85),50),ust=((-.05,-.45,1.75),(-.05,-.33,.74),50),el=((-.05,-1.0,1.0),(-.2,-.36,.78),70),el2=((-.75,-.45,.95),(-.2,-.36,.78),70))
for k in (sys.argv[-1].split(',') if '=' not in sys.argv[-1] and sys.argv[-1] in V or ',' in sys.argv[-1] else V):
    p,q,l=V[k]; c.location=p; c.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=l; sc.render.filepath=D+'t_'+k+'.png'; bpy.ops.render.render(write_still=True)

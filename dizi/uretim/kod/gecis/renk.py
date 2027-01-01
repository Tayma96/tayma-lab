# AgX Medium High Contrast exactly as Blender does it (its own OCIO config), exposure +.3
import numpy as np, PyOpenColorIO as oc
_c=oc.Config.CreateFromFile('/opt/blender/lib/python3.13/site-packages/bpy/5.3/datafiles/colormanagement/config.ocio')
def _proc():
    v=[x for x in _c.getViews('sRGB') if x=='AgX'][0]; lk=[l.getName() for l in _c.getLooks() if 'Medium High' in l.getName()]; t=oc.LookTransform if 0 else None
    d=oc.DisplayViewTransform(src='Linear Rec.709',display='sRGB',view=v); d.setLooksBypass(True); p=oc.LegacyViewingPipeline(); p.setDisplayViewTransform(d); p.setLooksOverrideEnabled(True); p.setLooksOverride(lk[0]); return p.getProcessor(_c).getDefaultCPUProcessor()
P=_proc()
def view(a,ev=.3):
    b=np.ascontiguousarray(np.asarray(a[...,:3],np.float32)*2**ev).copy(); P.applyRGB(b); return np.clip(b,0,1)

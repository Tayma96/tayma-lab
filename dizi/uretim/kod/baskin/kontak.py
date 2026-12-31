import sys,glob,os; from PIL import Image,ImageDraw
d,cols,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; w=int(sys.argv[4]) if len(sys.argv)>4 else 480; sel=[int(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 else None
F=[f'{d}/f_{i:04d}.png' for i in sel] if sel else sorted(glob.glob(d+'/f_????.png')); I=[Image.open(f).convert('RGB') for f in F]; h=int(w*I[0].height/I[0].width); S=Image.new('RGB',(w*cols,h*-(-len(I)//cols)))
for i,(f,x) in enumerate(zip(F,I)): x=x.resize((w,h),3); ImageDraw.Draw(x).text((5,3),os.path.basename(f)[2:6],fill=(255,220,0)); S.paste(x,(i%cols*w,i//cols*h))
S.save(out,quality=88)

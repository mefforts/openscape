# sheet.py OUT COLS WIDTH files... : a contact sheet
import sys,glob
from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);L=[f for a in sys.argv[4:] for f in sorted(glob.glob(a))];h=w*9//16
S=Image.new('RGB',(c*w,-(-len(L)//c)*h))
for i,f in enumerate(L): S.paste(Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
S.save(o,quality=88);print(len(L))

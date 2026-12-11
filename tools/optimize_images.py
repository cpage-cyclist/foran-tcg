"""Shrink the site's images for faster loading on phones at races.

    python3 tools/optimize_images.py          # compress site/img/*.webp in place
    python3 tools/optimize_images.py --dry    # just report what it would save

Cards are capped at 760px wide (the size they're shown at on a 3x phone screen) and
re-encoded as WebP q80. A file is only rewritten if that saves more than 10%, so running
it again doesn't keep degrading images that are already optimised.
"""
import argparse, glob, io, os
from PIL import Image
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','site','img')
a=argparse.ArgumentParser(); a.add_argument('--dry',action='store_true'); a.add_argument('--q',type=int,default=80); o=a.parse_args()
before=after=0
for f in sorted(glob.glob(os.path.join(ROOT,'*.webp'))):
    im=Image.open(f); im.load(); old=os.path.getsize(f)
    if im.width>760: im=im.resize((760,round(im.height*760/im.width)),Image.LANCZOS)
    b=io.BytesIO(); im.save(b,'webp',quality=o.q,method=6); new=len(b.getvalue())
    keep=new<old*0.9
    if keep and not o.dry: open(f,'wb').write(b.getvalue())
    before+=old; after+=new if keep else old
    print(f"{os.path.basename(f):28}{old//1024:5} KB -> {(new if keep else old)//1024:5} KB{'' if keep else '  (kept)'}")
print(f"\nTotal {before//1024} KB -> {after//1024} KB ({(1-after/before)*100:.0f}% smaller){'  [dry run]' if o.dry else ''}")

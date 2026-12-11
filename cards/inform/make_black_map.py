"""Recolour the base-card Waterloo map (map_red.jpg) to black with faint red roads (map_black.jpg)."""
import os
from PIL import Image
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
a=np.asarray(Image.open('map_red.jpg').convert('RGB')).astype(np.float32)
g=a.mean(2); vals,c=np.unique(g.astype(int),return_counts=True); b0=vals[c.argmax()]
d=g-b0
road=np.clip(d/18,0,1); street=np.clip(-d/14,0,1)*(g>b0-25); river=(g<b0-25).astype(np.float32)
red=np.array([150,28,48],np.float32)
out=np.array([12,9,11],np.float32)+red*(0.42*road[...,None])+red*(0.16*street[...,None])-5*river[...,None]
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save('map_black.jpg',quality=90)

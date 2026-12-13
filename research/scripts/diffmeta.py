from geosources import *
from PIL import Image
import numpy as np
def trace(yr):
 base=f'https://dap.ceda.ac.uk/thredds/dodsC/bodc/gebco/global/gebco_{yr}/type_identifier_grid/netcdf/GEBCO_{yr}_TID.nc.dods'
 b,l,t,r=(-44,40,10,90);step=6
 u=base+f'?tid[{(b+90)*240}:{step}:{(t+90)*240-1}][{(l+180)*240}:{step}:{(r+180)*240-1}]';fn=f'wide-tid-{yr}.dods'
 fetch((fn,u));a=(folder/fn).read_bytes().split(b'Data:\n')[1];nrow=(t-b)*240//step;ncol=(r-l)*240//step
 return np.frombuffer(a,'u1',count=nrow*ncol,offset=8).reshape(nrow,ncol)
z0=trace(2022);z=trace(2023)
a=np.where((z0!=11)&(z==11),235,np.where(z==11,50,5))
Image.fromarray(np.uint8(a[::-1])).resize((800,864)).save('analysis/diffwide.png')

#!/usr/bin/env python

import wrf
import numpy as np
from netCDF4 import Dataset

def read_background(filename,plevs):
    flag=Dataset(filename)
    lat=flag.variables['XLAT'][0,:,:]
    lon=flag.variables['XLONG'][0,:,:]
    pressure=wrf.getvar(flag,'pressure',meta=False)
    tk=wrf.interplevel(wrf.getvar(flag,'tk',meta=False),pressure,plevs,meta=False) # K
    rh=wrf.interplevel(wrf.getvar(flag,'rh',meta=False),pressure,plevs,meta=False) # %
    qvapor=wrf.interplevel(flag.variables['QVAPOR'][0,:,:,:],pressure,plevs,meta=False) # kg/kg
    nlevels=len(plevs)
    ny,nx=np.shape(lat)
    lat_1d=np.zeros(ny*nx)+np.nan
    lon_1d=np.zeros(ny*nx)+np.nan
    tk_2d=np.zeros([ny*nx,nlevels])+np.nan
    rh_2d=np.zeros([ny*nx,nlevels])+np.nan
    qvapor_2d=np.zeros([ny*nx,nlevels])+np.nan
    count=0
    for i in range(ny):
        for j in range(nx):
            lat_1d[count]=lat[i,j].copy()
            lon_1d[count]=lon[i,j].copy()
            tk_2d[count,:]=tk[:,i,j].copy()
            rh_2d[count,:]=rh[:,i,j].copy()
            qvapor_2d[count,:]=qvapor[:,i,j].copy()
            count+=1
    del lat,lon,tk,rh,qvapor
    return lat_1d,lon_1d,tk_2d,rh_2d,qvapor_2d

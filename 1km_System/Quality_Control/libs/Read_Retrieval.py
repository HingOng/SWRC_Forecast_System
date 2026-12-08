#!/usr/bin/env python

import h5py
import numpy as np

def read_mat(file_name):
    flag=h5py.File(file_name,'r')
    plevs_1d=flag['iovars']['plevs'][43:-4,0]
    lat_1d=flag['iovars']['plat'][0,:]
    lon_1d=flag['iovars']['plon'][0,:]
    temp_2d=flag['rtvdat']['temp'][43:-4,:]
    rh_2d=flag['rtvdat']['rh'][43:-4,:]
    temp_2d_reverse=list()
    rh_2d_reverse=list()
    for i in range(len(lat_1d)):
        temp_2d_reverse+=[temp_2d[:,i]]
        rh_2d_reverse+=[rh_2d[:,i]]
    del temp_2d,rh_2d
    flag.close()
    return lat_1d,lon_1d,plevs_1d,np.array(temp_2d_reverse),np.array(rh_2d_reverse)

def read_hdf5(file_name):
    flag=h5py.File(file_name,'r')
    lat=flag['Latitude'][:]
    lon=flag['Longitude'][:]
    plevs=flag['Plevs'][43:-4]
    obs_rh=np.rot90(flag['RelHum'][:],-1)[:,::-1]
    obs_temp=np.rot90(flag['TAir'][:],-1)[:,::-1]
    return lat,lon,plevs,obs_temp[:,43:-4],obs_rh[:,43:-4]

def read_hdf5_large_domain(file_name):
    flag=h5py.File(file_name,'r')
    lat=flag['Latitude'][:]
    lon=flag['Longitude'][:]
    plevs=flag['Plevs'][1:-4]
    obs_rh=np.rot90(flag['RelHum'][:],-1)[:,::-1]
    obs_temp=np.rot90(flag['TAir'][:],-1)[:,::-1]
    return lat,lon,plevs,obs_temp[:,1:-4],obs_rh[:,1:-4]

def read_retrieval(file_name):
    if file_name[-3:]=='.h5':
        lat,lon,plevs,temp,rh=read_hdf5(file_name)
        if len(plevs)!=51:
            lat,lon,plevs,temp,rh=read_hdf5_large_domain(file_name)
    else:
        lat,lon,plevs,temp,rh=read_mat(file_name)
    return lat,lon,plevs,temp,rh

def read_hdf5_large_domain_cloudy(file_name):
    flag=h5py.File(file_name,'r')
    lat=flag['Latitude'][:]
    lon=flag['Longitude'][:]
    plevs=flag['Plevs'][1:-4]
    cloudmask=flag['CMask'][:]
    tsk=flag['TSurf'][:]
    obs_rh=np.rot90(flag['RelHum'][:],-1)[:,::-1]
    obs_temp=np.rot90(flag['TAir'][:],-1)[:,::-1]
    clear_rh=obs_rh.copy()
    cloudy_rh=obs_rh.copy()
    clear_temp=obs_temp.copy()
    cloudy_temp=obs_temp.copy()
    clear_rh[clear_rh>=95]=95
    cloudy_rh[clear_rh>=95]=95
    for i,cmask in enumerate(cloudmask):
    #    if cmask==0:
    #        cloudy_temp[i,:]=np.nan
    #        #cloudy_rh[i,:]=np.nan
    #    else:
    #        clear_temp[i,:]=np.nan
    #        #clear_rh[i,:]=np.nan
         if np.isnan(tsk[i])==True:
            cloudy_temp[i,:]=np.nan
            #cloudy_rh[i,:]=np.nan
            clear_temp[i,:]=np.nan
            #clear_rh[i,:]=np.nan
    return lat,lon,plevs,clear_temp[:,1:-4],clear_rh[:,1:-4],cloudy_temp[:,1:-4],cloudy_rh[:,1:-4]

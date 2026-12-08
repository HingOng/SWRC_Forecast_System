#!/usr/bin/env python

import math
import numpy as np
import multiprocessing as mp
from ctypes import *
from scipy.spatial import cKDTree

def make_shared_array(none_shared_array):
    shape=np.shape(none_shared_array)
#    shared_array_input_base=mp.Array(c_double,np.prod(shape))
    shared_array_input_base=mp.Array(c_double,int(np.prod(shape)))
    data=np.ctypeslib.as_array(shared_array_input_base.get_obj())
    data=data.reshape(list(shape))+none_shared_array
    return data

def distance(origin,destination):
    lat1=origin[0]
    lon1=origin[1]
    lat2=destination[0]
    lon2=destination[1]
    radius=6371  # earth radius
    dlat=math.radians(lat2-lat1)
    dlon=math.radians(lon2-lon1)
    a=(math.sin(dlat/2)*math.sin(dlat/2)+math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*\
        math.sin(dlon/2)*math.sin(dlon/2))
    c=2*math.atan2(math.sqrt(a),math.sqrt(1-a))
    d=radius*c
    return d

def ckd_search_VarQC(ckd_rtv_lat,ckd_rtv_lon,ckd_rtv_idx,ckd_bkg_lat,ckd_bkg_lon,q_):
    ny=np.shape(ckd_bkg_lat)
    bkg_loc=np.zeros([np.prod(ny),2])+np.nan
    bkg_loc[:,0]=ckd_bkg_lat
    bkg_loc[:,1]=ckd_bkg_lon
    obs_tree=cKDTree(bkg_loc)
    index_inuse=dict()
    for i in range(len(ckd_rtv_lat)):
        dist,idx=obs_tree.query(np.array([ckd_rtv_lat[i],ckd_rtv_lon[i]]),k=1)
        dist_km=distance(np.array([ckd_rtv_lat[i],ckd_rtv_lon[i]]),bkg_loc[idx])
        if dist_km<=2:
            index_inuse[ckd_rtv_idx[i]]=[idx,dist_km]
    q_.put(index_inuse)

def nearest_neighbours_for_VarQC(rtv_lat,rtv_lon,bkg_lat,bkg_lon):
    cpu_count=mp.cpu_count()
    rtv_lat_split=np.array_split(rtv_lat,cpu_count,axis=0)
    rtv_lon_split=np.array_split(rtv_lon,cpu_count,axis=0)
    rtv_idx_split=np.array_split(np.arange(0,np.prod(len(rtv_lat)),1),cpu_count,axis=0)
    bkg_lat_shared=make_shared_array(bkg_lat)
    bkg_lon_shared=make_shared_array(bkg_lon)
    q_=mp.Queue(cpu_count)
    for i in range(cpu_count):
        p=mp.Process(target=ckd_search_VarQC,args=(rtv_lat_split[i],rtv_lon_split[i],rtv_idx_split[i],bkg_lat_shared,bkg_lon_shared,q_))
        p.start()
    trans_idx=dict()
    for i in range(cpu_count):
        trans_idx.update(q_.get())
    return trans_idx

def ckd_search_thining(ckd_bkg_lat,ckd_bkg_lon,ckd_bkg_idx,ckd_rtv_lat,ckd_rtv_lon,counts,radius,q_):
    ny=np.shape(ckd_rtv_lat)
    rtv_loc=np.zeros([np.prod(ny),2])+np.nan
    rtv_loc[:,0]=ckd_rtv_lat
    rtv_loc[:,1]=ckd_rtv_lon
    obs_tree=cKDTree(rtv_loc)
    index_inuse=list()
    for i in range(len(ckd_bkg_lat)):
        dist,idx=obs_tree.query(np.array([ckd_bkg_lat[i],ckd_bkg_lon[i]]),k=counts)
        trans=list()
        if counts>1:
            for cell in idx:
                dist_km=distance(np.array([ckd_bkg_lat[i],ckd_bkg_lon[i]]),rtv_loc[cell])
                if dist_km<=radius:
                    trans+=[cell]
            if len(trans)!=0:
                index_inuse+=trans
        else:
            dist_km=distance(np.array([ckd_bkg_lat[i],ckd_bkg_lon[i]]),rtv_loc[idx])
            if dist_km<=radius:
                trans+=[idx]
            if len(trans)!=0:
                index_inuse+=trans
    q_.put(list(set(index_inuse)))

def nearest_neighbours_for_data_thining(bkg_lat,bkg_lon,rtv_lat,rtv_lon):
    cpu_count=mp.cpu_count()
    bkg_lat_split=np.array_split(bkg_lat,cpu_count,axis=0)
    bkg_lon_split=np.array_split(bkg_lon,cpu_count,axis=0)
    bkg_idx_split=np.array_split(np.arange(0,np.prod(len(bkg_lat)),1),cpu_count,axis=0)
    rtv_lat_shared=make_shared_array(rtv_lat)
    rtv_lon_shared=make_shared_array(rtv_lon)
    q_=mp.Queue(cpu_count)
    for i in range(cpu_count):
        p=mp.Process(target=ckd_search_thining,args=(bkg_lat_split[i],bkg_lon_split[i],bkg_idx_split[i],rtv_lat_shared,rtv_lon_shared,1,4,q_))
        p.start()
    trans_idx=list()
    for i in range(cpu_count):
        trans_idx+=q_.get()
    return list(set(trans_idx))

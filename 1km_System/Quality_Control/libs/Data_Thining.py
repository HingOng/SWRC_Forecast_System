#!/usr/bin/env python

import numpy as np
import multiprocessing as mp
from ctypes import *
# calculate inverse absolute bias averaged data
def data_thining(wrf_data,rtv_data,loc_map,idx,thresh,q_):
    rslt=list()
    for cell_wrf_idx in idx:
        trans_wrf=wrf_data[cell_wrf_idx,:]
        trans_rtv_loc=list()
        for cell_rtv_dix in loc_map[cell_wrf_idx]:
            trans_rtv_loc+=[cell_rtv_dix[0]]
        trans_rtv=rtv_data[trans_rtv_loc,:]
        trans_abs_bias=np.abs(trans_rtv-trans_wrf)
        trans_simu_rtv=np.nansum(trans_rtv/trans_abs_bias,axis=0)/np.nansum(1.0/trans_abs_bias,axis=0)
        trans_simu_rtv_bias=trans_simu_rtv-trans_wrf
        trans_simu_rtv[trans_simu_rtv_bias<=thresh[:,0]]=np.nan
        trans_simu_rtv[trans_simu_rtv_bias>=thresh[:,1]]=np.nan
        rslt+=[[cell_wrf_idx,trans_simu_rtv]]
    q_.put(rslt)

def make_shared_array(none_shared_array):
    shape=np.shape(none_shared_array)
  #  shared_array_input_base=mp.Array(c_double,np.prod(shape))
    shared_array_input_base=mp.Array(c_double,int(np.prod(shape)))
    data=np.ctypeslib.as_array(shared_array_input_base.get_obj())
    data=data.reshape(list(shape))+none_shared_array
    return data

def Data_Thining(wrf_data,rtv_data,rtv_loc_map_to_wrf,thresh):
    M=mp.Manager()
    cpu_count=mp.cpu_count()
    wrf_data_share=make_shared_array(wrf_data)
    rtv_data_share=make_shared_array(rtv_data)
    thresh_share=make_shared_array(thresh)
    rtv_loc_map_to_wrf_share=M.dict()
    rtv_loc_map_to_wrf_share=rtv_loc_map_to_wrf
    wrf_idx=np.array_split(np.asarray(list(rtv_loc_map_to_wrf.keys())),cpu_count,axis=0)
    q_=mp.Queue(cpu_count)
    for i in range(cpu_count):
        p=mp.Process(target=data_thining,args=(wrf_data_share,rtv_data_share,rtv_loc_map_to_wrf_share,wrf_idx[i],thresh_share,q_))
        p.start()
    rtv_data_data_thining=np.zeros_like(wrf_data)
    for cell in range(cpu_count):
        trans=q_.get()
        for cell_rslt in trans:
            rtv_data_data_thining[cell_rslt[0]]+=cell_rslt[1]
    return rtv_data_data_thining

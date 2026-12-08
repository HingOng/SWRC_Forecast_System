#!/usr/bin/env python

import numpy as np
import multiprocessing as mp
from ctypes import *

def calculate_qvapor(wrf_temp,rtv_temp,rtv_rh,rtv_lat,rtv_lon,loc_map,idx,q_):
    rslt=list()
    for cell_rtv_idx in idx:
        try:
            cell_wrf_idx=loc_map[cell_rtv_idx][0]
            t00=273.15
            a=10.79574
            b=-5.02800
            c=1.50475e-4
            d=-8.2969
            e=0.42873e-3
            f=4.76955
            g=0.78614
            tmp_above_freezing=a*(1-t00/wrf_temp[cell_wrf_idx,:])+\
                                b*np.log10(wrf_temp[cell_wrf_idx,:]/t00)+\
                                c*(1-10**(d*(wrf_temp[cell_wrf_idx,:]/t00-1)))+\
                                e*(10**(f*(1-t00/wrf_temp[cell_wrf_idx,:]))-1)+g
            a=-9.09685
            b=-3.56654
            c=0.87682
            d=0.78614
            tmp_below_freezing=a*(t00/wrf_temp[cell_wrf_idx,:]-1)+\
                                b*np.log10(t00/wrf_temp[cell_wrf_idx,:])+\
                                c*(1-wrf_temp[cell_wrf_idx,:]/t00)+0.78614
            trans=np.where(wrf_temp[cell_wrf_idx,:]>=273.15,tmp_above_freezing,tmp_below_freezing)
            rslt+=[[rtv_lat[cell_rtv_idx],\
                    rtv_lon[cell_rtv_idx],\
                    (10**trans)*rtv_rh[cell_rtv_idx,:],rtv_temp[cell_rtv_idx,:],cell_wrf_idx]]
        except:
            pass
    q_.put(rslt)

def make_shared_array(none_shared_array):
    shape=np.shape(none_shared_array)
#    shared_array_input_base=mp.Array(c_double,np.prod(shape))
    shared_array_input_base=mp.Array(c_double,int(np.prod(shape)))
    data=np.ctypeslib.as_array(shared_array_input_base.get_obj())
    data=data.reshape(list(shape))+none_shared_array
    return data

def Calculate_Qvapor(wrf_temp,rtv_temp,rtv_rh,rtv_lat,rtv_lon,rtv_rh_idx_inuse,wrf_loc_map_to_rtv):
    M=mp.Manager()
    cpu_count=mp.cpu_count()
    wrf_temp_share=make_shared_array(wrf_temp)
    rtv_temp_share=make_shared_array(rtv_temp)
    rtv_rh_share=make_shared_array(rtv_rh)
    rtv_lat_share=make_shared_array(rtv_lat)
    rtv_lon_share=make_shared_array(rtv_lon)
    wrf_loc_map_to_rtv_share=M.dict()
    wrf_loc_map_to_rtv_share=wrf_loc_map_to_rtv
    wrf_idx=np.array_split(np.asarray(rtv_rh_idx_inuse),cpu_count,axis=0)
    q_=mp.Queue(cpu_count)
    for i in range(cpu_count):
        p=mp.Process(target=calculate_qvapor,args=(wrf_temp_share,rtv_temp_share,rtv_rh_share,rtv_lat_share,rtv_lon_share,wrf_loc_map_to_rtv_share,wrf_idx[i],q_))
        p.start()
    rslt=list()
    for cell in range(cpu_count):
        rslt+=q_.get()
    return rslt

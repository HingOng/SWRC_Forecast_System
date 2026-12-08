#!/usr/bin/env python

import numpy as np
import multiprocessing as mp
from ctypes import *

def calculate_normalized_bias(bkg_data,rtv_data,wrf_loc_map_to_rtv):
    bias=np.zeros_like(rtv_data)+np.nan
    for cell in wrf_loc_map_to_rtv.keys():
        bias[cell,:]=rtv_data[cell,:]-bkg_data[wrf_loc_map_to_rtv[cell][0],:]
    ave=np.nanmean(bias,axis=0)
    stdev=np.sqrt(np.nanmean((bias-ave)**2,axis=0))
    return bias-ave,ave,stdev

def calculate_bias_cdf(normalized_bias,stdev):
    max_bias=np.nanmax(normalized_bias)
    min_bias=np.nanmin(normalized_bias)
    hist,bin_edges=np.histogram(normalized_bias,bins=int((max_bias-min_bias)/stdev)*40,range=(min_bias,max_bias))
    bin_center=list()
    for i in range(len(bin_edges)-1):
        bin_center+=[(bin_edges[i]+bin_edges[i+1])/2]
    bin_center=np.array(bin_center)
    return hist,bin_center

def huber_distribution(hist,bin_center,xleft,xright,ave,stdev):
    def function_gaussian(bin):
        factor1=1.0/(np.sqrt(2*np.pi))
        factor2=((bin**2)/(stdev**2))
        return factor1*np.exp(-factor2/2)
    def function_linear_right(bin,xright):
        factor1=1.0/(np.sqrt(2*np.pi))
        factor2=((2*np.abs(bin)*np.abs(xright)-(xright**2))/(stdev**2))
        return factor1*np.exp(-factor2/2)
    def function_linear_left(bin,xleft):
        factor1=1.0/(np.sqrt(2*np.pi))
        factor2=((2*np.abs(bin)*np.abs(xleft)-(xleft**2))/(stdev**2))
        return factor1*np.exp(-factor2/2)
    fitting_left=function_linear_left(bin_center,xleft)
    fitting_right=function_linear_right(bin_center,xright)
    fitting_center=function_gaussian(bin_center)
    counts=np.zeros_like(bin_center)
    for i,cell in enumerate(bin_center):
        if cell<=xleft:
            counts[i]=fitting_left[i]*np.sum(hist)*stdev/40
        elif cell>=xright:
            counts[i]=fitting_right[i]*np.sum(hist)*stdev/40
        else:
            counts[i]=fitting_center[i]*np.sum(hist)*stdev/40
    return counts

def make_shared_array(none_shared_array):
    shape=np.shape(none_shared_array)
#    shared_array_input_base=mp.Array(c_double,np.prod(shape))
    shared_array_input_base=mp.Array(c_double,int(np.prod(shape)))
    data=np.ctypeslib.as_array(shared_array_input_base.get_obj())
    data=data.reshape(list(shape))+none_shared_array
    return data

def VarQC(normalized_bias,mean_bias,stdev):
    #
    def cost_function(hist_obs,bin_center,thresh_pair,idx,mean_bias,stdev,q_):
        rslt=list()
        for cell_idx in idx:
            hist_huber=huber_distribution(hist_obs,bin_center,thresh_pair[cell_idx,0],thresh_pair[cell_idx,1],mean_bias,stdev)
            rslt+=[[cell_idx,np.sum(np.sqrt((hist_obs-hist_huber)**2))]]
        q_.put(rslt)
    #
    hist_obs,bin_center=calculate_bias_cdf(normalized_bias,stdev)
    bin_center_left=bin_center[bin_center<=-1.5*stdev]
    bin_center_left=bin_center_left[bin_center_left>=-5*stdev]
    if len(bin_center_left)==0:
        bin_center_left=np.asarray([np.nanmin(bin_center)])
    bin_center_right=bin_center[bin_center>=1.5*stdev]
    bin_center_right=bin_center_right[bin_center_right<=5*stdev]
    if len(bin_center_right)==0:
        bin_center_right=np.asarray([np.nanmax(bin_center)])
    thresh_pair=list()
    for cell_left in bin_center_left:
        for cell_right in bin_center_right:
            thresh_pair+=[[cell_left,cell_right]]
    thresh_pair_share=make_shared_array(np.array(thresh_pair))
    hist_obs_share=make_shared_array(hist_obs)
    bin_center_share=make_shared_array(bin_center)
    ny,nx=np.shape(thresh_pair_share)
    cost_value=np.zeros(ny)
    cpu_count=mp.cpu_count()
    q_=mp.Queue(cpu_count)
    for cell in np.array_split(np.arange(0,ny,1),cpu_count,axis=0):
        p=mp.Process(target=cost_function,args=(hist_obs_share,bin_center_share,thresh_pair_share,cell,mean_bias,stdev,q_))
        p.start()
    for cell in range(cpu_count):
        trans=q_.get()
        for cell in trans:
            cost_value[cell[0]]+=cell[1]
    min_cost_value_idx=np.unravel_index(cost_value.argmin(),cost_value.shape)[0]
    hist_huber_best=huber_distribution(hist_obs,bin_center,thresh_pair_share[min_cost_value_idx,0],thresh_pair_share[min_cost_value_idx,1],mean_bias,stdev)
    #print 'Thresh Left: '+("%09.5f" % thresh_pair_share[min_cost_value_idx,0])+\
    #        ',Thresh Right: '+("%09.5f" % thresh_pair_share[min_cost_value_idx,1])+\
    #        ',Cost Value: '+("%09.1f" % cost_value[min_cost_value_idx])+\
    #        ',Iteration: '+("%06d" % min_cost_value_idx)+',Sigma: '+("%09.5f" % stdev)
    # Plot
    """
    plt.subplot(1,2,1)
    plt.plot(bin_center,np.log(hist_huber_best),'-g')
    plt.plot(bin_center,np.log(hist_obs),'-r')
    plt.plot(thresh_pair_share[min_cost_value_idx,0],hist_obs[np.where(bin_center==thresh_pair_share[min_cost_value_idx,0])[0]],'*',color='gold')
    plt.plot(thresh_pair_share[min_cost_value_idx,1],hist_obs[np.where(bin_center==thresh_pair_share[min_cost_value_idx,1])[0]],'*',color='gold')
    plt.title('Huber Norm Fitting')
    plt.subplot(1,2,2)
    plt.plot(cost_value,'-k')
    plt.plot(min_cost_value_idx,cost_value[min_cost_value_idx],'xr')
    plt.title('Cost Function Iteration')
    plt.show()
    """
    return thresh_pair_share[min_cost_value_idx,:],cost_value[min_cost_value_idx],min_cost_value_idx

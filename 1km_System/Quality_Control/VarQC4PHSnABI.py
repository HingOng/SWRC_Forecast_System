#!/usr/bin/env python

import re
import warnings
import argparse
from libs.Geo_Select import *
from libs.Data_Thining import *
from libs.Write_Prepbufr import *
from libs.Read_Retrieval import *
from libs.Read_Background import *
from libs.Quality_Control import *
from libs.Calculate_Qvapor import *

warnings.simplefilter('ignore')
parser=argparse.ArgumentParser(description="VarQC For PHSnABI")
parser.add_argument('a1',metavar='|WRF Input File Name|',type=str,help='WRF Initial Condition File Name\n')
parser.add_argument('a2',metavar='|PHSnABI File Name|',type=str,help='PHSnABI Data File Name\n')
parser.add_argument('a3',metavar='|BUFR File Table Name|',type=str,help='BUFR File Table Name\n')
parser.add_argument('a4',metavar='|Save Dir|',type=str,help='BUFR File Table Name\n')
args=parser.parse_args()

#rtv_lat,rtv_lon,rtv_levs,rtv_temp,rtv_rh=read_retrieval(args.a2)
rtv_lat,rtv_lon,rtv_levs,rtv_temp,rtv_rh,rtv_temp_cloudly,rtv_rh_cloudy=read_hdf5_large_domain_cloudy(args.a2)
wrf_lat,wrf_lon,wrf_temp,wrf_rh,wrf_qv=read_background(args.a1,rtv_levs)
wrf_loc_map_to_rtv=nearest_neighbours_for_VarQC(rtv_lat,rtv_lon,wrf_lat,wrf_lon)

# QC for RH
print('Relative Humidity QC Start :')
normalized_bias,mean_bias,stdev=calculate_normalized_bias(wrf_rh,rtv_rh,wrf_loc_map_to_rtv)
for i,cell in enumerate(stdev):
    if np.isnan(cell)==False and np.isinf(cell)==False:
        count_bf_qc=len(rtv_rh[:,i][np.isnan(rtv_rh[:,i])==False])
        thresh,cost_value,iteration=VarQC(normalized_bias[:,i],mean_bias[i],stdev[i])
        rtv_rh[:,i][normalized_bias[:,i]<=thresh[0]]=np.nan
        rtv_rh[:,i][normalized_bias[:,i]>=thresh[1]]=np.nan
        count_af_qc=len(rtv_rh[:,i][np.isnan(rtv_rh[:,i])==False])
        print('@'+("%7.2f" % rtv_levs[i])+'hPa, Left:'+("%7.3f" % thresh[0])+\
            ', Right:'+("%7.3f" % thresh[1])+\
            ', Cost Value:'+("%10.1f" % cost_value)+\
            ', Iteration:'+("%6d" % iteration)+\
            ', Sigma:'+("%8.5f" % stdev[i])+\
            ', Data Keep:'+("%05.3f" % (count_af_qc/float(count_bf_qc))))
    else:
        rtv_rh[:,i]=np.nan
normalized_bias_afQC,mean_bias_afQC,stdev_afQC=calculate_normalized_bias(wrf_rh,rtv_rh,wrf_loc_map_to_rtv)
print("Bias Before QC:\n",mean_bias)
print("Bias After QC:\n",mean_bias_afQC)

# QC for Temperature
print('Air Temperature QC Start :')
normalized_bias,mean_bias,stdev=calculate_normalized_bias(wrf_temp,rtv_temp,wrf_loc_map_to_rtv)
for i,cell in enumerate(stdev):
    if np.isnan(cell)==False and np.isinf(cell)==False:
        count_bf_qc=len(rtv_temp[:,i][np.isnan(rtv_temp[:,i])==False])
        thresh,cost_value,iteration=VarQC(normalized_bias[:,i],mean_bias[i],stdev[i])
        rtv_temp[:,i][normalized_bias[:,i]<=thresh[0]]=np.nan
        rtv_temp[:,i][normalized_bias[:,i]>=thresh[1]]=np.nan
        count_af_qc=len(rtv_temp[:,i][np.isnan(rtv_temp[:,i])==False])
        print('@'+("%7.2f" % rtv_levs[i])+'hPa, Left:'+("%7.3f" % thresh[0])+\
            ', Right:'+("%7.3f" % thresh[1])+\
            ', Cost Value:'+("%10.1f" % cost_value)+\
            ', Iteration:'+("%6d" % iteration)+\
            ', Sigma:'+("%8.5f" % stdev[i])+\
            ', Data Keep:'+("%05.3f" % (count_af_qc/float(count_bf_qc))))
    else:
        rtv_temp[:,i]=np.nan
normalized_bias_afQC,mean_bias_afQC,stdev_afQC=calculate_normalized_bias(wrf_temp,rtv_temp,wrf_loc_map_to_rtv)
print("Bias Before QC:\n",mean_bias)
print("Bias After QC:\n",mean_bias_afQC)

# Data Thining
rtv_rh_idx_inuse=nearest_neighbours_for_data_thining(wrf_lat,wrf_lon,rtv_lat,rtv_lon)

# Calculate Qvapor
rtv_qvapor=Calculate_Qvapor(wrf_temp,rtv_temp,rtv_rh/100.0,rtv_lat,rtv_lon,rtv_rh_idx_inuse,wrf_loc_map_to_rtv)
qvapor_bias=list()
temp_bias=list()
for cell in rtv_qvapor:
    qvapor_bias+=[cell[2]-wrf_qv[cell[-1],:]]
    temp_bias+=[cell[3]-wrf_temp[cell[-1],:]]
print('Qvapor Bias After QC:\n',np.nanmean(np.asarray(qvapor_bias),axis=0))
print('Temperature Bias After QC:\n',np.nanmean(np.asarray(temp_bias),axis=0))

# Write Prepbufr
try:
    date_=re.findall(r'\d{4}_\d{2}_\d{2}_\d{3}_t\d{4}',args.a2)[0]
    date1=re.sub('_','',date_)
    date2=re.sub('t','',date1)
    date=date2[:8]+date2[-4:]
except:
    pass
try:
    date_=re.findall(r'\d{8}_\d{4}',args.a2)[0]
    date=date_[:8]+date_[-4:]
except:
    pass
try:
    date_=re.findall(r'\d{12}',args.a2)[0]
    date=date_
except:
    pass
try:
    date_=re.findall(r'\d{8}_\d{3}_\d{4}',args.a2)[0]
    date1=re.sub('_','',date_)
    date2=re.sub('t','',date1)
    date=date2[:8]+date2[-4:]
except:
    pass
flag_save=ncepbufr.open(args.a4+'/PHSnABI_'+date+'.prepbufr','w',table=args.a3)
Write_Prepbufr(flag_save,date,rtv_levs,rtv_qvapor[::1])

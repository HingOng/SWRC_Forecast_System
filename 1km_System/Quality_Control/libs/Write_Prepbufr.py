#!/usr/bin/env python

import ncepbufr
import numpy as np

def Write_Prepbufr(bufr,obs_time,plevs,qvapor):
    hdstr='SID XOB YOB DHR TYP ELV SAID T29'
    obstr='POB QOB TOB ZOB UOB VOB PWO MXGS HOVI CAT PRSS TDO PMO'
    qcstr='PQM QQM TQM ZQM WQM NUL PWQ PMQ'
    oestr='POE QOE TOE NUL WOE NUL PWE'
    time_lag=int(0)
    idate=int(obs_time[:-2])
    subset='ADPUPA'
    profile_count=0
    for i,cell in enumerate(qvapor):
        empty_flag_qvapor=np.isnan(cell[2])
        empty_flag_temp=np.isnan(cell[3])
        empty_flag=empty_flag_qvapor+empty_flag_temp
        nlvl=len(empty_flag[empty_flag==False])
        if nlvl>0:
            profile_count+=1
            bufr.open_message(subset,idate)
            hdr=bufr.missing_value*np.ones(len(hdstr.split(' ')),float)
            obs=bufr.missing_value*np.ones((len(obstr.split(' ')),nlvl),float)
            oer=bufr.missing_value*np.ones((len(oestr.split(' ')),nlvl),float)
            qcf=bufr.missing_value*np.ones((len(qcstr.split(' ')),nlvl),float)
           # hdr[0]=np.fromstring(('%08d' % i),dtype=float)[0]
            hdr[0] = np.frombuffer(('%08d' % i).encode('ascii'), dtype=float)[0]
            hdr[1]=cell[1];hdr[2]=cell[0];hdr[3]=time_lag/60.0;hdr[5]=0.0
            hdr[4]=120
            count=0
            for j in range(len(plevs)):
                if empty_flag[j]==False:
                    obs[0,count]=plevs[j]
                    obs[1,count]=cell[2][j]*1000
                    obs[2,count]=cell[3][j]-273.15
                    obs[7,count]=1.0
                    count+=1
            qcf[0,:]=2.0;qcf[1,:]=2.0;qcf[2,:]=2.0;qcf[3,:]=2.0
            oer[0,:]=1.0;oer[1,:]=1.0;oer[2,:]=1.0
            bufr.write_subset(hdr,hdstr)
            bufr.write_subset(obs,obstr)
            bufr.write_subset(oer,oestr)
            bufr.write_subset(qcf,qcstr,end=True)
            bufr.close_message()
    print('Profiles in Use : ',profile_count)

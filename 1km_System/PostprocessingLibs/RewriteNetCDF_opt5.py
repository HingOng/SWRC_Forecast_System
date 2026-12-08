#!/usr/bin/env python

import os
import re
import wrf
import time
import glob
import warnings
import argparse
import numpy as np
from netCDF4 import Dataset

SWRCFS = os.getenv('SWRCFS')
SWRCFSB = os.getenv('SWRCFSB')

def calculate_stp(flag):
    trans=wrf.getvar(flag,'cape_2d',timeidx=0,missing=np.nan,meta=False)
    cape=trans[0,:]
    lcl=trans[2,:]
    del trans
    trans=wrf.getvar(flag,'uvmet10',timeidx=0,meta=False)
    u10=trans[0,:]
    v10=trans[1,:]
    del trans
    trans=wrf.getvar(flag,'uvmet',timeidx=0,meta=False)
    u=trans[0,:]
    v=trans[1,:]
    del trans
    terrain=wrf.getvar(flag,'ter',timeidx=0,meta=False)
    height=wrf.getvar(flag,'height',timeidx=0,meta=False)
    u6000=wrf.interplevel(u,height,6000,missing=np.nan,meta=False)
    v6000=wrf.interplevel(v,height,6000,missing=np.nan,meta=False)
    wind_shear=np.sqrt((u6000-u10)**2+(v6000-v10)**2)
    shel1000=wrf.srhel(u,v,height,terrain,top=1000.0,lats=None,meta=False)
    a=cape/1000.0
    b=wind_shear/20
    c=shel1000/100
    d=(2000-lcl)/1500
    return a*b*c*d

def calculate_li(flag):
    cape_2d=wrf.getvar(flag,'cape_2d',meta=False)
    theta_e=wrf.getvar(flag,'theta_e',meta=False)
    pressure=wrf.getvar(flag,'pressure',meta=False)
    height_agl=wrf.getvar(flag,'height_agl',meta=False)
    tk=wrf.getvar(flag,'tk',meta=False)
    theta_e_lfc=wrf.interplevel(theta_e,height_agl,cape_2d[3,:,:],missing=np.nan,meta=False)
    tk_theta_e_lfc=theta_e_lfc
    tk_500hPa=wrf.interplevel(theta_e,pressure,500,missing=np.nan,meta=False)
    return tk_500hPa-tk_theta_e_lfc

def Convert_Variables(flag,savename):
    #upper level
    temperature=wrf.getvar(flag,'tk',timeidx=0,meta=False)
    qvapor=flag.variables['QVAPOR'][0,:,:,:]
    rh=wrf.getvar(flag,'rh',timeidx=0,meta=False)
    u,v=wrf.getvar(flag,'uvmet',timeidx=0,meta=False)
    #surface level
    t2=wrf.getvar(flag,'T2',timeidx=0,meta=False)
    q2=flag.variables['Q2'][0,:,:]
    rh2=wrf.getvar(flag,'rh2',timeidx=0,meta=False)
    u10,v10=wrf.getvar(flag,'uvmet10',timeidx=0,meta=False)
    stp=calculate_stp(flag)
    li=calculate_li(flag)
    cape=wrf.getvar(flag,'cape_2d',timeidx=0,missing=np.nan,meta=False)[0,:,:]
    prcp=flag.variables['RAINNC'][0,:,:]+flag.variables['RAINC'][0,:,:]
    #levels
    pressure=wrf.getvar(flag,'pressure',timeidx=0,meta=False)
    #location
    lat=flag.variables['XLAT'][0,:,:]
    lon=flag.variables['XLONG'][0,:,:]
    WriteNetCDF4(temperature,qvapor,rh,u,v,t2,q2,rh2,u10,v10,stp,li,pressure,lat,lon,prcp,cape,savename)

def WriteNetCDF4(temperature,qvapor,rh,u,v,t2,q2,rh2,u10,v10,stp,li,pressure,lat,lon,prcp,cape,savename):
    nz,ny,nx=np.shape(pressure)
    flag_save=Dataset(savename,'w',format='NETCDF4')
    level=flag_save.createDimension('nz',nz)
    lat_=flag_save.createDimension('ny',ny)
    lon_=flag_save.createDimension('nx',nx)
    #3D
    temp=flag_save.createVariable('Temperature','f4',('nz','ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    qv=flag_save.createVariable('SpecificHumidity','f4',('nz','ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    relhum=flag_save.createVariable('RelativeHumidity','f4',('nz','ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    uwind=flag_save.createVariable('UWind','f4',('nz','ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    vwind=flag_save.createVariable('Vwind','f4',('nz','ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    pres=flag_save.createVariable('Pressure','f4',('nz','ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    #2D
    temp2=flag_save.createVariable('2mAGLTemp','f4',('ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    qv2=flag_save.createVariable('2mAGLSpecificHumidity','f4',('ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    relhum2=flag_save.createVariable('2mAGLRelativeHumidity','f4',('ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    uwind10=flag_save.createVariable('10mAGLUWind','f4',('ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    vwind10=flag_save.createVariable('10mAGLVWind','f4',('ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    xlat=flag_save.createVariable('Latitude','f4',('ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    xlon=flag_save.createVariable('Longitude','f4',('ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    stpsurface=flag_save.createVariable('STP','f4',('ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    capesurface=flag_save.createVariable('CAPE','f4',('ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    lisurface=flag_save.createVariable('LI','f4',('ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    prcp_=flag_save.createVariable('AccumulatePRCP','f4',('ny','nx'),zlib=True,complevel=6,fill_value=9.96921e36)
    
    temp[:]=temperature
    qv[:]=qvapor
    relhum[:]=rh
    uwind[:]=u
    vwind[:]=v
    pres[:]=pressure
    
    temp2[:]=t2
    qv2[:]=q2
    relhum2[:]=rh2
    uwind10[:]=u10
    vwind10[:]=v10
    xlat[:]=lat
    xlon[:]=lon
    stpsurface[:]=stp
    prcp_[:]=prcp
    capesurface[:]=cape
    lisurface[:]=li

    flag_save.product_name="HU_SWRC & UW_SSEC PHSnABI DA-NWP Model Output"
    flag_save.history="Created "+time.ctime(time.time())
    flag_save.software="NetCDF 4.1.2, HDF5 1.8.19, Python 3.9.1"
    flag_save.product_time=savename.split('/')[-1][11:-4]
    flag_save.license="OpenLDAP Public License Version 2.8"

    flag_save.close()

"""test!!!test"""
warnings.simplefilter('ignore')
parser=argparse.ArgumentParser(description="Lost Cause")
parser.add_argument('a1',metavar='|Init Date|',type=str,help='Init Date\n')
args=parser.parse_args()

try:
    cell=sorted(glob.glob(SWRCFS+'/1km_System/Analysis_Product/'+args.a1+'/wrfout*:00:00'))[3]
except:
    cell=sorted(glob.glob(SWRCFS+'/1km_System/Analysis_Product/'+args.a1+'/wrfinput*:00:00'))[3]
    pass

cell_forecast_date=re.findall(r'\d{4}-\d{2}-\d{2}_\d{2}',cell.split('/')[-1])[0]
cell_forecast_date_1=cell_forecast_date.split('-')
cell_forecast_date_2=(cell_forecast_date_1[0]+cell_forecast_date_1[1]+cell_forecast_date_1[2]).split('_')
cell_forecast_date_3=cell_forecast_date_2[0]+cell_forecast_date_2[1]
save_dir=SWRCFSB+'/1km_System/HWT_CDA/'+args.a1+'/Analysis_'+args.a1+'_'+cell_forecast_date_3+'.nc'
Convert_Variables(Dataset(cell),save_dir)

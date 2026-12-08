#!/usr/bin/env python

import os
import wrf
import glob
import cmaps
import ctypes
import pygrib
import argparse
import warnings
import matplotlib
matplotlib.use('Agg')
import pickle
import numpy as np
import multiprocessing as mp
import matplotlib.pyplot as plt
from netCDF4 import Dataset
from mpl_toolkits.basemap import Basemap

SWRCFS = os.getenv('SWRCFS')
SWRCFSP = os.getenv('SWRCFSP')

def Read_WRF_PRCP(files):
    flag=Dataset(files)
    lat=flag.variables['XLAT'][0,:,:]
    lon=flag.variables['XLONG'][0,:,:]
    prcp=flag.variables['RAINNC'][0,:,:]+flag.variables['RAINC'][0,:,:]
    return lat,lon,prcp

def Read_WRF_SNOW(files):
    flag=Dataset(files)
    lat=flag.variables['XLAT'][0,:,:]
    lon=flag.variables['XLONG'][0,:,:]
    snow=flag.variables['SNOW'][0,:,:] * 0.0393701  # Convert mm to inches
    snow = np.clip(snow, 0, 10)  # Limit max snow to 10 inches
    return lat,lon,snow

def Read_WRF_DBZ(files):
    flag = Dataset(files)
    lat = flag.variables['XLAT'][0, :, :]
    lon = flag.variables['XLONG'][0, :, :]
    dbz = wrf.getvar(flag, 'dbz', timeidx=0, meta=False)[0, :, :]  # Surface reflectivity
    dbz[dbz < 0] = np.nan  # Remove invalid values
    return lat, lon, dbz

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

def calculate_mucape(flag):
    cape_3d=wrf.getvar(flag,'cape_3d',meta=False)[0,:,:,:]
    return np.nanmax(cape_3d,axis=0)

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

def CalculateUpdraft(filename):
    warnings.simplefilter('ignore')
    flag=Dataset(filename)
    lat=flag.variables['XLAT'][0,:,:]
    lon=flag.variables['XLONG'][0,:,:]
    mucape,cin,lcl,lfc=wrf.getvar(flag,'cape_2d',timeidx=0,meta=False)
    height=wrf.getvar(flag,'z',timeidx=0,meta=False)
    updraft3d=wrf.getvar(flag,'wa',timeidx=0,meta=False)
    updraft2d1=wrf.interplevel(updraft3d,height,lcl,missing=np.nan,meta=False)
    updraft2d1[updraft2d1>=3.9]=3.9
    #updraft2d1[updraft2d1<=0.025]=np.nan
    updraft2d2=wrf.interplevel(updraft3d,height,lfc,missing=np.nan,meta=False)
    updraft2d1[updraft2d2>=3.9]=3.9
    #updraft2d2[updraft2d2<=0.025]=np.nan
    return lat,lon,updraft2d1,updraft2d2

def plot_data(lat,lon,data,range_,colorbar,title,label_name):
    #m=Basemap(llcrnrlon=-80.066,llcrnrlat=34.849,\
    #            urcrnrlon=-73.534,urcrnrlat=39.5131,\
    #            projection='mill',resolution='h')
    m=Basemap(llcrnrlon=np.nanmin(lon),llcrnrlat=np.nanmin(lat),\
          urcrnrlon=np.nanmax(lon),urcrnrlat=np.nanmax(lat),\
          projection='mill',resolution='h')
    parallels=np.arange(0.,90,5)
    m.drawparallels(parallels,labels=[1,0,0,0],fontsize=16, color='none')
    meridians=np.arange(180.,360.,5)
    m.drawmeridians(meridians,labels=[0,0,0,1],fontsize=16, color='none')
    m.drawcoastlines()
    m.drawstates(linewidth=2.0)
    m.drawcountries()
    x,y=m(lon,lat)
    tp=data.copy()
    tp[tp>=np.nanmax(tp)]=np.nanmax(tp)-0.0001
    clevs=range_
    normi=matplotlib.colors.BoundaryNorm(clevs,colorbar.N)
    cs=m.contourf(x,y,tp,clevs,norm=normi,cmap=colorbar)
    cbar=m.colorbar(cs,location='right',pad="5%",ticks=range_)
    cbar.set_label(label_name,fontsize=16)
    cbar.ax.tick_params(labelsize=16)
    plt.title(title,fontsize=24)

def plot_data_1(lat,lon,data,data1,range_,colorbar,colorbar1,title,label_name):
    #m=Basemap(llcrnrlon=-80.066,llcrnrlat=34.849,\
    #            urcrnrlon=-73.534,urcrnrlat=39.5131,\
    #            projection='mill',resolution='h')
    m=Basemap(llcrnrlon=np.nanmin(lon),llcrnrlat=np.nanmin(lat),\
          urcrnrlon=np.nanmax(lon),urcrnrlat=np.nanmax(lat),\
          projection='mill',resolution='h')
    parallels=np.arange(0.,90,5)
    m.drawparallels(parallels,labels=[1,0,0,0],fontsize=16, color='none')
    meridians=np.arange(180.,360.,5)
    m.drawmeridians(meridians,labels=[0,0,0,1],fontsize=16, color='none')
    m.drawcoastlines()
    m.drawstates()
    m.drawcountries()
    x,y=m(lon,lat)
    tp=data.copy()
    tp[tp>=np.nanmax(tp)]=np.nanmax(tp)-0.0001
    clevs=range_
    normi=matplotlib.colors.BoundaryNorm(clevs,colorbar.N)
    cs=m.contourf(x,y,tp,clevs,norm=normi,cmap=colorbar,alpha=0.5)
    cbar=m.colorbar(cs,location='right',pad="2%",ticks=range_)
    cbar.set_label('Liquid: '+label_name,fontsize=16)
    cbar.ax.tick_params(labelsize=16)
    tp=data1.copy()
    tp[tp>=np.nanmax(tp)]=np.nanmax(tp)-0.0001
    clevs=range_
    normi=matplotlib.colors.BoundaryNorm(clevs,colorbar1.N)
    cs=m.contourf(x,y,tp,clevs,norm=normi,cmap=colorbar1,alpha=0.5)
    cbar=m.colorbar(cs,location='bottom',pad="5%",ticks=range_)
    cbar.set_label('Frozen: '+label_name,fontsize=16)
    cbar.ax.tick_params(labelsize=16)
    plt.title(title,fontsize=24)

def Thread(fcstdate,files,initdate,idx,fffffck):
    prcp_range=np.array([0,0.1,2,5,10,15,20,25,30,35,40,45,50,75,100,125,150,175])
    snow_range=np.array([0,0.04,0.2,0.4,0.8,1.2,1.6,2,2.8,4,6,8,10])
    stp_range=np.arange(0,17,1)+1
    li_range=np.arange(-18,19,2)
    cape_range=np.arange(500,5100,200)
    updraft_range=np.arange(0,4.1,0.25)
    dbz_range = np.arange(0, 51, 3)

    flag=Dataset(files)
    lat,lon,updraft1,updraft2=CalculateUpdraft(files)
    lat,lon,prcp=Read_WRF_PRCP(files)
    lat,lon,snow=Read_WRF_SNOW(files)
    lat,lon,dbz=Read_WRF_DBZ(files)
    try:
        lat,lon,prcp1=Read_WRF_PRCP(fffffck)
        lat,lon,snow1=Read_WRF_SNOW(fffffck)
        print(np.max(prcp),np.min(prcp),np.max(prcp1),np.min(prcp1))
    except:
        snow1 = np.zeros_like(snow)  # Handle case when previous file is missing

    stp=calculate_stp(flag)
    mucape=calculate_mucape(flag)
    li=calculate_li(flag)

    figure=plt.figure(figsize=(51,22))
    plt.subplot(2,3,6)
    plot_data(lat,lon,snow,snow_range,plt.get_cmap('cool'),
              'Accumulated Snow Depth Valid@ '+fcstdate+'\nInit@ '+initdate,'inches')
    plt.subplot(2, 3, 5)
    plot_data(lat, lon, dbz, dbz_range, cmaps.prcp_1,
              'WRF Forecast Reflectivity Valid@ ' + fcstdate + '\nInit@ ' + initdate, 'dBZ')
#    plt.subplot(2,3,5)
#    plot_data(lat,lon,updraft2,updraft_range,cmaps.precip3_16lev,'Updraft at LFC Valid@ '+fcstdate+'\nInit@ '+initdate,'m/s')
    plt.subplot(2,3,4)
    plot_data(lat,lon,li,li_range,cmaps.hotcolr_19lev_r,'Lifted Index Valid@ '+fcstdate+'\nInit@ '+initdate,'Celsius')
    plt.subplot(2,3,3)
    plot_data(lat,lon,mucape,cape_range,cmaps.MPL_Reds,'Most Unstable CAPE Valid@ '+fcstdate+'\nInit@ '+initdate,'J/kg')
    plt.subplot(2,3,2)
    plot_data(lat,lon,stp,stp_range,cmaps.NMCRef,'Significant Tornado Parameter Valid@ '+fcstdate+'\nInit@ '+initdate,'')
    plt.subplot(2,3,1)
    try:
        plot_data(lat,lon,prcp-prcp1,prcp_range,cmaps.prcp_1,'Hourly Precipitation Valid@ '+fcstdate+'\nInit@ '+initdate,'mm/hr')
    except:
        plot_data(lat,lon,prcp,prcp_range,cmaps.prcp_1,'Hourly Solid Precipitation Valid@ '+fcstdate+'\nInit@ '+initdate,'mm/hr')
        pass

    plt.subplots_adjust(0.05,0.05,0.95,0.95,wspace=0.12,hspace=0.1)
    plt.savefig(SWRCFSP+'/SWRC_1km_fcst/'+initdate+'/Surface_'+initdate+'_'+str(int(idx))+'.png')
    plt.close()

"""test!!!test"""
warnings.simplefilter('ignore')
parser=argparse.ArgumentParser(description="Plot Precipitation")
parser.add_argument('a1',metavar='|Init Date|',type=str,help='Init Date\n')
args=parser.parse_args()
initdate=args.a1

filenames=sorted(glob.glob(SWRCFS+'/1km_System/Forecast_Product/Forecast/'+initdate+'/wrfout*'))

if len(filenames)!=0:
    os.system('mkdir -p '+SWRCFSP+'/SWRC_1km_fcst/'+initdate)
    for i,filename in enumerate(filenames):
        fcstdate=os.popen('ndate.exe +'+str(int(i))+' '+initdate).read().split('\n')[0]
        if i>=1:
            print(filename,filenames[i-1])
            Thread(fcstdate,filename,initdate,i,filenames[i-1])
        else:
            Thread(fcstdate,filename,initdate,i,'shit')

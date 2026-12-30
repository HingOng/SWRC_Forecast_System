#!/usr/bin/env python

import os
import wrf
import glob
import cmaps
import ctypes
import pygrib
import argparse
import warnings
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import matplotlib
matplotlib.use('Agg')
import numpy as np
import multiprocessing as mp
import matplotlib.pyplot as plt
from scipy import signal
from netCDF4 import Dataset
from mpl_toolkits.basemap import Basemap

SWRCFS = os.getenv('SWRCFS')
SWRCFSP = os.getenv('SWRCFSP')

def eastern_time_label(utc_stamp):
    """Convert WRF YYYYMMDDHH UTC timestamps to US Eastern time for display."""
    utc_dt = datetime.strptime(str(utc_stamp), '%Y%m%d%H').replace(tzinfo=timezone.utc)
    return utc_dt.astimezone(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %I:%M %p %Z')


def calculate_pressure_level(file_name,pressure_level):
    flag=flag=Dataset(file_name)
    tc=wrf.getvar(flag,'tc',timeidx=0,meta=False)
    td=wrf.getvar(flag,'rh',timeidx=0,meta=False)
    pressure=wrf.getvar(flag,'pressure',timeidx=0,meta=False)
    trans=wrf.getvar(flag,'uvmet',timeidx=0,meta=False)
    u=trans[0,:]*1.943844
    v=trans[1,:]*1.943844
    tc850=wrf.interplevel(tc,pressure,pressure_level,missing=np.nan,meta=False)
    td850=wrf.interplevel(td,pressure,pressure_level,missing=np.nan,meta=False)
    u850=wrf.interplevel(u,pressure,pressure_level,missing=np.nan,meta=False)
    v850=wrf.interplevel(v,pressure,pressure_level,missing=np.nan,meta=False)
    return flag.variables['XLAT'][0,:,:],flag.variables['XLONG'][0,:,:],tc850,td850,u850,v850

def calculate_surface(file_name):
    flag=flag=Dataset(file_name)
    tc=wrf.getvar(flag,'T2',timeidx=0,meta=False) - 273.15
    td=wrf.getvar(flag,'rh2',timeidx=0,meta=False)
    trans=wrf.getvar(flag,'uvmet10',timeidx=0,meta=False)
    u=trans[0,:]*1.943844
    v=trans[1,:]*1.943844
    return flag.variables['XLAT'][0,:,:],flag.variables['XLONG'][0,:,:],tc,td,u,v

def plot_rh_temp_wind(lat,lon,t,rh,u,v,title,rhmin,rhmax,tmin,tmax,cmap,interval):
    warnings.simplefilter('ignore')
    window=np.zeros([4,4])+1/16.0
    #m=Basemap(llcrnrlon=-80.066,llcrnrlat=34.849,\
    #            urcrnrlon=-73.534,urcrnrlat=39.5131,\
    #            projection='mill',resolution='h')
    m=Basemap(llcrnrlon=np.nanmin(lon),llcrnrlat=np.nanmin(lat),\
          urcrnrlon=np.nanmax(lon),urcrnrlat=np.nanmax(lat),\
          projection='mill',resolution='h')
    parallels=np.arange(0.,90,2.5)
    m.drawparallels(parallels,labels=[1,0,0,0],fontsize=32, color='none')
    meridians=np.arange(180.,360.,5)
    m.drawmeridians(meridians,labels=[0,0,0,1],fontsize=32, color='none')
    m.drawcoastlines()
    m.drawstates(linewidth=2.0)
    m.drawcountries()
    x,y=m(lon,lat)

    ttd=rh
    ttd[ttd>=rhmax]=rhmax
    ttd[ttd<=rhmin]=rhmin
    clevs=np.arange(rhmin,rhmax+0.5,0.5)
    cs1=m.contourf(x,y,signal.convolve2d(ttd,window,boundary='symm',mode='same'),clevs,cmap=plt.cm.Greens,alpha=0.45)

    clevs=np.arange(tmin,tmax,interval)
    cs2=m.contour(x,y,signal.convolve2d(t,window,boundary='symm',mode='same'),clevs,colors=['red'],linewidths=2.0)
    plt.clabel(cs2,inline=False,inline_spacing=3,fontsize=32,colors='red',fmt='%.1f')

    cs3=m.barbs(x[::22,::22],y[::22,::22],u[::22,::22],v[::22,::22])
    plt.title(title,fontsize=32)
    #cb=m.colorbar(cs2,"left", size="5%", pad="2%")
    #cb.set_label('Dew Point Temperature (Centigrade)')
    cb1=m.colorbar(cs1,"right", size="5%", pad="2%", )
    cb1.set_label('Relative Humidity (%)',fontsize=32)
    cb1.ax.tick_params(labelsize=32)
    #cbar.ax.tick_params(format="%.0f",labelsize=19)
    return cs1,cs3,m

def Thread(fcstdate,files,initdate,idx):
    valid_et = eastern_time_label(fcstdate)
    init_et = eastern_time_label(initdate)
    pressures=np.array([850,700,500])
    figure=plt.figure(figsize=(35,21))
    for i,pressure in enumerate(pressures):
        cdalat,cdalon,cdat,cdatd,cdau,cdav=calculate_pressure_level(files,pressure)
        tdmin=np.nanmin(cdatd)
        tdmax=np.nanmax(cdatd)
        tmin=np.nanmin(cdat)
        tmax=np.nanmax(cdat)
        plt.subplot(2,2,i+2)
        plot_rh_temp_wind(cdalat,cdalon,cdat,cdatd,cdau,cdav,"Temperature (\N{DEGREE SIGN}C) & Wind @ "+str(int(pressure))+" hPa Valid@ "+valid_et+"\nInit@ "+init_et,tdmin,tdmax,tmin,tmax,'jet',2.5)
    cdalat,cdalon,cdat,cdatd,cdau,cdav=calculate_surface(files)
    tdmin=np.nanmin(cdatd)
    tdmax=np.nanmax(cdatd)
    tmin=np.nanmin(cdat)
    tmax=np.nanmax(cdat)
    plt.subplot(2,2,1)
    plot_rh_temp_wind(cdalat,cdalon,cdat,cdatd,cdau,cdav,"Temperature (\N{DEGREE SIGN}C) @ 2 m & Wind @ 10 m Valid@ "+valid_et+"\nInit@ "+init_et,tdmin,tdmax,tmin,tmax,'jet',2.5)
    plt.subplots_adjust(0.05,0.05,0.95,0.95,wspace=0.20,hspace=0.20)
    plt.savefig(SWRCFSP+'/SWRC_1km_fcst/'+initdate+'/Upper_'+initdate+'_'+str(int(idx))+'.png')
    plt.close()

"""test!!!test"""
warnings.simplefilter('ignore')
parser=argparse.ArgumentParser(description="Plot Precipitation")
parser.add_argument('a1',metavar='|Init Date|',type=str,help='Init Date\n')
args=parser.parse_args()
initdate=args.a1
fcstdate=os.popen('ndate.exe +3 '+initdate).read().split('\n')[0]

filenames=sorted(glob.glob(SWRCFS+'/1km_System/Forecast_Product/Forecast/'+initdate+'/wrfout*'))

if len(filenames)!=0:
    os.system('mkdir -p '+SWRCFSP+'/SWRC_1km_fcst/'+initdate)
    for i,filename in enumerate(filenames):
        fcstdate=os.popen('ndate.exe +'+str(int(i))+' '+initdate).read().split('\n')[0]
        Thread(fcstdate,filename,initdate,i)

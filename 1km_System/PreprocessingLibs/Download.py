#!/usr/bin/env python

import os
import re
import gzip
import h5py
import time
import argparse
from urllib.request import urlopen
import datetime
from ftplib import FTP

# Base directories used by both RAP and PHSnABI downloads
SWRCFS = os.getenv('SWRCFS')
run_dir_prefix = SWRCFS + '/1km_System'
data_dir = run_dir_prefix + '/Data'
rap_dir = data_dir + '/RAP'
phsnabi_dir = data_dir + '/PHSnABI'

def get_date(start_date,hours):
    return os.popen('ndate.exe '+str(int(hours))+' '+str(int(start_date))).read().split('\n')[0]

def download_rap(start_date, forecast_hours):
    # Get the initialization date by subtracting 1 hour from the start_date
    init_date = get_date(start_date, -1)

    # Create the directory to store RAP data
    os.makedirs('{}/Data/RAP/{}'.format(run_dir_prefix, init_date),exist_ok=True)

    # Loop over the forecast hours
    for i in range(forecast_hours + 1):
        ii = i + 1
        iii = "{:02d}".format(ii)  # Format the forecast hour with leading zeroes (e.g., '02', '03', etc.)

        # Construct the AWS S3 RAP data URL
        rap_data_date = init_date[:8]  # Extract 'YYYYMMDD' from init_date
        rap_hour = init_date[8:10]     # Extract 'HH' from init_date
        aws_s3_url = 'https://noaa-rap-pds.s3.amazonaws.com/rap.{}/rap.t{}z.awp130bgrbf{}.grib2'.format(rap_data_date, rap_hour, iii)

        # Construct the local file path
        local_file = '{}/Data/RAP/{}/rap.t{}z.awp130bgrbf{}.grib2'.format(run_dir_prefix, init_date, rap_hour, iii)

         # Check if the file already exists, if not, download it
        if not os.path.isfile(local_file):
            print("Downloading: {}".format(aws_s3_url))
            os.system('wget {} -O {}'.format(aws_s3_url, local_file))
        else:
            print("File already exists: {}".format(local_file))

def DownloadUW(date):
    if time.localtime().tm_isdst==0:
        timelag=-5*3600
    else:
        timelag=-4*3600
    secdate_center=time.mktime(time.strptime(date,'%Y%m%d%H'))
    secdate_init=secdate_center-1800
    secdate_end=secdate_center+1800
    files=list(set(re.findall(r'PHSnABI_\d{8}_\d{3}_\d{6}.h5.gz',urlopen('ftp://ftp.ssec.wisc.edu/DR/PHSnABI/').read().decode("utf-8", errors="ignore"))))
    file_inuse=list()
    for cell in files:
        if secdate_init<=time.mktime(time.strptime(cell[8:27],'%Y%m%d_%j_%H%M%S'))<=secdate_end:
            file_inuse+=[cell]
    if len(file_inuse)!=0:
        cell=sorted(file_inuse)[0]
        os.system('wget ftp://ftp.ssec.wisc.edu/DR/PHSnABI/'+cell+' -O '+SWRCFS+'/1km_System/Data/PHSnABI/'+cell)
        return True,cell
    else:
        return False,None
            

def DownloadWU(date):
    if time.localtime().tm_isdst==0:
        timelag=-5*3600
    else:
        timelag=-4*3600
    secdate_center=time.mktime(time.strptime(date,'%Y%m%d%H'))
    dayofyear=time.strftime('%j',time.gmtime(secdate_center+timelag))
    secdate_init=secdate_center-1800
    secdate_end=secdate_center+1800
    files=list(set(re.findall(r'PHSnABI_\d{8}_\d{3}_\d{6}.h5.gz',urlopen('ftp://ftp.ssec.wisc.edu/DR/ABInPHS/'+date[:4]+'_'+date[4:6]+'_'+date[6:8]+'_'+dayofyear).read().decode("utf-8", errors="ignore"))))
    file_inuse=list()
    for cell in files:
        if secdate_init<=time.mktime(time.strptime(cell[8:27],'%Y%m%d_%j_%H%M%S'))<=secdate_end:
            file_inuse+=[cell]
    if len(file_inuse)!=0:
        cell=sorted(file_inuse)[0]
        os.system('wget ftp://ftp.ssec.wisc.edu/DR/ABInPHS/'+date[:4]+'_'+date[4:6]+'_'+date[6:8]+'_'+dayofyear+'/'+cell+' -O '+SWRCFS+'/1km_System/Data/PHSnABI/'+cell)
        return True,cell
    else:
        return False,None

def download_uw_phsnabi(startdate):
    if os.path.isfile(SWRCFS+'/1km_System/Data/PHSnABI/PHSnABI_'+startdate[:-2]+'_999_'+startdate[-2:]+'0000.h5')==False:
        flag,filename=DownloadUW(startdate)
        if flag==False:
            flag,filename=DownloadWU(startdate)
        if flag==True:
            os.system('gunzip -c '+SWRCFS+'/1km_System/Data/PHSnABI/'+filename+' > '+SWRCFS+'/1km_System/Data/PHSnABI/PHSnABI_'+startdate[:-2]+\
            '_999_'+startdate[-2:]+'0000.h5')
            os.system('rm -f '+SWRCFS+'/1km_System/Data/PHSnABI/'+filename)

def download_HU_PHSnABI(start_date):
    init_date=get_date(start_date,0)
    prefix=SWRCFS+'/1km_System/Data'
    day_of_year=datetime.datetime.strptime(init_date,'%Y%m%d%H').timetuple().tm_yday
    hu_datetime_format=init_date[:4]+'_'+init_date[4:6]+'_'+init_date[6:8]+'_'+('%03d' % day_of_year)
    url='http://cas.hamptonu.edu/~adinorscia/ABInPHS_Files/PHSnMWnABI/'
    file_to_download=sorted(list(set(re.findall('PMnABI_'+hu_datetime_format+'_t'+init_date[8:]+\
                    r'\d{4}_rtv_With\w{4,7}Polar.h5',urlopen(url).read().decode("utf-8", errors="ignore")))))[0]
    file_new_name=prefix+'/PHSnABI/PHSnABI_'+init_date[:8]+'_999_'+\
                    file_to_download.split('_')[5][1:][:2]+'0000.h5'
    os.system('wget -t 3 '+url+file_to_download+' -O '+file_new_name)
    return file_new_name

def download_HU_PHSnABI_Exp(start_date):
    init_date=get_date(start_date,0)
    prefix=SWRCFS+'/1km_System/Data'
    day_of_year=datetime.datetime.strptime(init_date,'%Y%m%d%H').timetuple().tm_yday
    hu_datetime_format=init_date[:4]+'_'+init_date[4:6]+'_'+init_date[6:8]+'_'+('%03d' % day_of_year)
    url='http://cas.hamptonu.edu/~adinorscia/ABInPHS_Files/PHSnABI/'
    file_to_download=sorted(list(set(re.findall('PHSnABI_'+hu_datetime_format+'_t'+init_date[8:]+\
                     r'\d{4}_rtv_With\w{4,7}Polar.h5',urlopen(url).read().decode("utf-8", errors="ignore")))))[0]
    file_new_name=prefix+'/PHSnABI/PHSnABI_'+init_date[:8]+'_999_'+\
                    file_to_download.split('_')[5][1:][:2]+'0000.h5'
    os.system('wget -t 3 '+url+file_to_download+' -O '+file_new_name)
    return file_new_name

def download_UW_PHSnABI(start_date):
    init_date=start_date
    prefix=SWRCFS+'/1km_System/Data'
    day_of_year=datetime.datetime.strptime(init_date,'%Y%m%d%H').timetuple().tm_yday
    hu_datetime_format=init_date[:4]+'_'+init_date[4:6]+'_'+init_date[6:8]+'_'+('%03d' % day_of_year)
    ftp=FTP('ftp.ssec.wisc.edu')
    ftp.login(user='anonymous', passwd='qi.zhang@hamptonu.edu')
    ftp.cwd('DR/PnA')
    a=''.join(ftp.nlst())
    b=sorted(list(set(re.findall('PMnABI_'+hu_datetime_format+'_t'+init_date[8:]+r'\d{4}_rtv_WithPastPolar.h5.gz',a))))[0]
    try:
        c=sorted(list(set(re.findall('PMnABI_'+hu_datetime_format+'_t'+init_date[8:]+r'\d{4}_rtv_WithCurrentPolar.h5.gz',a))))[0]
    except:
        c=''
        pass
    if len(c)!=0:
        try:
            file_new_name=prefix+'/PHSnABI/PHSnABI_'+init_date[:8]+'_999_'+c.split('_')[5][1:][:2]+'0000.h5'
            os.system('wget -t 3 ftp://ftp.ssec.wisc.edu/DR/PnA/'+c+' -O /tmp/'+c)
            os.system('gunzip /tmp/'+c)
            os.system('mv /tmp/'+c[:-3]+' '+file_new_name)
            return file_new_name
        except:
            return ''
            pass
    else:
        try:
            file_new_name=prefix+'/PHSnABI/PHSnABI_'+init_date[:8]+'_999_'+b.split('_')[5][1:][:2]+'0000.h5'
            os.system('wget -t 3 ftp://ftp.ssec.wisc.edu/DR/PnA/'+b+' -O /tmp/'+b)
            os.system('gunzip /tmp/'+b)
            os.system('mv /tmp/'+b[:-3]+' '+file_new_name)
            return file_new_name
        except:
            return ''
            pass

def download_LaRC_PHSnABI(start_date):

    init_date = get_date(start_date,0)

    prefix = SWRCFS + '/1km_System/Data/PHSnABI'

    dt = datetime.datetime.strptime(init_date,'%Y%m%d%H')

    year = dt.strftime('%Y')
    month = dt.strftime('%m')
    day = dt.strftime('%d')
    hour = dt.strftime('%H')
    doy = dt.strftime('%j')

    base_url = (
        'https://satcorps.larc.nasa.gov/prod/'
        'PHSnABI/GLASS_Products/EasternDomain/'
        f'{year}/{month}/{day}/'
    )

    file_to_download = (
        f'/PMnABI_{year}_{month}_{day}_{doy}'
        f'_t{hour}0000_rtv_WithPastPolar.h5.gz'
    )

    tmp_file = prefix + file_to_download

    file_new_name = (
        prefix +
        '/PHSnABI_' +
        init_date[:8] +
        '_999_' +
        hour +
        '0000.h5'
    )

    # Skip downloading if the output file already exists
    if os.path.exists(file_new_name):
        print(f'File already exists: {file_new_name}')
        return file_new_name

    os.system(
        f'wget -t 3 {base_url}{file_to_download} -O {tmp_file}'
    )

    os.system(f'gunzip -f {tmp_file}')

    os.system(
        f'mv {tmp_file[:-3]} {file_new_name}'
    )

    return file_new_name

parser=argparse.ArgumentParser(description="Download Data")
parser.add_argument('a1',metavar='|Init Date|',type=str,help='Init Date\n')
parser.add_argument('a2',metavar='|Forecast Hours|',type=int,help='Forecast Hours\n')
args=parser.parse_args()

# Create required directories automatically
os.makedirs(rap_dir, exist_ok=True)
os.makedirs(phsnabi_dir, exist_ok=True)

download_rap(args.a1,args.a2)
data_date=get_date(args.a1,0)
if os.path.isfile(SWRCFS+'/1km_System/Data/PHSnABI/PHSnABI_'+data_date[:-2]+'_999_'+data_date[-2:]+'0000.h5')==False:
    try:
        exit_flag=download_HU_PHSnABI(args.a1)
    except:
        exit_flag=download_LaRC_PHSnABI(args.a1)
        pass
tm1=os.popen('ndate.exe +1 '+data_date).read().split('\n')[0]
if os.path.isfile(SWRCFS+'/1km_System/Data/PHSnABI/PHSnABI_'+tm1[:-2]+'_999_'+tm1[-2:]+'0000.h5')==False:
    try:
        exit_flag=download_HU_PHSnABI(tm1)
    except:
        exit_flag=download_LaRC_PHSnABI(tm1)
        pass
tm2=os.popen('ndate.exe +2 '+data_date).read().split('\n')[0]
if os.path.isfile(SWRCFS+'/1km_System/Data/PHSnABI/PHSnABI_'+tm2[:-2]+'_999_'+tm2[-2:]+'0000.h5')==False:
    try:
        exit_flag=download_HU_PHSnABI(tm2)
    except:
        exit_flag=download_LaRC_PHSnABI(tm2)
        pass
tm3=os.popen('ndate.exe +3 '+data_date).read().split('\n')[0]
if os.path.isfile(SWRCFS+'/1km_System/Data/PHSnABI/PHSnABI_'+tm3[:-2]+'_999_'+tm3[-2:]+'0000.h5')==False:
    try:
        exit_flag=download_HU_PHSnABI(tm3)
    except:
        exit_flag=download_LaRC_PHSnABI(tm3)
        pass
shit=os.path.isfile(SWRCFS+'/1km_System/Data/PHSnABI/PHSnABI_'+data_date[:-2]+'_999_'+data_date[-2:]+'0000.h5')+\
     os.path.isfile(SWRCFS+'/1km_System/Data/PHSnABI/PHSnABI_'+tm1[:-2]+'_999_'+tm1[-2:]+'0000.h5')+\
     os.path.isfile(SWRCFS+'/1km_System/Data/PHSnABI/PHSnABI_'+tm2[:-2]+'_999_'+tm2[-2:]+'0000.h5')+\
     os.path.isfile(SWRCFS+'/1km_System/Data/PHSnABI/PHSnABI_'+tm3[:-2]+'_999_'+tm3[-2:]+'0000.h5')
if shit:
    print('9999')
else:
    print('0')

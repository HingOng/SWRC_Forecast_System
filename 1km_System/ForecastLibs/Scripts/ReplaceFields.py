#!/usr/bin/env python

import os
import warnings
import argparse
import numpy as np
from netCDF4 import Dataset

"""test!!!test"""
warnings.simplefilter('ignore')
parser=argparse.ArgumentParser(description="Write Wind")
parser.add_argument('a1',metavar='|CDA File|',type=str,help='Init Date\n')
parser.add_argument('a2',metavar='|RAP File|',type=str,help='Save Dir\n')
args=parser.parse_args()

os.system('md5sum '+args.a2)

flag1=Dataset(args.a1,'r')
flag2=Dataset(args.a2,'r+')
vars=['QVAPOR','W']
for cell_var in vars:
    trans=flag1.variables[cell_var][:]
    flag2.variables[cell_var][:]=trans
flag1.close()
flag2.close()

os.system('md5sum '+args.a2)
#Manually run ReplaceFields.py
#python $SWRCFS/1km_System/ForecastLibs/Scripts/ReplaceFields.py \
#$SWRCFS/1km_System/Forecast_Product/Forecast/2025030900/wrfinput_d01.2025-03-09_00:00:00 \
#$SWRCFS/1km_System/Analysis_Product/20250309/wrfout_d01_2025-03-09_00:00:00

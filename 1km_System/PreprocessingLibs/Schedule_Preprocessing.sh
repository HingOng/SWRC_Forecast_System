#!/usr/bin/env bash

echo 'SWRC_Forecast_System path: '$SWRCFS
source $SWRCFS/Static_env.sh
source $SWRCFS/1km_System/PreprocessingLibs/Run_Preprocessing.sh


utc_date_now=`date -u +"%Y%m%d%H"`
utc_date_inuse=`ndate.exe -3 ${utc_date_now}`
echo ${utc_date_inuse}

shitshow_flag=`$SWRCFS/1km_System/PreprocessingLibs/Download.py ${utc_date_inuse} 12`
echo ${shitshow_flag} > $SWRCFS/1km_System/download_log/download_${utc_date_now}.log
run_preprocessing ${utc_date_inuse} 6
if [ ${shitshow_flag} -eq 0 ]
then
exit 0
else
$SWRCFS/1km_System/ForecastLibs/Run_PHSnABI.sh -s ${utc_date_inuse} -f 12
fi

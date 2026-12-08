#!/usr/bin/env bash

while getopts s:f: option
do
case "${option}"
in
s) startdate=${OPTARG};;
f) forecasthours=${OPTARG};;
esac
done

#---Define directory for forecast analysis products---#
rootdir=$SWRCFS/1km_System/Analysis_Product
cd ${rootdir}/${startdate}
mkdir -p $SWRCFSB/1km_System/HWT_CDA/${startdate}

fcsthour=0

while [ ${fcsthour} -le 2 ]
do

#---Caculate Date for Each Forecast Hour---#
loopstartdate=`ndate.exe +$((10#${fcsthour})) ${startdate}`
if [ ${fcsthour} == 2 ]
then
loopenddate=`ndate.exe +2 ${loopstartdate}`
forecasthours=2
#$SWRCFS/1km_System/ForecastLibs/Convert2Grib2_Initial.sh -s ${startdate} &> /dev/null &
else
loopenddate=`ndate.exe +1 ${loopstartdate}`
forecasthours=1
fi
dfidate=`ndate.exe -1 ${loopstartdate}`

#---Wait for PHSnABI---#
i=0
while [ ! -f "$SWRCFS/1km_System/Data/PHSnABI/PHSnABI_${loopstartdate:0:8}_999_${loopstartdate:8:2}0000.h5" ]
do
nwdate=`date -u`
echo ${nwdate} "Waiting for Data"
sleep 30
i=$[ ${i} + 1 ]
#i=$((i + 1))
if [ ${i} -gt 60 ]
then
echo "PHSnABI is NOT Ready, Do WITHOUT it!"
break
fi
done
sleep 120
nwdate=`date -u`
echo "Start @ "${nwdate}

#---Quality Control---#
phsnabifile=`find $SWRCFS/1km_System/Data/PHSnABI -iname PHSnABI_${loopstartdate:0:8}_???_${loopstartdate:8:2}????.h5`
python $SWRCFS/1km_System/Quality_Control/VarQC4PHSnABI.py \
./wrfinput_d01.${loopstartdate:0:4}-${loopstartdate:4:2}-${loopstartdate:6:2}_${loopstartdate:8:2}:00:00 \
${phsnabifile} \
$SWRCFS/1km_System/Quality_Control/bufrtable \
./

#---Run GSI---#
randomfilename=`cat /dev/urandom | tr -dc 'a-zA-Z0-9' | fold -w 10 | head -n 1`
mkdir -p $SWRCFS/1km_System/Slurm_logs/Analysis

cat << EOF > /tmp/HWTC${startdate}${randomfilename}.sh
#!/bin/bash
#SBATCH --job-name=HWTC${startdate}${randomfilename}
#SBATCH --partition=compute
#SBATCH --nodes=2
#SBATCH --ntasks-per-node=128
#SBATCH --time=36:00:00
#SBATCH --output=$SWRCFS/1km_System/Slurm_logs/Analysis/HWTC${startdate}${randomfilename}_%j.out
#SBATCH --error=$SWRCFS/1km_System/Slurm_logs/Analysis/HWTC${startdate}${randomfilename}_%j.err

source $SWRCFS/Static_env.sh
source $SWRCFS/1km_System/ForecastLibs/Run_GSI.sh
source $SWRCFS/1km_System/ForecastLibs/Run_WRF_With_DFI.sh

run_gsi ${loopstartdate} ${rootdir}/${startdate}
run_wrf ${loopstartdate} ${loopenddate} ${dfidate} ${forecasthours} ${rootdir}/${startdate}
EOF

#---Submit Jobs---#
job_id=$(sbatch /tmp/HWTC${startdate}${randomfilename}.sh | awk '{print $4}')
echo "Submitted job ${job_id}"

#---Wait for End---#
sleep 300

while true
do
    job_status=$(squeue -j "${job_id}" -h -o %T)
    echo "Job ${job_id} status: ${job_status}"

    if [ -z "${job_status}" ]; then
        final_status=$(sacct -j "${job_id}" --format=State --noheader | head -n 1 | xargs)
        echo "Job ${job_id} final state: ${final_status}"
        break
    fi

    sleep 30
done

#fcsthour=$[ ${fcsthour} + 1 ]
fcsthour=$((fcsthour + 1))
done
#/data/common/qi.zhang/Test/HWT_Continuious_DA/PostprocessingLibs/Convert2Grib2_Forecast.sh -s ${startdate} &> /dev/null &
startdate_20=`ndate.exe +2 ${startdate}`

#---Analysis cycle finishes & Starts Postprocessing---#
$SWRCFS/1km_System/PostprocessingLibs/PlotSurface_opt4.py ${startdate}
$SWRCFS/1km_System/PostprocessingLibs/PlotUpperLevel_opt4.py ${startdate}
$SWRCFS/1km_System/PostprocessingLibs/GenerateHTML_opt4.py ${startdate}
$SWRCFS/1km_System/PostprocessingLibs/RewriteNetCDF_opt5.py ${startdate}

#---Starts Forecast Cycle---#
startdate_201=`ndate.exe +3 ${startdate}`
#indication_flag=$[ ${startdate_201:8:2} % 2 ]
indication_flag=$((10#${startdate_201:8:2} % 2))
if [ ${indication_flag} -eq 0 ]
then
$SWRCFS/1km_System/ForecastLibs/Scripts/Run_Preprocessing.sh -s ${startdate_201} -f 12
fi
#After finishing the analysis cycle, if the next forecast-cycle start time is an even UTC hour, start the 12-hour forecast preprocessing cycle.

#!/usr/bin/env bash

echo 'Environment Setup:'

SWRCFS=`pwd`
echo 'SWRC Forecast System Path: '$SWRCFS

source Static_env.sh
echo 'Static Environment Path: '$BASE

SWRCFSB=/data/swrc2/$USER
if [[ -d "$SWRCFSB" ]] && [[ -w "$SWRCFSB" ]] && [[ -x "$SWRCFSB" ]]; then
    echo 'Backup Data Path: '$SWRCFSB
else
    echo '------------------------------------------------------'
    echo 'WARNING: Backup Data Path: '$SWRCFSB' is not writable.'
    echo '------------------------------------------------------'
fi

SWRCFSD=/data/common/hing.ong/SWRC_Forecast_System_geog_data
if [[ -d "$SWRCFSD" ]] && [[ -r "$SWRCFSD" ]] && [[ -x "$SWRCFSD" ]]; then
    echo 'WPS Geographical Data Path: '$SWRCFSD
else
    echo '----------------------------------------------------------------'
    echo 'WARNING: WPS Geographical Data Path: '$SWRCFSD' is not readable.'
    echo '----------------------------------------------------------------'
fi

SWRCFSP=/mnt/home/$USER/public_html
SWRCFSW=https://cas.hamptonu.edu/~$USER
if [[ -d "$SWRCFSP" ]] && [[ -w "$SWRCFSP" ]] && [[ -x "$SWRCFSP" ]]; then
    echo 'Publishing Data Local Path: '$SWRCFSP
    if wget --spider $SWRCFSW 2>/dev/null; then
        echo 'Publishing Data External Link: '$SWRCFSW
        echo 'Testing the access to '$SWRCFSW

cat << EOF > $SWRCFSP/public_html.test
Writing test to $SWRCFSP succeeded.
Downloading test from $SWRCFSW succeeded.
EOF

cat << EOF > $SWRCFS/public_html.test
WARNING: At least one of the following tests failed:
1. Writing to $SWRCFSP
2. Downloading from $SWRCFSW.
EOF

        wget -O $SWRCFS/public_html.test $SWRCFSW/public_html.test
	rm -f $SWRCFSP/public_html.test
	echo '---------------------------------------------------------------'
	cat $SWRCFS/public_html.test
        echo '---------------------------------------------------------------'
	rm -f $SWRCFS/public_html.test
    else
	echo '---------------------------------------------------------------------'
        echo 'WARNING: Publishing Data External Path: '$SWRCFSW' is not accessible.'
	echo '---------------------------------------------------------------------'
    fi
else
    echo '----------------------------------------------------------------'
    echo 'WARNING: Publishing Data Local Path: '$SWRCFSP' is not writable.'
    echo '----------------------------------------------------------------'
fi

if [ -f $BASE/models/comGSIv3.7_EnKFv1.3/fix/prepobs_prep.bufrtable ]; then
    ln -sf $BASE/models/comGSIv3.7_EnKFv1.3/fix/prepobs_prep.bufrtable $SWRCFS/1km_System/Quality_Control/bufrtable
else
    echo '---------------------'
    echo 'bufrtable is missing.'
    echo '---------------------'
fi	

cat << EOF > 1km.cron
# For details see man 4 crontabs

# Example of job definition:
# .---------------- minute (0 - 59)
# |  .------------- hour (0 - 23)
# |  |  .---------- day of month (1 - 31)
# |  |  |  .------- month (1 - 12) OR jan,feb,mar,apr ...
# |  |  |  |  .---- day of week (0 - 6) (Sunday=0 or 7) OR sun,mon,tue,wed,thu,fri,sat
# |  |  |  |  |
# *  *  *  *  * user-name  command to be executed

# CDA, Runs model ICs, BCs, data assimilation, model forecasts, post-processing, display and website
45 * * * * . $SWRCFS/SWRCFS_env.sh; $SWRCFS/1km_System/PreprocessingLibs/Schedule_Preprocessing.sh >> $SWRCFS/1km_System/download_log/cron_preprocessing_\`date "+\%y_\%m_\%d_\%H"\`.log 2>&1

#To run this cronjob, type:  crontab 1km.cron
#To see the currently running cronjob, type:  crontab -l
#To stop the currently running cronjob, type:  crontab -r
EOF

chmod 744 1km.cron
echo '1km.cron generated'

cat << EOF > SWRCFS_env.sh
#!/usr/bin/env bash

export SWRCFS=$SWRCFS
export SWRCFSE=$BASE
export SWRCFSP=$SWRCFSP
export SWRCFSB=$SWRCFSB
export SWRCFSD=$SWRCFSD
export SWRCFSW=$SWRCFSW
EOF

chmod 744 SWRCFS_env.sh
echo 'SWRCFS_env.sh generated'

mkdir -p 1km_System/download_log

echo '----------------------------------------'
echo 'SWRC Forecast System setup successfully.'
echo '----------------------------------------'
echo 'To update the WRF or GSI namelists,'
echo 'find and edit them in 1km_System/Static or 1km_System/GSI_Static'
echo 'To update static environment setup,'
echo 'e.g., to update the WRF executables,'
echo 'manually edit Static_env.sh'
echo 'To update user-dependent environment setup,'
echo 'e.g., to save post-processed data to a non-public directory,'
echo 'manually edit SWRCFS_env.sh or edit this script and rerun it.'
echo 'To update operational run schedule,'
echo 'manually edit 1km.cron or edit this script and rerun it.'

#!/usr/bin/env bash

function run_gsi {
export start_date=$1
export GSI_RUN_DIR=$2
export PERPBUFR_NAME=`ls ${GSI_RUN_DIR}/PHSnABI*.prepbufr | tail -n 1`
echo ${PERPBUFR_NAME}
export GSIROOT=${COMGSI_HOME}
export CRTM_ROOT=${CRTM_COEFFS}
export dadir=${GSI_RUN_DIR}/${start_date}_da
export BK_FILE=${GSI_RUN_DIR}/wrfinput_d01.${start_date:0:4}-${start_date:4:2}-${start_date:6:2}_${start_date:8:2}:00:00
mkdir -p ${dadir}

ANAL_TIME=${start_date}
FIX_ROOT=${GSI_FIX}
GSI_EXE=${GSI_EXEC}/gsi.exe
gsi_namelist=$SWRCFS/1km_System/GSI_Static/Static/comgsi_namelist.sh
if_hybrid=No
if_4DEnVar=No
if_observer=No
bk_core=ARW
bkcv_option=NAM
if_clean=clean
BYTE_ORDER=Big_Endian
workdir=$dadir
mkdir -p ${workdir}
cd ${workdir}
ln -sf ${BK_FILE} ./wrf_inout
md5_old=`md5sum wrf_inout`

cp ${GSI_EXE} ${workdir}/gsi.exe
ln -sf ${PERPBUFR_NAME} ./prepbufr

if [ ${bkcv_option} = GLOBAL ] ; then
  echo ' Use global background error covariance'
  BERROR=${FIX_ROOT}/${BYTE_ORDER}/nam_glb_berror.f77.gcv
  OBERROR=${FIX_ROOT}/prepobs_errtable.global
  if [ ${bk_core} = NMM ] ; then
    ANAVINFO=$SWRCFS/1km_System/GSI_Static/Static/anavinfo_arw_netcdf
  fi
  if [ ${bk_core} = ARW ] ; then
    ANAVINFO=$SWRCFS/1km_System/GSI_Static/Static/anavinfo_arw_netcdf
  fi
  if [ ${bk_core} = NMMB ] ; then
    ANAVINFO=$SWRCFS/1km_System/GSI_Static/Static/anavinfo_arw_netcdf
  fi
else
  echo ' Use NAM background error covariance'
  BERROR=${FIX_ROOT}/${BYTE_ORDER}/nam_nmmstat_na.gcv
  OBERROR=${FIX_ROOT}/nam_errtable.r3dv
  if [ ${bk_core} = NMM ] ; then
     ANAVINFO=$SWRCFS/1km_System/GSI_Static/Static/anavinfo_arw_netcdf
  fi
  if [ ${bk_core} = ARW ] ; then
     ANAVINFO=$SWRCFS/1km_System/GSI_Static/Static/anavinfo_arw_netcdf
  fi
  if [ ${bk_core} = NMMB ] ; then
     ANAVINFO=$SWRCFS/1km_System/GSI_Static/Static/anavinfo_arw_netcdf
  fi
fi

if [ -f satbias_angle ]
then
rm -f satbias_angle
fi
cp ${scripts_dir}/satbias_ang.out ./satbias_angle

if [ -f satbias_in ]
then
rm -f satbias_in
fi
cp ${scripts_dir}/satbias_out ./satbias_in

if [ -f satbias_in ]
then
rm -f satbias_pc
fi
cp ${scripts_dir}/satbias_pc.out ./satbias_pc

SATINFO=${FIX_ROOT}/global_satinfo.txt
CONVINFO=$SWRCFS/1km_System/GSI_Static/Static/convinfo.txt
OZINFO=${FIX_ROOT}/global_ozinfo.txt
PCPINFO=${FIX_ROOT}/global_pcpinfo.txt

cp $ANAVINFO anavinfo
cp $BERROR   berror_stats
cp $SATINFO  satinfo
cp $CONVINFO convinfo
cp $OZINFO   ozinfo
cp $PCPINFO  pcpinfo
cp $OBERROR  errtable

CRTM_ROOT_ORDER=${CRTM_ROOT}
CRTM_OLD_EXTRA=${CRTM_ROOT_ORDER}/CRTM_2.3.0_old

emiscoef_IRwater=${CRTM_ROOT_ORDER}/EmisCoeff/IR_Water/Big_Endian/Nalli.IRwater.EmisCoeff.bin
emiscoef_IRice=${CRTM_ROOT_ORDER}/EmisCoeff/IR_Ice/SEcategory/Big_Endian/NPOESS.IRice.EmisCoeff.bin
emiscoef_IRland=${CRTM_ROOT_ORDER}/EmisCoeff/IR_Land/SEcategory/Big_Endian/NPOESS.IRland.EmisCoeff.bin
emiscoef_IRsnow=${CRTM_ROOT_ORDER}/EmisCoeff/IR_Snow/SEcategory/Big_Endian/NPOESS.IRsnow.EmisCoeff.bin
emiscoef_VISice=${CRTM_OLD_EXTRA}/NPOESS.VISice.EmisCoeff.bin
emiscoef_VISland=${CRTM_OLD_EXTRA}/NPOESS.VISland.EmisCoeff.bin
emiscoef_VISsnow=${CRTM_OLD_EXTRA}/NPOESS.VISsnow.EmisCoeff.bin
emiscoef_VISwater=${CRTM_OLD_EXTRA}/NPOESS.VISwater.EmisCoeff.bin
emiscoef_MWwater=${CRTM_ROOT_ORDER}/EmisCoeff/MW_Water/Big_Endian/FASTEM6.MWwater.EmisCoeff.bin
aercoef=${CRTM_ROOT_ORDER}/AerosolCoeff/Big_Endian/AerosolCoeff.bin
cldcoef=${CRTM_ROOT_ORDER}/CloudCoeff/Big_Endian/CloudCoeff.bin

ln -s $emiscoef_IRwater ./Nalli.IRwater.EmisCoeff.bin
ln -s $emiscoef_IRice ./NPOESS.IRice.EmisCoeff.bin
ln -s $emiscoef_IRsnow ./NPOESS.IRsnow.EmisCoeff.bin
ln -s $emiscoef_IRland ./NPOESS.IRland.EmisCoeff.bin
ln -s $emiscoef_VISice ./NPOESS.VISice.EmisCoeff.bin
ln -s $emiscoef_VISland ./NPOESS.VISland.EmisCoeff.bin
ln -s $emiscoef_VISsnow ./NPOESS.VISsnow.EmisCoeff.bin
ln -s $emiscoef_VISwater ./NPOESS.VISwater.EmisCoeff.bin
ln -s $emiscoef_MWwater ./FASTEM6.MWwater.EmisCoeff.bin
ln -s $aercoef  ./AerosolCoeff.bin
ln -s $cldcoef  ./CloudCoeff.bin
for file in `awk '{if($1!~"!"){print $1}}' ./satinfo | sort | uniq` ;do
   ln -s ${CRTM_OLD_EXTRA}/${file}.SpcCoeff.bin ./
   ln -s ${CRTM_OLD_EXTRA}/${file}.TauCoeff.bin ./
done

vs_op='1.0,'
hzscl_op='0.373,0.746,1.50,'
if [ ${bkcv_option} = GLOBAL ] ; then
   vs_op='0.7,'
   hzscl_op='1.7,0.8,0.5,'
fi
if [ ${bk_core} = NMMB ] ; then
   vs_op='0.6,'
fi
   bk_core_arw='.false.'
   bk_core_nmm='.true.'
   bk_core_nmmb='.false.'
   bk_if_netcdf='.true.'
if [ ${bk_core} = ARW ] ; then
   bk_core_arw='.true.'
   bk_core_nmm='.false.'
   bk_core_nmmb='.false.'
   bk_if_netcdf='.true.'
fi
if [ ${bk_core} = NMMB ] ; then
   bk_core_arw='.false.'
   bk_core_nmm='.false.'
   bk_core_nmmb='.true.'
   bk_if_netcdf='.false.'
fi
if [ ${if_observer} = Yes ] ; then
  nummiter=0
  if_read_obs_save='.true.'
  if_read_obs_skip='.false.'
else
  nummiter=2
  if_read_obs_save='.false.'
  if_read_obs_skip='.false.'
fi
. $gsi_namelist

if [ ${bk_core} = ARW ] || [ ${bk_core} = NMM ] ; then
bklevels=`ncdump -h wrf_inout | grep "bottom_top =" | awk '{print $3}' `
bklevels_stag=`ncdump -h wrf_inout | grep "bottom_top_stag =" | awk '{print $3}' `
anavlevels=`cat anavinfo | grep ' sf ' | tail -1 | awk '{print $2}' `  # levels of sf, vp, u, v, t, etc
anavlevels_stag=`cat anavinfo | grep ' prse ' | tail -1 | awk '{print $2}' `  # levels of prse
sed -i 's/ '$anavlevels'/ '$bklevels'/g' anavinfo
sed -i 's/ '$anavlevels_stag'/ '$bklevels_stag'/g' anavinfo
fi

export OMP_NUM_THREADS=1
GSI_NTASKS=${SLURM_NTASKS:-256}

echo "Running GSI with ${GSI_NTASKS} MPI tasks using mpirun style"
echo "SLURM_JOB_ID=${SLURM_JOB_ID}"
echo "SLURM_NTASKS=${SLURM_NTASKS}"

#time mpirun -np ${GSI_NTASKS} -x OMP_NUM_THREADS ./gsi.exe > stdout 2>&1
time mpirun \
  --mca pml ob1 \
  --mca btl self,tcp \
  --mca mtl ^ofi,psm2 \
  --mca btl_base_warn_component_unused 0 \
  -np ${GSI_NTASKS} \
  -x OMP_NUM_THREADS \
  ./gsi.exe > stdout 2>&1
error=$?

if [ ${error} -ne 0 ]; then
  echo "ERROR: ${GSI} crashed  Exit status=${error}"
  exit ${error}
fi
ls -l * > list_run_directory_mem${ensmemid}
ln -s stdout      stdout.anl.${ANAL_TIME}
ln -s wrf_inout   wrfanl.${ANAL_TIME}
ln -s fort.201    fit_p1.${ANAL_TIME}
ln -s fort.202    fit_w1.${ANAL_TIME}
ln -s fort.203    fit_t1.${ANAL_TIME}
ln -s fort.204    fit_q1.${ANAL_TIME}
ln -s fort.207    fit_rad1.${ANAL_TIME}

loops="01 03"
for loop in $loops; do

case $loop in
  01) string=ges;;
  03) string=anl;;
   *) string=$loop;;
esac
listall=`ls pe* | cut -f2 -d"." | awk '{print substr($0, 0, length($0)-3)}' | sort | uniq `

  for type in $listall; do
     count=`ls pe*${type}_${loop}* | wc -l`
     if [[ $count -gt 0 ]]; then
        cat pe*${type}_${loop}* > diag_${type}_${string}.${ANAL_TIME}
     fi
  done
done
md5_new=`md5sum wrf_inout`
ls -l * > list_run_directory
if [ ${if_clean} = clean ]; then
 echo ' Clean working directory after GSI run'
 rm -f *Coeff.bin     # all CRTM coefficient files
 rm -f pe0*           # diag files on each processor
 rm -f obs_input.*    # observation middle files
 rm -f siganl sigf03  # background middle files
 rm -f fsize_*        # delete temperal file for bufr size
 rm -f wrfanl.*
 rm -f prepbufr
 rm -f amsuabufr
 rm -f hrs4bufr
 rm -f mhsbufr
 rm -f l2rwbufr
 rm -f radarbufr
 rm -f satwndbufr
 rm -f gsndbufr
 rm -f gsi.exe
 rm -f fit_*
 rm -f stdout.*
 rm -f wrf_inout
 rm -f satbias_angle
 rm -f satbias_in
 rm -f satbias_pc
fi
echo ${md5_old} ${md5_new}
}

#run_gsi ${run_start_date} ${run_dir}

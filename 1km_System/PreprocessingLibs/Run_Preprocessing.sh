#!/usr/bin/env bash

function run_preprocessing
{
start_date=$1
forecast_hours=$2
run_dir_prefix=$SWRCFS/1km_System

# Calculate Date
forecast_start_date=${start_date} #`ndate.exe +1 ${start_date}`
forecast_end_date=`ndate.exe +$((10#${forecast_hours})) ${forecast_start_date}`
rap_data_date=`ndate.exe -1 ${start_date}`

mkdir -p ${run_dir_prefix}/Analysis_Product/${forecast_start_date}/preprocessing
cd ${run_dir_prefix}/Analysis_Product/${forecast_start_date}/preprocessing
cp -rf ${run_dir_prefix}/Static/WPS/* ./
cp -rf ${run_dir_prefix}/Static/WRF/* ./
cp -f ${WPS_HOME}/link_grib.csh ./
cp -f ${WPS_HOME}/ungrib.exe ./
cp -f ${WPS_HOME}/metgrid.exe ./
cp -f ${WRF_DIR}/main/real.exe ./


./link_grib.csh ${run_dir_prefix}/Data/RAP/${rap_data_date}/rap.t??z.awp130bgrbf??.grib2
cat << EOF > namelist.wps
&share
 wrf_core = 'ARW',
 max_dom = 1,
 start_date = '${forecast_start_date:0:4}-${forecast_start_date:4:2}-${forecast_start_date:6:2}_${forecast_start_date:8:2}:00:00',
 end_date   = '${forecast_end_date:0:4}-${forecast_end_date:4:2}-${forecast_end_date:6:2}_${forecast_end_date:8:2}:00:00',
 interval_seconds = 3600
 io_form_geogrid = 2,
/
&geogrid
 parent_id         =   1,
 parent_grid_ratio =   1,
 i_parent_start    =   1,
 j_parent_start    =   1,
 e_we              =  420,
 e_sn              =  420,
 geog_data_res = 'default','default',
 dx = 1000,
 dy = 1000,
 map_proj = 'lambert',
 ref_lat   =  37.2,
 ref_lon   = -76.7999,
 truelat1  =  20,
 truelat2  =  55,
 stand_lon = -76.7999,
 geog_data_path = '$SWRCFSD'
/
&metgrid
 fg_name = 'FILE'
 io_form_metgrid = 2,
/
EOF
./ungrib.exe; ./metgrid.exe
cat << EOF > namelist.input
&time_control
run_days                            = 0,
run_hours                           = ${forecast_hours},
run_minutes                         = 0,
run_seconds                         = 0,
start_year                          = ${forecast_start_date:0:4},
start_month                         = ${forecast_start_date:4:2},
start_day                           = ${forecast_start_date:6:2},
start_hour                          = ${forecast_start_date:8:2},
end_year                            = ${forecast_end_date:0:4},
end_month                           = ${forecast_end_date:4:2},
end_day                             = ${forecast_end_date:6:2},
end_hour                            = ${forecast_end_date:8:2},
interval_seconds                    = 3600,
input_from_file                     = .true.,
history_interval                    = 60,
frames_per_outfile                  = 1,
restart                             = .false.,
restart_interval                    = 7200000,
io_form_history                     = 2,
io_form_restart                     = 2,
io_form_input                       = 2,
io_form_boundary                    = 2,
auxinput4_inname                    = "wrflowinp_d<domain>"
auxinput4_interval                  = 21600
io_form_auxinput4                   = 2
nwp_diagnostics                     = 0
force_use_old_data                  = .true.,
all_ic_times                        = .true.,
/
&domains
time_step                           = 15,
time_step_fract_num                 = 0,
time_step_fract_den                 = 1,
max_dom                             = 1,
e_we                                = 420,
e_sn                                = 420,
e_vert                              = 51,
p_top_requested                     = 10000,
num_metgrid_levels                  = 51,
num_metgrid_soil_levels             = 8,
dx                                  = 1000,
dy                                  = 1000,
grid_id                             = 1,     2,     3,
parent_id                           = 0,     1,     2,
i_parent_start                      = 1,     31,    30,
j_parent_start                      = 1,     17,    30,
parent_grid_ratio                   = 1,     3,     3,
parent_time_step_ratio              = 1,     3,     3,
feedback                            = 1,
smooth_option                       = 0,
force_sfc_in_vinterp                = 3
interp_type                         = 1
lowest_lev_from_sfc                 = .false.
lagrange_order                      = 1
force_sfc_in_vinterp                = 3
zap_close_levels                    = 500
sfcp_to_sfcp                        = .false.
adjust_heights                      = .false.
eta_levels   =   1.0000, 0.9980, 0.9940, 0.9870, 0.9750, 0.9590,
         0.9390, 0.9160, 0.8920, 0.8650, 0.8350, 0.8020, 0.7660,
         0.7270, 0.6850, 0.6400, 0.5920, 0.5420, 0.4970, 0.4565,
         0.4205, 0.3877, 0.3582, 0.3317, 0.3078, 0.2863, 0.2670,
         0.2496, 0.2329, 0.2188, 0.2047, 0.1906, 0.1765, 0.1624,
         0.1483, 0.1342, 0.1201, 0.1060, 0.0919, 0.0778, 0.0657,
         0.0568, 0.0486, 0.0409, 0.0337, 0.0271, 0.0209, 0.0151,
         0.0097, 0.0047, 0.0000,
use_adaptive_time_step              = .true.
step_to_output_time                 = .true.
target_cfl                          = 0.9
target_hcfl                         = 0.9
max_step_increase_pct               = 5
starting_time_step                  = 10
max_time_step                       = 60
min_time_step                       = 5
/
&dfi_control
/
&physics
mp_physics                          = 8,
ra_lw_physics                       = 4,
ra_sw_physics                       = 4,
radt                                = 20,
sf_sfclay_physics                   = 5,
sf_surface_physics                  = 3,
bl_pbl_physics                      = 5,
bldt                                = 0,
cu_physics                          = 0,
cudt                                = 0,
isfflx                              = 1,
ifsnow                              = 1,
icloud                              = 1,
surface_input_source                = 1,
num_soil_layers                     = 9,
mp_zero_out                         = 2,
mp_zero_out_thresh                  = 1.e-8,
sf_urban_physics                    = 0,     0,     1,
num_land_cat                        = 21,
sst_update                          = 0,
do_radar_ref                        = 1,
/
&fdda
grid_fdda = 0
gfdda_inname = "wrffdda_d<domain>"
gfdda_interval_m = 5
gfdda_end_h = 1
io_form_gfdda = 2
if_no_pbl_nudging_uv = 1
if_no_pbl_nudging_t = 1
if_no_pbl_nudging_ph = 1
if_no_pbl_nudging_q = 1
if_zfac_uv = 1
k_zfac_uv = 10
if_zfac_t = 1
k_zfac_t = 10
if_zfac_q = 1
k_zfac_q = 10
guv = 0
gt = 0.005
gq = 0.005
xwavenum = 5
ywavenum = 5
/
&dynamics
hybrid_opt                          = 2,
w_damping                           = 1,
diff_opt                            = 1,      1,      1,
km_opt                              = 4,      4,      4,
diff_6th_opt                        = 2,      0,      0,
diff_6th_factor                     = 0.12,   0.12,   0.12,
base_temp                           = 290.
damp_opt                            = 3,
zdamp                               = 5000.,  5000.,  5000.,
dampcoef                            = 0.2,    0.2,    0.2
khdif                               = 0,      0,      0,
kvdif                               = 0,      0,      0,
non_hydrostatic                     = .true., .true., .true.,
moist_adv_opt                       = 1,      1,      1,
scalar_adv_opt                      = 1,      1,      1,
gwd_opt                             = 1,
/
&bdy_control
spec_bdy_width                      = 5,
spec_zone                           = 1,
relax_zone                          = 4,
specified                           = .true., .false.,.false.,
nested                              = .false., .true., .true.,
/
&grib2
/
&namelist_quilt
nio_tasks_per_group = 0,
nio_groups = 1,
/
EOF
mpirun -x LD_LIBRARY_PATH -n 16 ./real.exe

if [ ! -f wrfinput_d01 ] || [ ! -f wrfbdy_d01 ]; then
    echo "ERROR: real.exe failed. wrfinput_d01 or wrfbdy_d01 missing."
    exit 1
fi

mv wrfinput_d01 wrfinput_d01.${forecast_start_date:0:4}-${forecast_start_date:4:2}-${forecast_start_date:6:2}_${forecast_start_date:8:2}:00:00
mv wrfinput_d01* ../
mv wrfbdy_d01 ../
cd ..
#rm -rf preprocessing
mkdir -p $SWRCFSB/1km_System/Backup_Input_File
cp -rf ${run_dir_prefix}/Analysis_Product/${forecast_start_date} $SWRCFSB/1km_System/Backup_Input_File
}

#run_preprocessing ${startdate} ${forecasthours} ${prefix}

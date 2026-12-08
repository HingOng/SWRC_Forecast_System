#!/usr/bin/env bash

function run_wrf {
start_date=$1
end_date=$2
dfi_date=$3
exec_hrs=$4
GSI_RUN_DIR=$5
cd ${GSI_RUN_DIR}
mkdir -p ${GSI_RUN_DIR}/Forecast
cd ${GSI_RUN_DIR}/Forecast

cp -f ${WRF_DIR}/run/* ./
cp -f ${WRFDA_HOME}/var/da/da_update_bc.exe ./

ln -sf ${GSI_RUN_DIR}/wrfinput_d01.${start_date:0:4}-${start_date:4:2}-${start_date:6:2}_${start_date:8:2}:00:00 ./wrfinput_d01
ln -sf ${GSI_RUN_DIR}/wrfbdy_d01 ./wrfbdy_d01
cat << EOF > namelist.input
&time_control
run_days                            = 0,
run_hours                           = ${exec_hrs},
run_minutes                         = 0,
run_seconds                         = 0,
start_year                          = ${start_date:0:4},
start_month                         = ${start_date:4:2},
start_day                           = ${start_date:6:2},
start_hour                          = ${start_date:8:2},
end_year                            = ${end_date:0:4},
end_month                           = ${end_date:4:2},
end_day                             = ${end_date:6:2},
end_hour                            = ${end_date:8:2},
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
time_step_dfi                       = 15,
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
starting_time_step                  = 1
max_time_step                       = 30
min_time_step                       = 1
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
constant_bc                         = .true.
/
&grib2
/
&namelist_quilt
nio_tasks_per_group = 0,
nio_groups = 1,
/
EOF
cat << EOF > parame.in
&control_param
da_file='./wrfvar_output'
wrf_bdy_file='./wrfbdy_d01'
domain_id=1
debug=.true.
update_lateral_bdy=.true.
update_low_bdy=.false.
update_lsm=.false.
low_bdy_only = .false.
var4d_lbc = .false.
/
EOF

ln -sf wrfinput_d01 ./wrfvar_output
./da_update_bc.exe > daupbc.log
rm -f ./wrfvar_output

export OMP_NUM_THREADS=1
WRF_NTASKS=${SLURM_NTASKS:-256}

echo "Running WRF with ${WRF_NTASKS} MPI tasks"

#time srun -n ${WRF_NTASKS} ./wrf.exe > wrf.log 2>&1
time mpirun \
  --mca pml ob1 \
  --mca btl self,tcp \
  --mca mtl ^ofi,psm2 \
  --mca btl_base_warn_component_unused 0 \
  -np ${WRF_NTASKS} \
  -x OMP_NUM_THREADS \
  ./wrf.exe > wrf.log 2>&1
error=$?

if [ ${error} -ne 0 ]; then
  echo "ERROR: wrf.exe crashed. Exit status=${error}"
  exit ${error}
fi

mv wrfout_d01* ../
cd ..
#rm -rf Forecast
#cp wrfout_d01_${end_date:0:4}-${end_date:4:2}-${end_date:6:2}_${end_date:8:2}:00:00 wrfinput_d01.${end_date:0:4}-${end_date:4:2}-${end_date:6:2}_${end_date:8:2}:00:00
}

#run_wrf ${run_start_date} ${run_end_date} ${run_hours} ${run_dir}

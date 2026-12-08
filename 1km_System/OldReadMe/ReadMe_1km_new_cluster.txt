NOTES BY HING ONG:

To make the system more flexible, I replaced '/data/common/shak.karim/SWRC_Forecast_System' as '$SWRCFS', which can be set by the 'export' command.

**********************Severe Weather Research Center (SWRC) 1-km Forecast System - New Cluster******************************

KEY NOTES:

A) SWRC Forecast Products are based on the assimilation of combined Polar Hyper-spectral Sounding and Advanced Baseline Imager (PHSnABI) water vapor & temperature retrievals into a GSI-WRF-based Numerical Weather Prediction system.

B) The system uses NOAA RAP-configured WRF for 1-km resolution forecasts. Data assimilation is performed by the NOAA operational Grid-point Statistical Interpolation (GSI) system.

C) The 1-km forecast domain covers the Hampton Roads region.

D) The system runs continuously by performing an analysis cycle to spin up model variables. This analysis then serves as the initial condition for the forecast cycle. The boundary condition is provided by NOAA RAP13km for both analysis and forecast cycles.

E) Forecasts are generated every 2 even UTC hours, and the current forecast length is 12 hours [can be extended to longer]. For example, a Forecast Starts at  2026062000 UTC (YYYYMMDDHH) would End at 2026062012 UTC.

F) The system is now running on the new SLURM-based cluster. The forecasting system is not compatible with the cluster's default GNU Fortran/GCC 11.5.0 and Pirate's default OpenMPI 4.1.1 environment. The main reason is that the system uses comGSI 3.7, an older GSI version that has not been actively updated since 2021 and requires an older GNU/OpenMPI software stack. Therefore, a separate GNU 8.2 and OpenMPI 4.0.1 environment was built for this system, along with all required supporting libraries.

G) Because the GSI/WRF executables were built with the custom GNU 8.2/OpenMPI 4.0.1 stack, they should be executed using OpenMPI mpirun from this environment, not direct srun.

H) The newly built/installed compilers, libraries, models, and environments are available at:

/data/common/shak.karim/SWRC_Forecast_System/GNU8.2_compilers_installed_libs_Shak/

The main environment script is: 
/data/common/shak.karim/SWRC_Forecast_System/GNU8.2_compilers_installed_libs_Shak/envs/gnu820_openmpi401_env.sh


STEPS TO RUN THE SWRC 1-km FORECAST SYSTEM:

1) Cronjob is run for the full SWRC 1-km system as well as operational RAP13km products. The cron file is located in:

/data/common/shak.karim/SWRC_Forecast_System/1km_System/1km.cron

2) The main script used to execute the forecast system is Schedule_Preprocessing.sh, located in:

/data/common/shak.karim/SWRC_Forecast_System/1km_System/PreprocessingLibs/

This script controls the main workflow and calls the required download, preprocessing, analysis, and forecast scripts.

3) The first step is Download.py, located in the same PreprocessingLibs directory. This script downloads PHSnABI fused satellite data from the University of Wisconsin server and RAP13km data and stores them in:

/data/common/shak.karim/SWRC_Forecast_System/1km_System/Data

4) The second step is Run_Preprocessing.sh, located in:

/data/common/shak.karim/SWRC_Forecast_System/1km_System/PreprocessingLibs/

This script creates the WRF input and boundary-condition files for the analysis cycle.

5) The third step is Run_PHSnABI.sh, located in:

/data/common/shak.karim/SWRC_Forecast_System/1km_System/ForecastLibs/

This script performs PHSnABI quality control, creates prepbufr files, runs GSI data assimilation, and then runs WRF for the analysis cycle.

- GSI is executed through Run_GSI.sh, located in:

/data/common/shak.karim/SWRC_Forecast_System/1km_System/ForecastLibs/

***Note: On the new cluster, GSI should be launched with mpirun. The current GSI executable is built with OpenMPI. Direct srun caused PMI/PMIx and MPI launcher problems. For stable operation, use 2 nodes with 128 MPI tasks per node [256 tasks total]. Avoid using 1 node with 256 MPI tasks for GSI, because this can cause OpenMPI TCP binding errors.***

- After GSI completes, WRF is executed for the analysis cycle through Run_WRF_With_DFI.sh, located in:

/data/common/shak.karim/SWRC_Forecast_System/1km_System/ForecastLibs/

- Analysis-cycle products are stored in:

/data/common/shak.karim/SWRC_Forecast_System/1km_System/Analysis_Product/


6) The main forecast-cycle script is Run_Preprocessing.sh, which is called at the end of Run_PHSnABI.sh and is located in:

/data/common/shak.karim/SWRC_Forecast_System/1km_System/Forecast_Product/Scripts/

This script uses the analysis-cycle output as the initial condition and RAP13km data for boundary conditions, then runs WRF to produce the final forecast product.

Note: Forecast cycle begins only for even UTC hours.

Examples:
Analysis startdate 2026060312 → +3 = 2026060315 → odd → forecast does not start
Analysis startdate 2026060313 → +3 = 2026060316 → even → forecast starts
Analysis startdate 2026060315 → +3 = 2026060318 → even → forecast starts


7) The final forecast products are stored in:

/data/common/shak.karim/SWRC_Forecast_System/1km_System/Forecast_Product/Forecast/


POSTPROCESSING:

The system produces several analysis and forecast variables, including surface, precipitation, instability, storm, snow, and upper-air products. The main plotted variables currently include:

- Hourly precipitation
- Accumulated precipitation
- Surface simulated reflectivity / dbZ
- Significant Tornado Parameter (STP)
- Most Unstable CAPE (MUCAPE)
- Lifted Index (LI)
- Updraft-related fields
- Snow depth
- Surface and upper-level wind products
- Temperature, relative humidity, and wind fields at 850 hPa, 700 hPa, and 500 hPa

I) Analysis-cycle plots are stored in: /mnt/home/shak.karim/public_html/SWRC_1km_Ana

II) Forecast-cycle plots are stored in: /mnt/home/shak.karim/public_html/SWRC_1km_fcst

III) NOAA operational RAP13km plots are stored in: /mnt/home/shak.karim/public_html/RAP_13km_1km


WEBSITE ADDRESS:

I) Final forecast: https://cas.hamptonu.edu/~shak.karim/SWRC_1km_fcst/

II) Analysis: https://cas.hamptonu.edu/~shak.karim/SWRC_1km_Ana/

III) NOAA RAP13km: https://cas.hamptonu.edu/~shak.karim/RAP_13km_1km/

IV) Current Forecast: https://cas.hamptonu.edu/facilities/severe-weather-research-center/forecast/


NEW CLUSTER NOTES:

A) Always make sure to source the custom GNU 8.2/OpenMPI 4.0.1 environment before running scripts.

B) Do not use the cluster default GNU Fortran/GCC 11.5.0 and Pirate OpenMPI 4.1.1 environment for this forecasting system.

C) Use mpirun instead of direct srun for GNU 8.2/OpenMPI-built GSI and WRF executables.

D) For GSI, use 128 MPI tasks per node with 2 nodes [256 tasks total] for stable operation. Do not use all available MPI tasks on a single node. In testing, GSI crashed immediately when using all 256 MPI tasks on one node.

F) Analysis SLURM logs are stored in: /data/common/shak.karim/SWRC_Forecast_System/1km_System/Slurm_logs/Analysis

G) Forecast SLURM logs are stored in: /data/common/shak.karim/SWRC_Forecast_System/1km_System/Slurm_logs/Forecast

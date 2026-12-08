#!/bin/bash

export BASE=/data/common/hing.ong/GNU8.2_compilers_installed_libs_Shak

# GNU 8.2.0 compiler
export GCC_HOME=$BASE/compilers/gcc-8.2.0
export PATH=$GCC_HOME/bin:$PATH
export LD_LIBRARY_PATH=$GCC_HOME/lib64:$GCC_HOME/lib:$LD_LIBRARY_PATH

# OpenMPI 4.0.1 built with GNU 8.2.0
export MPI_HOME=$BASE/compilers/openmpi-4.0.1-gcc820
export PATH=$MPI_HOME/bin:$PATH
export LD_LIBRARY_PATH=$MPI_HOME/lib:$LD_LIBRARY_PATH

# Slurm
export SLURM_HOME=/opt/scyld/slurm
export PATH=$SLURM_HOME/bin:$SLURM_HOME/sbin:$PATH

# ============================================================
# Core library/tool locations
# ============================================================
export M4=$BASE/libs/m4
export ZLIB=$BASE/libs/zlib
export LIBPNG=$BASE/libs/libpng
export JASPER=$BASE/libs/jasper
export HDF5=$BASE/libs/hdf5
export NETCDF=$BASE/libs/netcdf
export NETCDFF=$NETCDF

# Jasper/libpng/zlib aliases expected by WPS/UPP/NCEPlibs-style scripts
export JASPERLIB=$JASPER/lib
export JASPERINC=$JASPER/include
export LAPACK=$BASE/libs/lapack
export BLAS=$BASE/libs/lapack
export LAPACKLIB=$LAPACK/lib
export BLASLIB=$BLAS/lib
export LAPACKINC=$LAPACK/include

# ============================================================
# WRF / WPS / WRFDA model locations
# ============================================================
export WRF_DIR=$BASE/models/WRFV4.2
export WPS_HOME=$BASE/models/WPSV4.1
export WRFDA_HOME=$BASE/models/WRFDAv4.2

# ============================================================
# Python / Conda
# ============================================================
export PYTHON_HOME=$BASE/libs/python/miniforge3
export PYTHON_ROOT=$PYTHON_HOME

# ============================================================
# NCEPlibs for UPP
# ============================================================
export NCEPLIBS_DIR=$BASE/libs/nceplibs
export NCEPLIBS_LIB=$NCEPLIBS_DIR/lib
export NCEPLIBS_INC=$NCEPLIBS_DIR/include

# UPP 4.1
export UPP_HOME=$BASE/models/UPPV4.1
export POSTEXEC=$UPP_HOME/exec
export PATH=$POSTEXEC:$PATH

# ============================================================
# comGSI v3.7 / EnKF v1.3
# ============================================================
export COMGSI_HOME=$BASE/models/comGSIv3.7_EnKFv1.3
export GSI_HOME=$COMGSI_HOME
export GSI_EXEC=$COMGSI_HOME/exec
export GSI_FIX=$COMGSI_HOME/fix
export PATH=$GSI_EXEC:$PATH

# ============================================================
# GSI static/runtime files
# ============================================================
export GSI_STATIC=$BASE/GSI_Static
export CRTM_COEFFS=$GSI_STATIC/crtm_coeffs_2.3.0
# ============================================================
# Compiler settings
# ============================================================
export CC=gcc
export CXX=g++
export FC=gfortran
export F77=gfortran

# MPI compiler wrappers
export MPICC=mpicc
export MPICXX=mpicxx
export MPIFC=mpifort
export MPIF90=mpifort
export MPIF77=mpifort

# ============================================================
# Library/bin paths
# Order: compiled stack first, Python included for forecast scripts
# ============================================================
export PATH=$M4/bin:$ZLIB/bin:$LIBPNG/bin:$JASPER/bin:$HDF5/bin:$NETCDF/bin:$PYTHON_HOME/bin:$PATH
export LD_LIBRARY_PATH=$ZLIB/lib:$LIBPNG/lib:$JASPER/lib:$HDF5/lib:$NETCDF/lib:$LAPACK/lib:$NCEPLIBS_LIB:$LD_LIBRARY_PATH

# ============================================================
# Include/link flags
# ============================================================
export CPPFLAGS="-I$ZLIB/include -I$LIBPNG/include -I$JASPER/include -I$HDF5/include -I$NETCDF/include -I$NCEPLIBS_INC"
export LDFLAGS="-L$ZLIB/lib -L$LIBPNG/lib -L$JASPER/lib -L$HDF5/lib -L$NETCDF/lib -L$LAPACK/lib -L$NCEPLIBS_LIB"

# WRF/WPS/WRFDA helper variables
export WRFIO_NCD_LARGE_FILE_SUPPORT=1
export NETCDF_classic=1

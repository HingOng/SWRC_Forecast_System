#!/usr/bin/env bash
source $SWRCFS/Static_env.sh

# Define the base directory and the "current" directory
BASE_DIR="$SWRCFSP/SWRC_1km_fcst"
CURRENT_DIR="$BASE_DIR/Current"

# Ensure the current directory exists
mkdir -p $CURRENT_DIR

# Find the latest forecast folder based on the YYYYMMDDHH format
LATEST_FORECAST_DIR=$(ls -d $BASE_DIR/[0-9]* | sort -n | tail -1)

# If I want to show second-to-last
# LATEST_FORECAST_DIR=$(ls -d $BASE_DIR/[0-9]* | sort -n | tail -2 | head -1)

# Check if the latest forecast directory is valid
if [ -z "$LATEST_FORECAST_DIR" ]; then
    echo "Error: No forecast directories found in $BASE_DIR."
    exit 1
fi

# Remove old contents from the "current" directory
rm -rf $CURRENT_DIR/*
echo "Old contents of 'current' directory removed."

# Copy only the images from the latest forecast directory to the current directory
cp $LATEST_FORECAST_DIR/*.{png,jpg,jpeg,gif} $CURRENT_DIR/ 2>/dev/null
cd $CURRENT_DIR
#rm upper_current.png
#ln -s Upper_*_0.png ./upper_current.png

# Copy the latest forecast files to the "current" directory
#cp -r $LATEST_FORECAST_DIR/* $CURRENT_DIR/
#echo "Latest forecast ($LATEST_FORECAST_DIR) copied to 'current'."

# Optional: Add a timestamp to the "current" directory
echo "Forecast generated from directory: $LATEST_FORECAST_DIR" > $CURRENT_DIR/timestamp.txt
echo "Timestamp file added to 'current'."

# Generate HTML
$SWRCFS/1km_System/ForecastLibs/Postprocessing/GenerateHTML_current.py
# Script complete
echo "The 'current' directory has been updated to reflect the latest forecast."


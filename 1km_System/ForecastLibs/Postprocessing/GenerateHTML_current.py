#!/usr/bin/env python

import os
import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

# Define paths
SWRCFSP = os.getenv('SWRCFSP')
current_dir = SWRCFSP+"/SWRC_1km_fcst/Current"
html_file = os.path.join(current_dir, "index.html")

def eastern_valid_label(utc_stamp):
    """Format YYYYMMDDHH UTC in Eastern time, including the DST-aware UTC offset."""
    utc_time = datetime.strptime(utc_stamp, '%Y%m%d%H').replace(tzinfo=timezone.utc)
    local_time = utc_time.astimezone(ZoneInfo('America/New_York'))
    offset_hours = int(local_time.utcoffset().total_seconds() / 3600)
    return local_time.strftime('%Y-%m-%d %I:%M %p %Z') + f' (UTC {offset_hours:+d})'


# HTML headers and styling
header1 = """<!DOCTYPE html>
<html>
<head>
<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
<style>
* {box-sizing: border-box}
.mySlides1, .mySlides2 {display: none}
img {vertical-align: middle;}

/* Slideshow container */
.slideshow-container {
  max-width: 1000px;
  position: relative;
  margin: auto;
}

/* Next & previous buttons */
.prev, .next {
  cursor: pointer;
  position: absolute;
  top: 50%;
  width: auto;
  padding: 16px;
  margin-top: -22px;
  color: black;
  font-weight: bold;
  font-size: 18px;
  transition: 0.6s ease;
  border-radius: 0 3px 3px 0;
  user-select: none;
}

/* Position the \"next button\" to the right */
.next {
  right: 0;
  border-radius: 3px 0 0 3px;
}

/* On hover, add a grey background color */
.prev:hover, .next:hover {
  background-color: #f1f1f1;
  color: black;
}
/* Caption text */
.text {
  color: #ff0000;
  font-size: 16px;
  padding: 8px 12px;
  position: absolute;
  bottom: -32px;
  width: 100%;
  text-align: center;
}
/* Number text (1/3 etc) */
.numbertext {
  color: #ff0000;
  font-size: 16px;
  padding: 8px 12px;
  position: absolute;
  top: -32px; /* Move text slightly upward */
}
</style>
</head>
<body>

<h2>Precipitation and Convection Variables</h2>
<div class=\"slideshow-container\">
"""

header2 = """  <a class=\"prev\" onclick=\"plusSlides(-1, 0)\">&#10094;</a>
  <a class=\"next\" onclick=\"plusSlides(1, 0)\">&#10095;</a>
</div>

<h2>Temperature, Humidity, & Wind</h2>
<div class=\"slideshow-container\">
"""

header3 = """  <a class=\"prev\" onclick=\"plusSlides(-1, 1)\">&#10094;</a>
  <a class=\"next\" onclick=\"plusSlides(1, 1)\">&#10095;</a>
</div>

<script>
var slideIndex = [1,1];
var slideId = [\"mySlides1\", \"mySlides2\"]
showSlides(1, 0);
showSlides(1, 1);

function plusSlides(n, no) {
  showSlides(slideIndex[no] += n, no);
}

function showSlides(n, no) {
  var i;
  var x = document.getElementsByClassName(slideId[no]);
  if (n > x.length) {slideIndex[no] = 1}
  if (n < 1) {slideIndex[no] = x.length}
  for (i = 0; i < x.length; i++) {
     x[i].style.display = \"none\";
  }
  x[slideIndex[no]-1].style.display = \"block\";
}
</script>
</body>
</html>
"""

chunk_1 = """  <div class=\"mySlides1\">
    <img src=\"{}\" style=\"width:100%\">
    <div class=\"text\">Lead Time (Hours): {} / 12</div>
    <div class=\"numbertext\">Valid: {}</div>
  </div>
"""

chunk_2 = """  <div class=\"mySlides2\">
    <img src=\"{}\" style=\"width:100%\">
    <div class=\"text\">Lead Time (Hours): {} / 12</div>
    <div class=\"numbertext\">Valid: {}</div>
  </div>
"""

def parse_lead_time(filename):
    """Extract lead time from filename using the pattern '_X.png'."""
    match = re.search(r'_(\d+)\.png$', filename)
    return int(match.group(1)) if match else None

def get_init_time():
    """Extract initialization time from any file in the current directory."""
    for filename in os.listdir(current_dir):
        match = re.match(r"Surface_(\d{10})_", filename)
        if match:
            return match.group(1)  # Return the matched init_time
    raise ValueError("Initialization time not found in filenames.")

def get_valid_time(lead_time, init_time):
    """Calculate valid time using ndate.exe."""
    command = "ndate.exe {} {}".format(lead_time, init_time)
    return os.popen(command).read().strip()

# Determine initialization time dynamically
init_time = get_init_time()

# Start writing the HTML
with open(html_file, 'w') as flag_save:
    flag_save.write(header1)

    # Add Surface Variable Images
    surface_images = [f for f in os.listdir(current_dir) if f.startswith("Surface_") and f.endswith(".png")]
    surface_images.sort(key=parse_lead_time)  # Sort by lead time

    for image_name in surface_images:
        lead_time = parse_lead_time(image_name)
        if lead_time is not None:
            valid_time = get_valid_time(lead_time, init_time)
            flag_save.write(chunk_1.format(image_name, lead_time, eastern_valid_label(valid_time)))

    flag_save.write(header2)

    # Add Upper Level Images
    upper_images = [f for f in os.listdir(current_dir) if f.startswith("Upper_") and f.endswith(".png")]
    upper_images.sort(key=parse_lead_time)  # Sort by lead time

    for image_name in upper_images:
        lead_time = parse_lead_time(image_name)
        if lead_time is not None:
            valid_time = get_valid_time(lead_time, init_time)
            flag_save.write(chunk_2.format(image_name, lead_time, eastern_valid_label(valid_time)))

    flag_save.write(header3)

print("HTML file generated at: {}".format(html_file))


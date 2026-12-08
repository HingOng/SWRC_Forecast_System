#!/usr/bin/env python

import os
import warnings
import argparse

SWRCFSW = os.getenv('SWRCFSW')
SWRCFSP = os.getenv('SWRCFSP')
warnings.simplefilter('ignore')
parser=argparse.ArgumentParser(description="Plot Precipitation")
parser.add_argument('a1',metavar='|Init Date|',type=str,help='Init Date\n')
args=parser.parse_args()
init_date=args.a1

header1="""<!DOCTYPE html>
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
  font-size: 15px;
  padding: 8px 12px;
  position: absolute;
  bottom: 8px;
  width: 100%;
  text-align: center;
}
/* Number text (1/3 etc) */
.numbertext {
  color: #ff0000;
  font-size: 25px;
  padding: 8px 12px;
  position: absolute;
  top: 0;
}
</style>
</head>
<body>

<h2>Surface Variables</h2>
"""

header2="""</div>

<h2>Upper Levels</h2>
"""

header3="""</div>

</body>
</html>
"""

chunck_1="<img src=\""+SWRCFSW+"/SWRC_1km_Ana/%s/Surface_%s_%s.png\" style=\"width:100%s\">"

chunck_2="<img src=\""+SWRCFSW+"/SWRC_1km_Ana/%s/Upper_%s_%s.png\" style=\"width:100%s\">"

flag_save=open(SWRCFSP+"/SWRC_1km_Ana/"+init_date+"/index.html",'w')
flag_save.write(header1)
valid_date=os.popen('ndate.exe +3 '+init_date).read().split('\n')[0]
a=chunck_1 % (init_date,init_date,valid_date,"%")
flag_save.write(a)
flag_save.write(header2)
b=chunck_2 % (init_date,init_date,valid_date,"%")
flag_save.write(b)
flag_save.write(header3)
flag_save.close()


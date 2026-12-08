#!/usr/bin/env python

import os
import warnings
import argparse

SWRCFSP = os.getenv('SWRCFSP')
SWRCFSW = os.getenv('SWRCFSW')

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
  bottom: 10px;
  width: 100%;
  text-align: center;
}
/* Number text (1/3 etc) */
.numbertext {
  color: #ff0000;
  font-size: 18px;
  padding: 8px 12px;
  position: absolute;
  top: -7px; /* Move text slightly upward */
}
</style>
</head>
<body>

<h2>Surface Variables</h2>
<div class=\"slideshow-container\">
"""

header2="""  <a class=\"prev\" onclick=\"plusSlides(-1, 0)\">&#10094;</a>
  <a class=\"next\" onclick=\"plusSlides(1, 0)\">&#10095;</a>
</div>

<h2>Upper Levels</h2>
<div class=\"slideshow-container\">
"""

header3="""  <a class=\"prev\" onclick=\"plusSlides(-1, 1)\">&#10094;</a>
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

chunck_1=f"""  <div class=\"mySlides1\">
    <img src=\"{SWRCFSW}/SWRC_1km_fcst/%s/Surface_%s_%s.png\" style=\"width:100%s\">
    <div class=\"text\">Lead Time (Hours) : %s / 12</div>
    <div class=\"numbertext\">Valid %s UTC</div>
  </div>
"""

chunck_2=f"""  <div class=\"mySlides2\">
    <img src=\"{SWRCFSW}/SWRC_1km_fcst/%s/Upper_%s_%s.png\" style=\"width:100%s\">
    <div class=\"text\">Lead Time (Hours) : %s / 12</div>
    <div class=\"numbertext\">Valid %s UTC</div>
  </div>
"""

flag_save=open(SWRCFSP+"/SWRC_1km_fcst/"+init_date+"/index.html",'w')
flag_save.write(header1)
for i in range(13):
    valid_date=os.popen('ndate.exe '+str(i)+' '+init_date).read().split('\n')[0]
    a=chunck_1 % (init_date,init_date,str(i),"%",str(i),valid_date)
    flag_save.write(a)

flag_save.write(header2)
for i in range(13):
    valid_date=os.popen('ndate.exe '+str(i)+' '+init_date).read().split('\n')[0]
    a=chunck_2 % (init_date,init_date,str(i),"%",str(i),valid_date)
    flag_save.write(a)
flag_save.write(header3)
flag_save.close()


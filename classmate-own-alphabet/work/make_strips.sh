#!/bin/sh
# Rebuild the straightened line strips used in the report (run from the folder root).
# lines.py tracks lines automatically (good for H1, L01-L08, H2); L09-L13 were redone with manual waypoints.
P=/opt/homebrew/bin/python3.11
$P work/lines.py
$P work/strip_wp.py L09 300,1885 1900,1890 2300,1930 2600,1945 4000,1955
$P work/strip_wp.py L10 300,1995 1500,2000 2300,2005
$P work/strip_wp.py L11 2100,2085 3350,2095
$P work/strip_wp.py L12 350,2475 3800,2455
$P work/strip_wp.py L13 350,2640 3300,2600
rm -f results/lines/L14.png

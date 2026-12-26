#!/bin/bash
# look_hair.sh "views" out width: clay of the hair only (no textures), quick
cd /e/PogoCat/Source_Art/Dahoom; nice -n 10 py -3.12 dah_hair.py && nice -n 10 py -3.12 view_clay.py "$1" $2 ${3:-1500}

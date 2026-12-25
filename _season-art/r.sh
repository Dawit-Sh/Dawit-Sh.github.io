#!/bin/sh
# Renders some of a holiday's art and puts it on one picture to look at (light and dark):
#   sh _season-art/r.sh christmas "sleigh deer" [columns] [width]
# Q=1 renders fast and rough; K=3 shows every third frame (K=1 all). Raw frames go to $SEASON_OUT/<holiday>, the picture to
# $SEASON_OUT/look-<holiday>.png. At most two renders run at once, the others wait for their turn.
export SEASON_OUT=${SEASON_OUT:-"$(pwd -W)/_season-art/_out"}
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
S=$1; N=$2; C=${3:-3}; W=${4:-600}
mkdir -p "$SEASON_OUT/$S"
for n in $N; do rm -f "$SEASON_OUT/$S/$n".png "$SEASON_OUT/$S/$n".[0-9][0-9][0-9].png; done
turn=""; while [ -z "$turn" ]; do for i in 1 2; do if mkdir "$SEASON_OUT/turn$i" 2>/dev/null; then turn="$SEASON_OUT/turn$i"; break; fi; done
  [ -z "$turn" ] && { find "$SEASON_OUT" -maxdepth 1 -name 'turn?' -mmin +12 -exec rmdir {} \; 2>/dev/null; sleep 2; }; done
trap 'rmdir "$turn" 2>/dev/null' EXIT INT TERM
SEASON_QUICK=${Q:-0} "$B" -b --factory-startup -P _season-art/$S.py -- $N 2>&1 | grep -E "Error|Traceback|line [0-9]" | grep -v HIP
rmdir "$turn"; trap - EXIT
F=""; for n in $N; do F="$F $(ls "$SEASON_OUT/$S/$n".png "$SEASON_OUT/$S/$n".[0-9][0-9][0-9].png 2>/dev/null | awk -v k=${K:-4} 'NR%k==1||k==1')"; done
python _season-art/look.py "$SEASON_OUT/look-$S.png" $C $W $F

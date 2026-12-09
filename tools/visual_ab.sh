#!/bin/bash
# Visual A/B of two runtime builds on the Steam Machine test kit (SD card mk8-online/tests: run_race.sh, p1_moon.txt).
#   visual_ab.sh NAME BUILD_A BUILD_B ["ENV=1 ..." for B]
# Runs A, B, then A again (the noise floor), Berlin 8P split60 by default, captures every SHOT_STEP frames between
# SHOT_FIRST and SHOT_LAST, then compares with tools/compare_shots.py (copied next to this script). BUILD_* name
# folders under data/builds/ (…/host-optimized). Start it with systemd-run --user; only when the machine is free.
set -u
K=/run/media/deck/2d7b0d78-5b08-4e5e-92c6-5848a97fffbb/mk8-online
T=$K/tests; D=$K/data/builds
name=$1; a=$2; b=$3; envb=${4:-}
export MK8_GAMEID=11308311954512150528 NO_VK_PROF=1
P1="$(cat ${P1F:-$T/p1_moon.txt})"; MODE=${MODE:-mp8}
first=${SHOT_FIRST:-4000}; last=${SHOT_LAST:-14000}; step=${SHOT_STEP:-1000}
run() {  # label build extra-env
  local N=$D/$2/host-optimized
  $T/run_race.sh "$1" $MODE $last -- LARECOMP_WINDOW_SHOT=$first:$last:$step B=$N LARECOMP_GAME_LIB=$N/mk8dgame.so \
    MK8_EIGHT_PLAYERS=1 "$P1" "INI:fullscreen = 1" "INI:resolution = 1" "INI:split_screen_60fps = 1" $3
  sleep 20
}
run $name-a1 $a ""
run $name-b $b "$envb"
run $name-a2 $a ""
python3 -I $T/compare_shots.py $T/$name-a1 $T/$name-b --floor $T/$name-a2 --out $T/$name-cmp | tee $T/$name-cmp.txt
echo SERIES-DONE

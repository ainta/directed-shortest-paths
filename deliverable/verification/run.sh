#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B check.py --trials 20000 --seed 123820
python3 -B calendar_check.py
python3 -B classes_check.py --trials 10000 --seed 179283
python3 -B adaptive_check.py --trials 5000 --seed 126150
python3 -B figure_check.py
python3 -B packing_check.py

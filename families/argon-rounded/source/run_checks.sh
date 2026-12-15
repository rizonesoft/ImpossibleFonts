#!/bin/sh
# usage: run_checks.sh BUILD_DIR METRICS_DIR
B=$1; M=$2; C=$(dirname $0)/check_metrics.py
python3 $C $B/argon-rounded/metric-check-1.000.txt $B/argon-rounded/ttf/ArgonRounded-Bold.ttf=$M/ARLRDBD.json $B/argon-rounded/ttf/ArgonRounded-Regular.ttf=$M/ARLRDBD.json:v $B/argon-rounded/ttf/ArgonRounded-Medium.ttf=$M/ARLRDBD.json:v $B/argon-rounded/ttf/ArgonRounded-SemiBold.ttf=$M/ARLRDBD.json:v
python3 $C $B/iridium/metric-check-1.000.txt $B/iridium/ttf/Iridium-Regular.ttf=$M/IMPACT.json
python3 $C $B/francium/metric-check-1.000.txt $B/francium/ttf/Francium-Medium.ttf=$M/FRAMD.json $B/francium/ttf/Francium-MediumItalic.ttf=$M/FRAMDIT.json $B/francium/ttf/Francium-Demi.ttf=$M/FRADM.json $B/francium/ttf/Francium-DemiItalic.ttf=$M/FRADMIT.json $B/francium/ttf/Francium-Heavy.ttf=$M/FRAHV.json $B/francium/ttf/Francium-HeavyItalic.ttf=$M/FRAHVIT.json $B/francium/ttf/Francium-MediumCond.ttf=$M/FRAMDCN.json $B/francium/ttf/Francium-DemiCond.ttf=$M/FRADMCN.json
A=""; for s in Light SemiLight Regular SemiBold Bold LightSemiCondensed SemiLightSemiCondensed SemiCondensed SemiBoldSemiCondensed BoldSemiCondensed LightCondensed SemiLightCondensed Condensed SemiBoldCondensed BoldCondensed; do A="$A $B/barium/ttf/Barium-$s.ttf=$M/BAHN-$s.json"; done
python3 $C $B/barium/metric-check-1.000.txt $A

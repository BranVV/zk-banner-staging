#!/bin/bash
# fit.sh LANG FONT LEAD -> 3 паса, печата страниците
L=$1; F=$2; D=$3; S="_${F}_${D}"
export TRACK2=${TRACK2:-} EXTRA_PDF=3,7,11,15,17,19,21,26,33,38,40,45 LANG_BOOK=$L SUF=$S
rm -f out/notes_$L$S.json
for i in 1 2 3; do python3 build4l.py $F $D 2>&1 | tail -n1; done | tail -n1 | sed "s/^/$L $F $D: /"

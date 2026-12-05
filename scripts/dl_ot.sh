#!/bin/bash
# download OT commentaries from helloao
cd /home/claude/rhw/src/helloao
mkdir -p ot
CC="GEN:50 EXO:40 LEV:27 NUM:36 DEU:34 JOS:24 JDG:21 RUT:4 1SA:31 2SA:24 1KI:22 2KI:25 1CH:29 2CH:36 EZR:10 NEH:13 EST:10 JOB:42 PSA:150 PRO:31 ECC:12 SNG:8 ISA:66 JER:52 LAM:5 EZK:48 DAN:12 HOS:14 JOL:3 AMO:9 OBA:1 JON:4 MIC:7 NAM:3 HAB:3 ZEP:3 HAG:2 ZEC:14 MAL:4"
for id in matthew-henry jamieson-fausset-brown adam-clarke john-gill scofield keil-delitzsch tsk; do
 for bc in $CC; do b=${bc%%:*}; n=${bc##*:}; mkdir -p ot/$id/$b
  for c in $(seq 1 $n); do echo "https://bible.helloao.org/api/c/$id/$b/$c.json ot/$id/$b/$c.json"; done
 done
done | xargs -P 12 -n 2 sh -c '[ -s "$1" ] || curl -sf -o "$1" "$0" || rm -f "$1"'
echo DONE

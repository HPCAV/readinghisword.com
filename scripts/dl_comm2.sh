#!/bin/bash
# Dec 5, 2026: Calvin (john-calvin), Rieger (rieger), Kanttekeningen Statenvertaling (dutkant) from the Free Use Bible API
cd /home/claude/rhw/src/helloao
OT="GEN:50 EXO:40 LEV:27 NUM:36 DEU:34 JOS:24 JDG:21 RUT:4 1SA:31 2SA:24 1KI:22 2KI:25 1CH:29 2CH:36 EZR:10 NEH:13 EST:10 JOB:42 PSA:150 PRO:31 ECC:12 SNG:8 ISA:66 JER:52 LAM:5 EZK:48 DAN:12 HOS:14 JOL:3 AMO:9 OBA:1 JON:4 MIC:7 NAM:3 HAB:3 ZEP:3 HAG:2 ZEC:14 MAL:4"
NT="MAT:28 MRK:16 LUK:24 JHN:21 ACT:28 ROM:16 1CO:16 2CO:13 GAL:6 EPH:6 PHP:4 COL:4 1TH:5 2TH:3 1TI:6 2TI:4 TIT:3 PHM:1 HEB:13 JAS:5 1PE:5 2PE:3 1JN:5 2JN:1 3JN:1 JUD:1 REV:22"
for id in ${IDS:-john-calvin rieger dutkant}; do
 for t in ot nt; do L=$OT; [ $t = nt ] && L=$NT
  for bc in $L; do b=${bc%%:*}; n=${bc##*:}; mkdir -p $t/$id/$b
   for c in $(seq 1 $n); do echo "https://bible.helloao.org/api/c/$id/$b/$c.json $t/$id/$b/$c.json"; done
  done
 done
done | xargs -P 12 -n 2 sh -c '[ -s "$1" ] || curl -sf -o "$1" "$0" || rm -f "$1"'
echo DONE

cd /private/tmp/claude-501/s/845569979731/scratchpad/z340
while pgrep -f "z340scan.py shuf0.num shuf0_scan_11x26" >/dev/null; do sleep 10; done
export MINH=3 ITERS=100000 RESTARTS=1
/opt/homebrew/bin/python3.11 z340scan.py ctl_z340w17.num ctl_scan_w17.tsv 16 17 7 > ctl_scan_w17.out 2>&1
/opt/homebrew/bin/python3.11 z340scan.py real.num real_scan_w17.tsv 16 17 7 > real_scan_w17.out 2>&1
/opt/homebrew/bin/python3.11 z340scan.py shuf0.num shuf0_scan_w17.tsv 16 17 7 > shuf0_scan_w17.out 2>&1

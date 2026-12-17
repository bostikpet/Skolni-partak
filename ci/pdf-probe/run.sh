set -euo pipefail
test "$(adb shell getprop ro.kernel.qemu | tr -d '\r')" = 1
test "$(adb shell getprop ro.build.version.sdk | tr -d '\r')" = 35
tmp=$(adb shell mktemp -d /data/local/tmp/probe.XXXXXX | tr -d '\r')
adb push probe.jar *.pdf [0-9]*.tsv "$tmp/"
adb shell chmod 444 "$tmp/probe.jar"
adb shell "CLASSPATH=$tmp/probe.jar app_process /system/bin cz.skolnipartak.prototyp.Probe $tmp/*.pdf" | tee probe.log
grep -q PROBE_DONE probe.log
test "$(grep -c ^PAGE probe.log)" = 9

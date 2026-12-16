set -euo pipefail
test "$(adb shell getprop ro.kernel.qemu | tr -d '\r')" = 1
test "$(adb shell getprop ro.build.version.sdk | tr -d '\r')" = 35
sdk="$ANDROID_HOME/platforms/android-35/android.jar"
mkdir -p week-check
javac -encoding UTF-8 -source 8 -target 8 -cp "$sdk" -d week-check School.java Weekly.java .navigation-source/weekly/WeeklyTest.java
"$ANDROID_HOME/build-tools/35.0.0/d8" --lib "$sdk" --min-api 35 --output week-check.jar $(find week-check -name '*.class')
tmp=$(adb shell mktemp -d /data/local/tmp/week.XXXXXX | tr -d '\r')
adb push week-check.jar "$tmp/check.jar"
adb shell chmod 444 "$tmp/check.jar"
adb shell "CLASSPATH=$tmp/check.jar app_process /system/bin cz.skolnipartak.prototyp.WeeklyTest $tmp" | tee week-check.log
grep -q 'PASS automatic archive' week-check.log
python3 -u test-school.py

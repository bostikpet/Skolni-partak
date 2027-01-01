#!/usr/bin/env bash
# Run only from a reviewed checkout without signing credentials.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
book=$(realpath "${1:?Pass the reference textbook ZIP}")
sdk=$(realpath "${2:-${ANDROID_HOME:-/nonexistent}/platforms/android-35/android.jar}")
json=$(realpath "${3:?Pass the Android JSON test JAR}")
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
workflow=.github/workflows/skolni-parallel.yml
if [[ -d .github/legacy ]]; then workflow=.github/legacy/skolni-parallel.yml; fi
echo "8c38d1792114d814b6f51e20774ada2cdda0050d96e3203e77fb1cd5301d7f86  $workflow" | sha256sum -c -
unpack() {
    grep -Fxq "          ref: $1" "$workflow"
    mkdir -p "$work/$2"
    git archive "$1" | tar -x -C "$work/$2"
}
unpack 66726f62e954dd52079caf07b329b8fcd97eec8d .
unpack fe89b1226ed57a0d7040df05cdbdb0410cf2336a .v081-source
unpack 24dd9be5cbe1cdf7b053665a9325ad3ea6dc7f08 .v0861-source
ln -s "$root" "$work/.navigation-source"
cd "$work"
unset PYTHONOPTIMIZE
python3 .navigation-source/student/extract.py
# Substitute only the download. Keep the official archive and content checks.
zip=Skolni-partak-ucebnice-mekkysi-v3.zip
cp "$book" "$zip"
download='gh release download stable-v0861-49641881162-1 --repo "$GITHUB_REPOSITORY" --pattern '
test "$(grep -c '^gh release download ' base.sh)" = 1
grep -Fxq "$download$zip" base.sh
sed '/^gh release download /d' base.sh > offline.sh
if ! command -v javac >/dev/null; then
    javac() { java -m jdk.compiler/com.sun.tools.javac.Main "$@"; }
    export -f javac
fi
bash offline.sh
for patch in {student,reader,media,plans,weekly}/patch ci/{polish,pdf,legacy,links}; do
    python3 ".navigation-source/$patch.py"
done
bash -n build-v086.sh
javac -encoding UTF-8 -d . School.java .navigation-source/plans/SchoolTest.java
java cz.skolnipartak.prototyp.SchoolTest
# Reference generated from main 6a483e2. Review any drift before updating.
sha256sum --check <<'HASHES'
65d86daad32a9b0580d4a34268cd0932b48461af4a0cb94a0a719bf1558c9d37  baseline-0882.sh
cb26a06bf7e5fcae5405c101676e576d7e2d5ec316c6b41ca725e0a882fda79f  School.java
dbeb0f99722e331fb79ebb5171a8516056a4477834fa526484318a004f1a381d  Weekly.java
eebfa0988e9709e7a25c97a4c8b593023e1545363efd1686c90fdcb4a533e832  WeekLinks.java
HASHES
echo "dfb7bae2f404cfe0b72b4d23944698cb716b7665171812a0a4d0f5926c0fac79  $json" | sha256sum -c -
# Use the actual build file list. Never execute the APK signing script.
python3 - <<'PY'
from pathlib import Path
s = Path("build-v086.sh").read_text()
for name, end in (("MainActivity","JAVA"), ("HistoryPilot","HISTORY")):
    filename = name + ".java"
    Path(filename).write_text(s.split(f"cat > {filename} <<'{end}'\n")[1].split(f"\n{end}\n")[0]+"\n")
# Run historical test bodies again, this time against the actual extracted classes.
for name, cls in (("ReviewSelfTest","SmartReview"), ("BookEmphasisSelfTest","BookEmphasis")):
    path = Path(name+".java")
    before, after = path.read_text().split("    static final class "+cls+" {")
    path.write_text("package cz.skolnipartak.prototyp;\n"+before+after.split("\n    }\n",1)[1])
# Freeze just the old methods needed for equivalence checks. The SHA-256
# above protects all offsets. Supply an in-memory preference/session adapter.
old = Path('baseline-0882.sh').read_text().split("cat > MainActivity.java <<'JAVA'\n")[1].splitlines(True)
ranges = [(656,657), (1131,1132), (1088,1097), (1345,1345), (1724,1724),
          (1350,1376), (1406,1406), (1429,1432), (1437,1437), (1443,1484),
          (1492,1520), (1530,1555), (1582,1588), (1598,1613), (1626,1699)]
methods = ''.join(''.join(old[start-1:end]) for start,end in ranges)
Path('Legacy0882.java').write_text(''.join(old[:13]) + '''
class Legacy0882 {
    JSONArray sSession;
    boolean sSessionValid = true;
    java.util.ArrayList<JSONObject> uActive;
    JSONObject original;
    JSONObject sRead(String subject) { return original; }
''' + methods.replace('    private ', '    ') + '}\n')
PY
read -ra sources <<< "$(sed -n 's/^javac .* -d classes //p' build-v086.sh)"
javac -encoding UTF-8 -source 8 -target 8 -Xlint:-options -cp "$sdk" -d classes "${sources[@]}"
javac -encoding UTF-8 -cp "classes:$sdk" -d classes ReviewSelfTest.java BookEmphasisSelfTest.java Legacy0882.java .navigation-source/app/tests/{ModulesTest,BaselineTest,PageTest,SchoolTestData,DiktatyTest,VocabularyScopeTest,PlanTopicsTest,VocabularyDataTest,AssessmentLinkTest,VideoPackTest}.java .navigation-source/weekly/WeeklyTest.java
for test in ReviewSelfTest BookEmphasisSelfTest ModulesTest BaselineTest PageTest SchoolTestData DiktatyTest VocabularyScopeTest PlanTopicsTest VocabularyDataTest AssessmentLinkTest VideoPackTest; do
    java -ea -cp "classes:$json:$sdk" "cz.skolnipartak.prototyp.$test"
done
java -ea -cp "classes:$json:$sdk" cz.skolnipartak.prototyp.WeeklyTest "$work"



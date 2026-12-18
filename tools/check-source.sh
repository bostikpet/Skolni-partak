#!/usr/bin/env bash
# Run only from a reviewed checkout without signing credentials.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
book=$(realpath "${1:?Pass the reference textbook ZIP}")
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
workflow=.github/workflows/skolni-parallel.yml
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
65d86daad32a9b0580d4a34268cd0932b48461af4a0cb94a0a719bf1558c9d37  build-v086.sh
90ca12e78105ae2b586c0ac347d7802ff6270e57deea3b41bf33582fc769a0e4  School.java
42fd2267470f1ea92a48605d3ce4aef6a583193ba84cfefe5ffe9f8c312b66aa  Weekly.java
c2e47ad8237f82b69227dee0407461f20b3bffc2be9769b761f17d1932f4f94f  WeekLinks.java
HASHES

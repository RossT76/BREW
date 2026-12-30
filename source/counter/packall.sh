# usage: packall.sh NEWDIR   (must not exist yet)
cd /tmp/c; T=$1; [ -e "$T" ] && { echo exists; exit 1; }; export DOTNET_ROLL_FORWARD=Major; WK="dotnet /tmp/wk/WolvenKit.CLI.dll"
mkdir -p $T/BREW_JapantownCafe $T/BREW_JapantownCafe_Items $T/BREW_JapantownCafe_Staff $T/packed
cp -r /tmp/b8/cafe/* $T/BREW_JapantownCafe/; cp -r /tmp/n/items/* $T/BREW_JapantownCafe_Items/
mkdir -p out/flesh_and_chrome/sectors; cp cafe.streamingsector.json out/flesh_and_chrome/sectors/
for p in "out BREW_JapantownCafe" "outs BREW_JapantownCafe_Staff" "out_items BREW_JapantownCafe_Items"; do set -- $p
 (cd $1; find . -name '*.json' -exec dirname {} \; | sort -u) | while read -r d; do mkdir -p $T/$2/$d; $WK convert deserialize $1/$d -o $T/$2/$d 2>&1 | grep -i -E "error|exception|   at " | head -5; done; done
for a in BREW_JapantownCafe BREW_JapantownCafe_Items BREW_JapantownCafe_Staff; do $WK pack $T/$a -o $T/packed 2>&1 | tail -1; done
ls -la $T/packed; find $T/BREW_JapantownCafe/brew/counter $T/BREW_JapantownCafe_Staff $T/BREW_JapantownCafe_Items/brew/items -maxdepth 4 -type f -printf '%s %P\n'

#!/bin/sh
# Packages the two games for macOS once ./setup.sh (or mod/build.sh) has built them: TMNT.app and TMNT Arcade.app in
# dist/ beside this folder, each with all it needs inside it, and the two zipped together (dist/TMNT-macOS.zip):
#   - the libraries it takes from outside macOS (the Simpsons' sound board and game, the Japanese set's, SDL 3 from
#     Homebrew) in Contents/Frameworks, found there by an rpath of @executable_path/../Frameworks in place of the
#     build's own folders;
#   - the game's assets (tmnt-port/assets: both games', made from your ROM sets) in Contents/Resources/assets, the first
#     place the game looks (ports/sdl/main.c, find_assets), so it needs no ROM set and no first run;
#   - signed ad hoc (codesign -s -), as macOS wants of every program on Apple silicon.
# The assets are your own ROM sets' pictures and sounds: the apps are for your own Macs, not to hand out.
set -e
here=$(cd "$(dirname "$0")" && pwd)
root=$(dirname "$here")
tmnt=$root/tmnt-port
bin=$tmnt/build/bin
dist=$root/dist

if [ "$(uname)" != Darwin ]; then
	echo "mod/package_mac.sh packages the macOS build: run it on a Mac, after ./setup.sh" >&2
	exit 1
fi
if [ ! -f "$tmnt/assets/data/layout.txt" ]; then
	echo "$tmnt/assets has no assets: ./setup.sh first" >&2
	exit 1
fi
for name in "TMNT" "TMNT Arcade"; do
	if [ ! -x "$bin/$name.app/Contents/MacOS/$name" ]; then
		echo "$bin/$name.app is not built: ./setup.sh (or mod/build.sh) first" >&2
		exit 1
	fi
done

# (a Mach-O file's libraries from outside the system, one a line: its own name, a dylib's first line, left out)
outside_libraries() {
	otool -L "$1" | tail -n +2 | awk '{print $1}' | grep -v -e '^/usr/lib/' -e '^/System/' | while read -r library; do
		[ "$(basename "$library")" = "$(basename "$1")" ] || echo "$library"
	done
}

# (where a library a file names is on this Mac: an @rpath one in the build's folder or the file's own rpaths)
library_path() {
	case $1 in
		@rpath/*)
			for folder in "$bin" $(otool -l "$2" | awk '/cmd LC_RPATH/ {getline; getline; print $2}'); do
				if [ -f "$folder/${1#@rpath/}" ]; then
					echo "$folder/${1#@rpath/}"
					return
				fi
			done
			echo "$1 (named by $2) is not found" >&2
			exit 1
			;;
		*) echo "$1" ;;
	esac
}

# (a file's outside libraries into the app's Frameworks, each named @rpath/its name there, theirs in turn)
bring_libraries() {
	for library in $(outside_libraries "$1"); do
		name=$(basename "$library")
		if [ ! -f "$frameworks/$name" ]; then
			cp -L "$(library_path "$library" "$1")" "$frameworks/$name"
			chmod u+w "$frameworks/$name"
			install_name_tool -id "@rpath/$name" "$frameworks/$name" 2>/dev/null
			(bring_libraries "$frameworks/$name")    # (a subshell: its loop's names are its own)
		fi
		[ "$library" = "@rpath/$name" ] || install_name_tool -change "$library" "@rpath/$name" "$1" 2>/dev/null
	done
}

mkdir -p "$dist"     # (what it made before, not the folder: the Finder, open on it, writes its .DS_Store there meanwhile)
rm -rf "$dist/TMNT.app" "$dist/TMNT Arcade.app" "$dist/TMNT-macOS.zip"
for name in "TMNT" "TMNT Arcade"; do
	app=$dist/$name.app
	ditto "$bin/$name.app" "$app"
	program=$app/Contents/MacOS/$name
	frameworks=$app/Contents/Frameworks
	mkdir -p "$frameworks"
	bring_libraries "$program"
	# (the build's rpaths out, the app's own in)
	for folder in $(otool -l "$program" | awk '/cmd LC_RPATH/ {getline; getline; print $2}'); do
		install_name_tool -delete_rpath "$folder" "$program" 2>/dev/null
	done
	install_name_tool -add_rpath "@executable_path/../Frameworks" "$program" 2>/dev/null
	cp -RL "$tmnt/assets" "$app/Contents/Resources/assets"
	codesign --force --deep --sign - "$app"
	echo "$app: $(ls "$frameworks" | tr '\n' ' ')"
done
(cd "$dist" && zip -qry TMNT-macOS.zip "TMNT.app" "TMNT Arcade.app")
echo "Packaged: $dist/TMNT.app, $dist/TMNT Arcade.app and $dist/TMNT-macOS.zip ($(du -sh "$dist/TMNT-macOS.zip" | awk '{print $1}'))"

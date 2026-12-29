#!/bin/bash
# setup.sh [sound] : everything the stories are made with, on a machine that has nothing but the repo in /home/claude/b4. the pictures only; with "sound" also what the sound is mixed from (900 MB)
set -e; R=/home/claude/b4; T=$R/tools/past; C=/home/claude/cut; H=/home/claude
[ -e $H/b4-no-exit ] || ln -s $R $H/b4-no-exit
mkdir -p $C/nc $C/out $H/film/src $H/work/hand/ara $H/bl; cp -r --update=none $T/. $C/; cp --update=none $T/see/* $C/nc/; cp -r --update=none $R/tools/work/film/. $H/film/; cp --update=none $R/tools/work/*.py $R/tools/work/*.sh $H/work/ 2>/dev/null || true
cd $C/nc && [ -d node_modules/@napi-rs ] || npm i --silent @napi-rs/canvas
cd $H/film/src; F=fontsource-song-myung-5.3.2; [ -d $F ] || { npm pack --silent @fontsource/song-myung@5.3.2; mkdir $F; tar xf $F.tgz -C $F; } # the letters under the pictures
[ -f gaegu.ttf ] || { npm pack --silent @fontsource/gaegu; mkdir -p gaegu; tar xf fontsource-gaegu-*.tgz -C gaegu; python3 -c "from fontTools.ttLib import TTFont as T; f=T('gaegu/package/files/gaegu-korean-700-normal.woff2'); f.flavor=None; f.save('gaegu.ttf')"; } # how a child writes
cd $H/work/hand/ara; [ -d package ] || { npm pack --silent ara3d-data@1.4.0; tar xf ara3d-data-1.4.0.tgz; } # MakeHuman: bodies, clothes, hair (CC0)
for f in $T/mh/*.gz; do g=$H/work/hand/$(basename $f .gz); [ -f $g ] || gzip -dc $f > $g; done
[ -x $H/bl/venv/bin/python ] || { python3 -m venv $H/bl/venv; $H/bl/venv/bin/pip install -q bpy numpy opencv-python-headless pillow scipy OpenEXR; } # Blender
python3 -c "import OpenEXR" 2>/dev/null || pip install -q --break-system-packages OpenEXR
cd $C/bl && python3 tx.py
if [ "$1" = sound ]; then
  cd $C/say; for f in *.ogg; do [ -f ${f%.ogg}.wav ] || ffmpeg -loglevel error -i $f -ar $([[ $f = *_v.ogg ]] && echo 48000 || echo 24000) -ac 1 ${f%.ogg}.wav; done # what they say
  mkdir -p $H/snd/fs; cp $T/find.py $T/get.py $T/sheet.py $H/snd/fs/; cd $H/snd/fs; python3 get.py $(cat $T/tell.py $T/fx.py | grep -o "[0-9]\{5,6\}" | sort -u | grep -v "11000\|28318") # what was recorded (freesound, CC0)
  mkdir -p $H/vl; cp -r --update=none $R/tools/sting/. $H/vl/; cd $H/vl; [ -d vsco ] || { git clone -q --depth 1 --filter=blob:none --sparse https://github.com/sgossner/VSCO-2-CE vsco; cd vsco; git sparse-checkout set --no-cone "/LICENSE" "/Strings/Solo Violin/Arco Vib/*" "/Strings/Cello Section/susvib/*" "/Strings/Viola Section/susvib/*" "/Strings/Violin Section/susVib/*"; } # cellos and violins (CC0)
fi
echo ready

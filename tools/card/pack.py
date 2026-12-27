# the finished pictures into the game: python3 export.py 2 out sheet long cover crawler guard woman boxer && python3 hands.py out/hands.png && python3 pack.py out /path/to/b4
import sys,os,subprocess; from PIL import Image
I,R=sys.argv[1:3]; O=R+'/m/d/card/'; os.makedirs(O,exist_ok=True)
for n in ('long','cover','crawler','guard','woman','boxer','hands'):
    i=Image.open(f'{I}/{n}.png'); i.save(O+n+'.webp',quality=58,alpha_quality=100,method=6); print(n,i.size,os.path.getsize(O+n+'.webp')//1024,'KB')
Image.open(f'{I}/sheet.png').convert('RGB').save(O+'sheet.webp',quality=46,method=6)
# the two typefaces, only with the letters that are needed: npm pack @fontsource/song-myung @fontsource/source-serif-4, unpacked beside this file
import re
s=open(R+'/m/card.js',encoding='utf-8').read(); K=''.join(sorted(set(re.findall('[가-힣]',s))))
for a,f,o in (('--text='+K,'song-myung/files/song-myung-korean-400-normal.woff2','songk'),('--unicodes=U+20-7E','source-serif-4/files/source-serif-4-latin-400-normal.woff2','songl')):
    if os.path.exists(f): subprocess.check_call(['pyftsubset',f,a,'--flavor=woff2',f'--output-file={R}/m/ui/{o}.woff2','--layout-features=*'])

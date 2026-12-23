# recorded steps, doors and knocks by Kenney (kenney.nl, CC0), cut short and packed as small mp3
import subprocess,base64,json,os
R='/tmp/snd/k2/addons/kenney rpg audio/'; I='/tmp/snd/k1/addons/kenney impact sounds/'
L=dict(s0=R+'footstep_0.ogg',s1=R+'footstep_1.ogg',s2=R+'footstep_2.ogg',s3=R+'footstep_6.ogg',s4=R+'footstep_7.ogg',s5=R+'footstep_8.ogg',c0=I+'footstep_carpet_000.ogg',c1=I+'footstep_carpet_001.ogg',c2=I+'footstep_carpet_003.ogg',pot=R+'metal_pot_1.ogg',bell=I+'impact_bell_heavy_001.ogg',open=R+'door_open_1.ogg',shut=R+'door_close_4.ogg',slam=R+'door_close_1.ogg',thud=I+'impact_punch_heavy_000.ogg',creak=R+'creak_1.ogg',creak2=R+'creak_2.ogg',latch=R+'metal_latch.ogg',click=R+'metal_click.ogg',plate=I+'impact_metal_medium_003.ogg')
O={}
for k,f in L.items():
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','32000','-af','volume=-3.5dB,alimiter=limit=0.9','-c:a','libmp3lame','-b:a','64k','-write_xing','0','-f','mp3','-'],capture_output=True).stdout; O[k]=base64.b64encode(b).decode()
json.dump(O,open('site/d/sounds.json','w'),separators=(',',':')); print(len(O),os.path.getsize('site/d/sounds.json')/1e3,'KB')

# all the clothes there are, from behind and from in front
from folks import *; from lib import *
ROW=int(sys.argv[1]); fresh(1500,420,10); lamp('AREA',(0,-4,5),500,(1,1,1),to=(0,0,1),shape=(8,3)); box((-9,-4,-.1),(9,9,0),mat('g',(.3,.3,.3))); box((-9,3.4,0),(9,3.6,5),mat('g',(.3,.3,.3)))
MO=['outfit_male_casualsuit01','outfit_male_casualsuit02','outfit_male_casualsuit03','outfit_male_casualsuit04','outfit_male_casualsuit05','outfit_male_casualsuit06','outfit_male_elegantsuit01','outfit_male_worksuit01','outfit_toigo_male_double-breasted_suit','outfit_toigo_suit_with_dinner_jacket']
FO=['outfit_female_casualsuit01','outfit_female_casualsuit02','outfit_female_elegantsuit01','outfit_female_sportsuit01','outfit_toigo_halter_dress_midi','outfit_toigo_halter_dress_with_fluted_skirt','outfit_toigo_dress_with_tiered_skirt','outfit_toigo_female_suit','outfit_toigo_cut_out_dress','outfit_toigo_bodice_dress_with_lace_ruffle_skirt']
HM=['hair_short01','hair_short02','hair_short03','hair_short04','hair_short01','hat_fedora01','hair_short02','hair_short03','hat_fedora_cocked','hair_short04']; HF=['hair_long01','hair_culturalibre_hair_01','hair_culturalibre_hair_02','hair_culturalibre_hair_05','hair_ponytail01','hair_bob01','hair_bob02','hair_toigo_blunt_bob','hair_long01','hair_braid01']
def arms(m,R,h): m.reach(R,h,'Left',(.02,h[1]-.10,-.26),(-.8,1.1,-.5)); m.reach(R,h,'Right',(.02,h[1]-.10,.26),(-.8,1.1,.5)); return h
for r,(OO,HH,sx) in enumerate(((MO,HM,{MALE:1,YM+'averagemuscle-averageweight':1.}),(FO,HF,{FEM:1,YF+'averagemuscle-averageweight':1.}))):
    if r!=ROW: continue
    for i,(o,hh) in enumerate(zip(OO,HH)):
        try: stand(Man(1.76 if r==0 else 1.63,ok(sx),(o,hh,'shoes_shoes0%d'%(i%6+1))),arms,(-6.3+i*1.4,0.,0),math.radians(-60 if i%2 else 120)); print(o,hh,'ok')
        except Exception as e: print(o,hh,repr(e)[:160])
eye((0,-9.5,1.35),(0,0,.95),12.6); shot('cast%d'%ROW)

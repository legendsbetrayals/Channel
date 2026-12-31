s=open('/home/claude/v54/code/scenes54.py').read()
if 'video 54, Attila' in s: s=open('/tmp/scenes53.py').read()
else: open('/tmp/scenes53.py','w').write(s)
cut=lambda a,b: s[s.index(a):s.index(b)]
head=s[:s.index('# ---------------------------------------------------------------- the motif')].replace('video 53, Anne Boleyn','video 54, Attila')
hd=cut('class HeroDet','class End:'); end=cut('class End:','HMAKE = {')
sheet=cut('def sheet(','def Xq('); av=cut('AIC, AIP','=END') if '=END' in s else s[s.index('AIC, AIP'):s.index('SC = {')]
sub=cut('def subside','def Mfr')
end=end.replace("'motif:pearl', 'pearl'","'motif:veil', 'cloth'").replace("(8.5, 'pearl', 'pearl'), (12, 'pearl', 'pearl')","(9., 'coin', 'pearl')").replace("pearl_roll","veil_floor")
head=head.replace("def bgp(n): return UP + n + '.jpg'","""STAND = dict(priscus_door='tablet_hand', priscus_table='f_plates', attila_plain='title_throne', priscus_ride='riders_grass', edeco_stare='city_gate', chrys_lean='two_cups', door_guard='door_night', chrys_cold='t_whisper', attila_count='b_coin', attila_rage='title_throne', interp_fear='b_son', edeco_kneel='hero_two', b_throat='b_silence', b_rise='title_throne', b_eyes='dirge_fire', bag_neck='throne_bag', emperor_face='emperor_rings', attila_seat='title_throne', emperor_listen='throne_bag', attila_close='dirge_fire', honoria_window='honoria_push', attila_ring='t_ring', marcian_stop='scale_crash', ildico_look='veil_close', marcian_shadow='const_night', attila_sleep='bed_night', chrys_end='jewel_hand', wine_answer='cup_macro', tease_boudica='burnt_village', hall_bg='title_throne', veil_floor='veil_fold')
def stand(n): return n if os.path.exists(UP + n + '.jpg') else STAND.get(n, n)      # only until the real picture is made
def bgp(n): return UP + stand(n) + '.jpg'""")
new=open('/tmp/new_scenes.py').read()
a,b,c=new.split('#%%SPLIT\n')
open('/home/claude/v54/code/scenes54.py','w').write(head+sheet+av+sub+a+hd+end+b+c)

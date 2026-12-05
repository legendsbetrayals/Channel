import json
MN = "(84, 128, 38, 56)"
EMP = "(18, 140, 14, 64)"
def MAP(expr): return expr
F = 'face'
shots = [
 # HOOK
 [6.95, 'v', 'h01_mountains', 0.5, 1.0, 1.0, 1.08], [10.4, 'v', 'h02_riders', 0.3], [13.5, 'v', 'h03_camp', 0.3], [17.0, 'v', 'h04_prisoner', 0.3],
 [21.0, 'v', 'h05_reveal', 0.3], [23.2, 'v', 'h06_traitors', 0.3], [27.0, 'v', 'h07_genghis', 0.3], [30.4, 'v', 'h08_banner', 0.3],
 [34.3, 'v', 'h09_jamface', 0.3], [47.7, 'v', 'h10_stare', 0.3], [51.4, 'v', 'h11_seized', 0.3], [55.0, 'v', 'h12_offer', 0.3],
 [61.0, 'v', 'h13_refuse', 0.3], [65.0, F], [76.6, 'v', 'e11_nation', 0.5], [80.5, F],
 # MONTAGE
 [84.0, 'v', 'm1_river', 0.3], [87.6, 'v', 'm2_kidnap', 0.3], [89.4, 'v', 'm3_rescue', 0.3], [91.2, 'v', 'm4_split', 0.3],
 [95.0, 'v', 'm5_cauldrons', 0.3], [97.8, 'v', 'm6_final', 0.3], [109.2, 'g', {'g': 'hero'}, 101],
 # ACT I  THE OATH
 [113.4, F], [119.6, 'g', {'g': 'hero'}, 102], [137.5, 'v', 'a1_scribe', 0.3], [144.4, 'v', 'a2_boy_storm', 0.3],
 [147.9, 'map', f"B.map_shot('mn1', {MN}, {{'Mongolia': B.GD}}, (1.0,106,47),(1.7,111,48.6), pins=[(111.0,48.7,'ONON RIVER · c. 1162',T(148.4),B.GD)])"],
 [151.4, 'v', 'a4_poison', 0.3], [155.0, 'v', 'a5_abandon', 0.3], [159.9, 'v', 'a6_survive', 0.3], [163.9, 'v', 'a7_meet', 0.3],
 [168.4, 'g', {'g': 'freeze'}, 103], [171.0, 'v', 'a8_ice', 0.3], [176.5, 'v', 'a9_gift', 0.3], [188.6, 'v', 'a10_knuckle', 0.3],
 [194.7, 'v', 'a11_oath', 0.3], [198.4, 'v', 'a12_arrows', 0.3], [202.5, 'g', {'g': 'hero'}, 104], [212.8, F],
 [216.9, 'v', 'b1_wedding', 0.3], [219.9, 'g', {'g': 'freeze'}, 105], [221.9, 'v', 'b2_raid', 0.3], [226.4, 'v', 'b3_escape', 0.3], [229.9, 'v', 'b4_captured', 0.3],
 [232.8, 'v', 'b5_alone', 0.3], [240.5, F], [246.3, 'v', 'b6_toghrul', 0.3], [251.3, 'v', 'b7_jamarmy', 0.3], [259.9, 'v', 'b8_command', 0.3],
 [262.8, 'map', f"B.map_shot('mn2', {MN}, {{'Mongolia': B.CY}}, (1.2,104,48),(1.6,106,50), route=([(106.9,47.9),(106.6,50.6)],(T(263.0),T(264.4))), pins=[(106.9,47.9,'KEREIT · TOGHRUL',T(262.9),B.CY),(106.6,50.6,'MERKIT LANDS',T(264.2),B.RD)])"],
 [265.5, 'v', 'b9_reunion', 0.3], [267.4, 'v', 'b10_belts', 0.3], [274.9, 'v', 'b11_feast', 0.3], [279.3, 'v', 'b12_blanket', 0.3], [287.9, 'v', 'b13_ride', 0.3],
 # ACT II  THE SPLIT
 [290.8, F], [294.9, 'v', 'c1_migration', 0.3], [297.9, 'v', 'c2_jamspeaks', 0.3], [301.5, 'g', {'g': 'quote'}, 106], [309.9, 'v', 'c3_puzzled', 0.3],
 [311.9, 'v', 'c4_borte', 0.3], [316.9, 'v', 'c5_warns', 0.3], [326.9, F], [331.0, 'g', {'g': 'split'}, 107], [341.9, 'v', 'c6_nightride', 0.3],
 [345.4, 'v', 'c7_followers', 0.3], [350.9, 'v', 'c8_twocamps', 0.3], [356.9, 'v', 'c9_horses', 0.3], [365.9, 'v', 'c10_tribes', 0.3],
 [370.9, 'map', f"B.map_shot('mn3', {MN}, {{'Mongolia': B.RD}}, (1.3,108,47.5),(1.9,110,48.4), pins=[(110.2,48.4,'DALAN BALZHUT · c. 1187',T(371.3),B.RD)])"],
 [373.6, 'v', 'c11_battle', 0.3], [375.9, 'v', 'c12_jamcold', 0.3], [381.9, 'v', 'm5_cauldrons', 1.5], [386.9, F], [394.1, 'v', 'c14_backfire', 0.3],
 [396.4, 'v', 'c15_defect', 0.3], [404.9, F],
 # ACT III  THE RIVALS
 [408.9, 'v', 'd1_rise', 0.3], [412.9, 'v', 'd2_reward', 0.3], [417.9, 'v', 'd3_plunder', 0.3], [426.7, 'v', 'd4_herders', 0.3], [434.9, 'v', 'd5_otherside', 0.3],
 [441.6, 'v', 'd6_gurkhan', 0.3], [453.7, 'v', 'd7_lost', 0.3], [454.9, 'v', 'd8_whisper', 0.3], [463.9, 'v', 'd9_burning', 0.3], [465.9, F],
 [469.9, 'v', 'd10_messenger', 0.3], [476.8, 'v', 'd11_message', 0.3], [484.9, 'v', 'd12_naiman', 0.3], [491.0, 'v', 'd13_fear', 0.3],
 [496.9, 'v', 'd14_ridesaway', 0.3], [499.9, F],
 # ACT IV  THE LAST FAVOR
 [504.9, 'v', 'e1_outlaw', 0.3], [511.9, 'v', 'e2_fire', 0.3], [518.9, 'v', 'e3_glance', 0.3], [525.9, 'v', 'e4_seized', 0.3], [534.2, 'v', 'h06_traitors', 2.5],
 [540.1, 'v', 'e6_question', 0.3], [561.4, 'v', 'e7_judgment', 0.3], [566.4, F], [573.9, 'v', 'e8_facetoface', 0.3], [576.9, 'g', {'g': 'quote'}, 108],
 [583.9, 'v', 'e9_no', 0.3], [585.9, 'v', 'm1_river', 2.5], [593.9, 'v', 'e11_nation', 2.0], [599.9, 'v', 'e12_sun', 0.3], [607.9, 'v', 'e13_shadow', 0.3],
 [613.9, 'g', {'g': 'quote'}, 109], [619.9, F], [626.9, 'v', 'e15_granted', 0.3], [628.4, 'v', 'e16_burial', 0.3], [636.2, F],
 # 1206 + ENDING
 [694.8, 'v', 'f1_kurultai', 0.3], [701.3, 'v', 'a11_oath', 2.0], [705.9, 'v', 'f3_proclaim', 0.3],
 [712.9, 'map', f"B.map_shot('emp', {EMP}, {{'Mongolia': B.GD, 'China': B.RD, 'Iran': B.RD, 'Kazakhstan': B.RD, 'Uzbekistan': B.RD, 'Russia': B.RD}}, (1.0,95,42),(1.15,80,44), route=([(110.8,48.9),(116.4,39.9),(69.2,41.3),(51.4,35.7),(37.6,48.0)],(T(713.6),T(720.5))), pins=[(116.4,39.9,'CHINA',T(714.8),B.RD),(51.4,35.7,'PERSIA',T(716.8),B.RD),(37.6,48.0,'EDGE OF EUROPE',T(719.6),B.RD)])"],
 [722.9, F], [727.9, 'v', 'f4_rule', 0.3], [732.9, F], [745.0, 'v', 'a11_oath', 1.0], [752.9, F], [756.1, 'g', {'g': 'split'}, 110], [762.9, F],
 [769.9, 'v', 'x_dance', 0.5], [775.9, 'v', 'x_shadow', 0.3], [778.7, F],
]
caps = [
 [27.4, 28.5, ['TEMÜJIN'], '150/Y/g'], [31.6, 33.5, ['GENGHIS KHAN'], '150/Y/g'], [38.2, 39.6, ['HIS SWORN', 'BROTHER'], '150,150/W,R/'],
 [59.9, 60.6, ['FORGIVENESS'], '150/Y/g'], [61.8, 63.5, ['HE ASKED', 'TO DIE'], '150,150/W,R/'],
 [148.3, 149.5, ['c. 1162'], '150/Y/g'], [151.9, 154.0, ['POISONED'], '150/R/'], [195.9, 197.3, ['ANDA'], '150/Y/g'],
 [222.5, 224.5, ['MERKIT', 'RAIDERS'], '150,150/W,R/'], [230.2, 232.0, ['CAPTURED'], '150/R/'], [246.9, 249.0, ['TOGHRUL', 'KHAN OF THE KEREIT'], '150,63/Y,W/'],
 [255.0, 257.0, ['THOUSANDS', 'OF RIDERS'], '150,150/W,Y/'], [270.9, 272.5, ['A THIRD', 'OATH'], '150,150/W,Y/'], [281.3, 282.6, ['18 MONTHS'], '150/Y/g'],
 [292.8, 294.0, ['SOMETHING', 'THAT BROKE IT'], '150,150/W,R/'], [320.6, 322.0, ['A PLAN', 'AGAINST HIM'], '150,150/W,R/'],
 [351.0, 352.0, ['RIVALS'], '150/R/'], [357.4, 358.3, ['c. 1187'], '150/Y/g'], [366.6, 368.0, ['13 TRIBES'], '150/R/'],
 [384.3, 386.0, ['70 CAULDRONS'], '150/R/'], [389.0, 390.5, ['DISPUTED'], '150/C/'], [405.3, 407.5, ['WON THE BATTLE', 'LOST THE WAR'], '150,150/W,R/'],
 [413.6, 416.5, ['LOYALTY', '& TALENT'], '150,150/Y,W/'], [442.0, 443.0, ['1201'], '150/Y/g'], [446.5, 449.0, ['GÜR KHAN', 'UNIVERSAL RULER'], '150,63/Y,W/'],
 [454.0, 454.8, ['THEY LOST'], '150/R/'], [464.2, 465.0, ['LOST AGAIN'], '150/R/'], [472.5, 475.0, ['A SECRET', 'WARNING'], '150,150/W,Y/'],
 [489.0, 491.5, ['THE NAIMAN KING', 'LOST HIS NERVE'], '150,63/W,Y/'], [505.2, 506.5, ['1205'], '150/Y/g'], [509.0, 511.0, ['HUNTED'], '150/R/'],
 [526.8, 529.0, ['BETRAYED', 'BY HIS OWN MEN'], '150,63/R,W/'], [534.4, 535.6, ['THEY EXPECTED', 'GOLD'], '150,150/W,Y/'],
 [543.4, 547.0, ['HOW CAN THEY', 'EVER BE TRUSTED?'], '150,150/W,R/'], [564.9, 566.0, ['EXECUTED'], '150/R/'], [584.0, 584.8, ['NO.'], '150/R/'],
 [601.0, 604.5, ['ONE SUN', 'IN THE SKY'], '150,150/W,Y/'], [612.4, 613.8, ['A SHADOW', 'IN HIS TENT'], '150,150/W,R/'], [626.0, 626.9, ['AN HONOR'], '150/Y/g'],
 [630.0, 633.0, ['WITHOUT A DROP', 'OF BLOOD'], '150,150/W,R/'], [680.4, 681.6, ["A BROTHER'S", 'LAST FAVOR'], '150,150/W,Y/'],
 [697.2, 698.0, ['1206'], '150/Y/g'], [708.5, 710.5, ['GENGHIS KHAN'], '150/Y/g'], [726.3, 727.6, ['LOYALTY', 'ABOVE EVERYTHING'], '150,150/W,Y/'],
]
tiers = {k: 'H' for k in ['GENGHIS KHAN', 'FORGIVENESS', 'HE ASKED', 'ANDA', 'RIVALS', 'WON THE BATTLE', 'GÜR KHAN', 'BETRAYED', 'HOW CAN THEY', 'NO.', 'ONE SUN', 'LOYALTY', '70 CAULDRONS']}
gaps = [[113.3, 2.4, 'ch:I|THE OATH|MONGOLIA · 1170s'], [290.75, 2.4, 'ch:II|THE SPLIT|THE STEPPE · c. 1182'],
        [408.85, 2.4, 'ch:III|THE RIVALS|1187 – 1204'], [504.85, 2.4, 'ch:IV|THE LAST FAVOR|1205']]
music = [[0, 'm_theme', 0], [113.3, 'm_oath', 0], [290.75, 'm_war', 0], [408.85, 'm_war', 70], [504.85, 'm_finale', 0], [694.8, 'm_theme', 95]]
shots = [s + [1.0, 1.0, 1.08] if s[1] == 'v' and len(s) == 4 else s for s in shots]
cfg = {'ranges': json.load(open('/home/claude/v41/keep41.json')), 'shots': shots, 'caps': caps, 'tiers': tiers, 'gaps': gaps, 'music': music,
       'silence': [], 'stamps': [], 'flash': [], 'keyc': {}, 'subscribe': 778.9, 'amb': {}}
json.dump({k: cfg[k] for k in ('ranges', 'caps', 'tiers', 'keyc', 'stamps', 'flash', 'silence', 'amb', 'subscribe')}, open('ch41.json', 'w'), ensure_ascii=False)
import os; os.makedirs('v7', exist_ok=True)
json.dump({'ch41': {'ranges': cfg['ranges'], 'shots': shots, 'gaps': gaps, 'caps': caps, 'music': music, 'silence': [], 'stamps': []}}, open('v7/cfg7.json', 'w'), ensure_ascii=False)
print(len(shots), 'shots', len(caps), 'caps')

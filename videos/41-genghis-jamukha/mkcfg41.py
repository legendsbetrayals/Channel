import json
MN = "(84, 128, 38, 56)"
EMP = "(18, 140, 14, 64)"
def MAP(expr): return expr
F = 'face'
shots = [
 # HOOK
 [4.2, 'v', 'h01_mountains', 0.0, 0.75, 1.0, 1.08], [10.4, 'v', 'h02_riders', 0.3], [13.5, 'v', 'h03_camp', 0.3], [17.0, 'v', 'h04_prisoner', 0.3],
 [21.0, 'v', 'h05_reveal', 0.3], [23.2, 'v', 'h06_traitors', 0.3], [27.0, 'v', 'h07_genghis', 0.3], [30.4, 'v', 'h08_banner', 0.3],
 [34.3, 'v', 'h09_jamface', 0.3], [47.7, 'v', 'h10_stare', 0.3], [51.4, 'v', 'h11_seized', 0.3], [55.0, 'v', 'h12_offer', 0.3],
 [61.0, 'v', 'h13_refuse', 0.3], [65.0, F], [76.6, 'v', 'e11_nation', 0.5], [80.5, F],
 # MONTAGE
 [84.0, 'v', 'm1_river', 0.3], [87.6, 'v', 'm2_kidnap', 0.3], [89.4, 'v', 'm3_rescue', 0.3], [91.2, 'v', 'm4_split', 0.3],
 [95.0, 'v', 'm5_cauldrons', 0.3], [97.8, 'v', 'm6_final', 0.3], [[109.38, -9.0], 'v', 'c11_battle', 1.0, 1.0, 1.08, 1.16], [[109.38, -8.3], 'v', 'h11_seized', 1.2, 1.0, 1.1, 1.18], [[109.38, -7.6], 'v', 'b8_command', 2.0, 1.0, 1.05, 1.14], [[109.38, -6.9], 'v', 'a8_ice', 2.0, 1.0, 1.1, 1.2], [[109.38, -6.2], 'v', 'd9_burning', 1.0, 1.0, 1.05, 1.15], [[109.38, -5.5], 'v', 'm5_cauldrons', 2.0, 1.0, 1.08, 1.16], [[109.38, -4.8], 'v', 'b10_belts', 1.5, 1.0, 1.1, 1.2], [[109.38, -4.1], 'v', 'e7_judgment', 1.0, 1.0, 1.06, 1.16], [[109.38, -3.4], 'v', 'h09_jamface', 2.5, 1.0, 1.15, 1.3], [[109.38, -2.6], 'g', {'g': 'hero'}, 101],
 # ACT I  THE OATH
 [113.4, F], [117.0, 'g', {'g': 'ms'}, 120], [137.5, 'v', 'a1_scribe', 0.3], [144.4, 'v', 'a2_boy_storm', 0.3],
 [147.9, 'map', f"B.map_shot('mn1', {MN}, {{'Mongolia': B.GD}}, (1.0,106,47),(1.7,111,48.6), pins=[(111.0,48.7,'ONON RIVER · 1162',T(148.4),B.GD)])"],
 [151.9, 'g', {'g': 'tree'}, 121], [159.9, 'v', 'a6_survive', 0.3], [163.9, 'v', 'a7_meet', 0.3],
 [168.4, 'v', 'a7_meet', 2.2], [171.0, 'v', 'a8_ice', 0.3], [176.5, 'v', 'a9_gift', 0.3], [188.6, 'v', 'a10_knuckle', 0.3],
 [194.7, 'v', 'a11_oath', 0.3], [198.4, 'v', 'a12_arrows', 0.3], [202.5, 'g', {'g': 'ms'}, 122], [212.8, F],
 [216.9, 'v', 'b1_wedding', 0.3], [219.9, 'v', 'c4_borte', 1.0], [221.9, 'v', 'b2_raid', 0.3], [226.4, 'v', 'b3_escape', 0.3], [229.9, 'v', 'b4_captured', 0.3],
 [232.8, 'v', 'b5_alone', 0.3], [240.5, F], [246.3, 'v', 'b6_toghrul', 0.3], [249.2, 'g', {'g': 'web'}, 111], [255.0, 'v', 'b7_jamarmy', 0.3], [259.9, 'g', {'g': 'count'}, 123],
 [262.8, 'map', f"B.map_shot('mn2', {MN}, {{'Mongolia': B.CY}}, (1.2,104,48),(1.6,106,50), route=([(106.9,47.9),(106.6,50.6)],(T(263.0),T(264.4))), pins=[(106.9,47.9,'KEREIT · TOGHRUL',T(262.9),B.CY),(106.6,50.6,'MERKIT LANDS',T(264.2),B.RD)])"],
 [265.5, 'v', 'b9_reunion', 0.3], [267.4, 'v', 'b10_belts', 0.3], [270.6, 'g', {'g': 'oaths'}, 112], [274.9, 'v', 'b11_feast', 0.3], [279.3, 'v', 'b12_blanket', 0.3], [287.9, 'v', 'b13_ride', 0.3],
 # ACT II  THE SPLIT
 [290.8, F], [294.9, 'v', 'c1_migration', 0.3], [297.9, 'v', 'c2_jamspeaks', 0.3], [301.5, 'g', {'g': 'quote'}, 106], [309.9, 'v', 'c3_puzzled', 0.3],
 [311.9, 'v', 'c4_borte', 0.3], [316.9, 'v', 'c5_warns', 0.3], [326.9, F], [331.0, 'g', {'g': 'split'}, 107], [341.9, 'v', 'c6_nightride', 0.3],
 [345.4, 'v', 'c7_followers', 0.3], [350.9, 'v', 'c8_twocamps', 0.3], [356.9, 'v', 'c9_horses', 0.3], [365.9, 'g', {'g': 'count'}, 127],
 [370.9, 'map', f"B.map_shot('mn3', {MN}, {{'Mongolia': B.RD}}, (1.3,108,47.5),(1.9,110,48.4), pins=[(110.2,48.4,'DALAN BALJUT · 1187',T(371.3),B.RD)])"],
 [373.6, 'v', 'c11_battle', 0.3], [375.9, 'v', 'c12_jamcold', 0.3], [381.9, 'g', {'g': 'count'}, 124], [386.9, F], [394.1, 'v', 'c14_backfire', 0.3],
 [396.4, 'v', 'c15_defect', 0.3], [404.9, F],
 # ACT III  THE RIVALS
 [408.9, 'g', {'g': 'tl'}, 113], [413.0, 'g', {'g': 'vs'}, 125], [417.9, 'v', 'd3_plunder', 0.3], [426.7, 'v', 'd4_herders', 0.3], [434.9, 'v', 'd5_otherside', 0.3],
 [441.6, 'map', f"B.map_shot('mn4', {MN}, {{'Mongolia': B.RD}}, (1.1,104,47.5),(1.45,104,48.2), pins=[(117.5,47.4,'TATARS',T(442.2),B.RD),(106.5,50.6,'MERKIT',T(442.7),B.RD),(91.8,48.0,'NAIMAN',T(443.2),B.RD),(97.5,50.2,'OIRAT',T(443.7),B.RD),(111.2,49.6,'TAICHIUT',T(444.2),B.RD),(109.8,48.0,'JAMUKHA',T(444.8),B.GD)])"], [446.5, 'v', 'd6_gurkhan', 0.3], [453.7, 'v', 'd7_lost', 0.3], [454.9, 'v', 'd8_whisper', 0.3], [463.9, 'g', {'g': 'tally'}, 114], [465.9, F],
 [469.9, 'v', 'd10_messenger', 0.3], [476.8, 'v', 'd11_message', 0.3], [484.9, 'map', f"B.map_shot('mn5', {MN}, {{'Mongolia': B.RD}}, (1.2,100,47.5),(1.8,102.8,47.4), pins=[(102.8,47.4,'CHAKIRMAUT · 1204',T(485.6),B.RD)])"], [489.6, 'v', 'd12_naiman', 0.3], [491.0, 'v', 'd13_fear', 0.3],
 [496.9, 'v', 'd14_ridesaway', 0.3], [499.9, F],
 # ACT IV  THE LAST FAVOR
 [504.9, 'v', 'e1_outlaw', 0.3], [511.9, 'v', 'e2_fire', 0.3], [518.9, 'v', 'e3_glance', 0.3], [525.9, 'v', 'e4_seized', 0.3], [534.2, 'v', 'h06_traitors', 2.5],
 [540.1, 'v', 'e6_question', 0.3], [561.4, 'v', 'e7_judgment', 0.3], [566.4, F], [573.9, 'v', 'e8_facetoface', 0.3], [576.9, 'g', {'g': 'quote'}, 108],
 [583.9, 'v', 'e9_no', 0.3], [585.9, 'v', 'm1_river', 2.5], [593.9, 'v', 'e11_nation', 2.0], [599.9, 'v', 'e12_sun', 0.3], [607.9, 'v', 'e13_shadow', 0.3],
 [613.9, 'g', {'g': 'quote'}, 109], [616.4, 'g', {'g': 'ms'}, 126], [619.9, F], [626.9, 'v', 'e15_granted', 0.3], [628.4, 'v', 'e16_burial', 0.3], [636.2, F],
 # 1206 + ENDING
 [694.8, 'v', 'f1_kurultai', 0.3], [701.3, 'v', 'a11_oath', 2.0], [705.9, 'v', 'f3_proclaim', 0.3],
 [712.9, 'map', f"B.map_shot('emp', {EMP}, {{'Mongolia': B.GD, 'China': B.RD, 'Iran': B.RD, 'Kazakhstan': B.RD, 'Uzbekistan': B.RD, 'Russia': B.RD}}, (1.0,95,42),(1.15,80,44), route=([(110.8,48.9),(116.4,39.9),(69.2,41.3),(51.4,35.7),(37.6,48.0)],(T(713.6),T(720.5))), pins=[(116.4,39.9,'CHINA',T(714.8),B.RD),(51.4,35.7,'PERSIA',T(716.8),B.RD),(37.6,48.0,'EDGE OF EUROPE',T(719.6),B.RD)])"],
 [722.9, F], [727.9, 'v', 'f4_rule', 0.3], [732.9, F], [745.0, 'v', 'a11_oath', 1.0], [752.9, F], [756.1, 'g', {'g': 'split'}, 110], [762.9, F],
 [769.9, 'v', 'x_dance', 0.5], [775.9, 'v', 'x_shadow', 0.3], [778.7, F],
]
caps = [[32.65, 34.55, ["GENGHIS KHAN"], "150/Y/g"], [38.89, 40.29, ["HIS SWORN", "BROTHER"], "150,150/W,R/"], [60.23, 61.23, ["FORGIVENESS"], "150/Y/g"], [63.21, 64.91, ["HE ASKED", "TO DIE"], "150,150/W,R/"], [149.25, 150.82, ["1162"], "150/Y/g"], [195.81, 197.21, ["ANDA"], "150/Y/g"], [223.33, 225.33, ["MERKIT", "RAIDERS"], "150,150/W,R/"], [230.49, 232.29, ["CAPTURED"], "150/R/"], [248.26, 250.36, ["TOGHRUL", "KHAN OF THE KEREIT"], "150,63/Y,W/"], [256.72, 258.72, ["THOUSANDS", "OF RIDERS"], "150,150/W,Y/"], [281.42, 282.72, ["18 MONTHS"], "150/Y/g"], [292.71, 293.91, ["SOMETHING", "THAT BROKE IT"], "150,150/W,R/"], [325.73, 327.13, ["A PLAN", "AGAINST HIM"], "150,150/W,R/"], [351.65, 352.82, ["RIVALS"], "150/R/"], [356.81, 358.3, ["1187"], "150/Y/g"], [387.83, 389.33, ["DISPUTED"], "150/C/"], [405.41, 407.61, ["WON THE BATTLE", "LOST THE WAR"], "150,150/W,R/"], [414.21, 417.11, ["LOYALTY", "& TALENT"], "150,150/Y,W/"], [441.94, 443.43, ["1201"], "150/Y/g"], [446.94, 449.44, ["GÜR KHAN", "UNIVERSAL RULER"], "150,63/Y,W/"], [453.82, 454.82, ["THEY LOST"], "150/R/"], [478.9, 481.4, ["A SECRET", "WARNING"], "150,150/W,Y/"], [495.66, 498.16, ["THE NAIMAN KING", "LOST HIS NERVE"], "150,63/W,Y/"], [504.7, 506.09, ["1205"], "150/Y/g"], [514.09, 516.09, ["HUNTED"], "150/R/"], [529.09, 531.29, ["BETRAYED", "BY HIS OWN MEN"], "150,63/R,W/"], [535.05, 536.25, ["THEY EXPECTED", "GOLD"], "150,150/W,Y/"], [543.24, 546.84, ["HOW CAN THEY", "EVER BE TRUSTED?"], "150,150/W,R/"], [564.87, 565.97, ["EXECUTED"], "150/R/"], [585.27, 586.27, ["NO."], "150/R/"], [601.53, 605.03, ["ONE SUN", "IN THE SKY"], "150,150/W,Y/"], [611.51, 612.91, ["A SHADOW", "IN HIS TENT"], "150,150/W,R/"], [625.75, 626.75, ["AN HONOR"], "150/Y/g"], [630.47, 633.47, ["WITHOUT A DROP", "OF BLOOD"], "150,150/W,R/"], [681.3, 682.5, ["A BROTHER'S", "LAST FAVOR"], "150,150/W,Y/"], [697.16, 698.69, ["1206"], "150/Y/g"], [707.96, 709.96, ["GENGHIS KHAN"], "150/Y/g"], [726.34, 727.64, ["LOYALTY", "ABOVE EVERYTHING"], "150,150/W,Y/"]]
tiers = {k: 'H' for k in ['GENGHIS KHAN', 'FORGIVENESS', 'HE ASKED', 'ANDA', 'RIVALS', 'WON THE BATTLE', 'GÜR KHAN', 'BETRAYED', 'HOW CAN THEY', 'NO.', 'ONE SUN', 'LOYALTY', '70 CAULDRONS']}
gaps = [[4.2, 2.24, 'beat'], [109.38, 9.0, 'montage']]
music = [[0, 'm_theme', 0], [113.3, 'm_oath', 0], [290.75, 'm_war', 0], [408.85, 'm_war', 70], [504.85, 'm_finale', 0], [694.8, 'm_theme', 95]]
shots = [s + [1.0, 1.0, 1.08] if s[1] == 'v' and len(s) == 4 else s for s in shots]
cfg = {'ranges': json.load(open('/home/claude/v41/keep41.json')), 'shots': shots, 'caps': caps, 'tiers': tiers, 'gaps': gaps, 'music': music,
       'silence': [], 'stamps': [], 'flash': [], 'keyc': {}, 'subscribe': 778.9, 'amb': {}, 'lb': ['h01', 'h03', 'h05', 'h11', 'e7_', 'e8_', 'e16', 'f3_', 'm6_', 'c11'], 'ids': [[27.0, 'TEMÜJIN', 'THE WARLORD · SOON TO BE GENGHIS KHAN'], [35.0, 'JAMUKHA', 'THE PRISONER · HIS SWORN BROTHER'], [165.6, 'JAMUKHA', 'A BOY FROM THE JADARAN CLAN'], [218.2, 'BÖRTE', "TEMÜJIN'S WIFE"], [526.2, 'THE LAST FIVE', "JAMUKHA'S OWN COMPANIONS"]]}
json.dump({k: cfg[k] for k in ('ranges', 'caps', 'tiers', 'keyc', 'stamps', 'flash', 'silence', 'amb', 'subscribe', 'lb', 'ids')}, open('ch41.json', 'w'), ensure_ascii=False)
import os; os.makedirs('v7', exist_ok=True)
json.dump({'ch41': {'ranges': cfg['ranges'], 'shots': shots, 'gaps': gaps, 'caps': caps, 'music': music, 'silence': [], 'stamps': [], 'lb': cfg['lb'], 'ids': cfg['ids']}}, open('v7/cfg7.json', 'w'), ensure_ascii=False)
print(len(shots), 'shots', len(caps), 'caps')

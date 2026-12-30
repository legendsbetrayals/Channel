"""Picture prompts for Video 49 (Google Flow, Nano Banana 2.1). P[id] = (reference people, prompt). Dates Old Style; northern white nights in June and July."""
import json
S = ' Colour, 16:9 widescreen, cinematic photorealistic film still, dramatic low-key lighting, rich colour, sharp detail, historically accurate 18th century Russia, no text, no watermark, no logo.'
CAT = 'Catherine (the woman in the reference picture, same face: oval face, high forehead, strong chin, blue-grey eyes, dark chestnut hair, 33 years old)'
CTY = 'young Catherine, 16 years old (a younger version of the woman in the reference picture: oval face, high forehead, strong chin, blue-grey eyes, dark chestnut hair)'
PET = 'Peter (the man in the reference picture, same face: 34 years old, thin, narrow shoulders, long pale face, small chin, powdered white wig)'
PTY = 'Peter as a thin pale 17 year old boy (a younger version of the man in the reference picture, powdered wig)'
ALE = 'Alexei Orlov (the man in the reference picture, same face: 26 years old, very tall and strong, own dark hair tied back, long scar on his left cheek)'
OLD = 'old Alexei Orlov (the man in the reference picture 34 years later: 59 years old, heavy and tall, grey hair, long old scar on his left cheek)'
PAU = 'Emperor Paul (the man in the reference picture, same face: 42 years old, short snub nose, thin lips, powdered wig)'
PUG = 'Pugachev (a 31 year old Cossack, dark wavy hair, thick black beard, sharp dark eyes, red kaftan with gold braid)'
G = 'guards in dark green 18th century Russian uniforms with red cuffs, black tricorne hats and flintlock muskets'
P = {}
def a(k, t, *r): P[k] = (list(r), t + S)
# references
a('ref_cat', 'Portrait, head and shoulders, of Catherine, a German-born Russian empress in 1762, 33 years old, oval face, high forehead, strong chin, blue-grey eyes, dark chestnut hair pinned up, plain dark green silk dress, calm clever look straight at the camera, soft window light, dark background, real skin')
a('ref_pet', 'Portrait, head and shoulders, of a thin nervous 34 year old 18th century emperor, long pale face, small receding chin, high forehead, large eyes, powdered white wig with side curls, dark blue Prussian style uniform coat with red collar, looking straight at the camera, soft window light, dark background, real skin')
a('ref_ale', 'Portrait, head and shoulders, of a 26 year old Russian guards officer of 1762, very strong and tall, handsome broad face, own dark brown hair tied back, long scar on his left cheek, dark green coat with red collar and gold braid, hard confident look straight at the camera, soft window light, dark background, real skin')
a('ref_pau', 'Portrait, head and shoulders, of a 42 year old Russian emperor in 1796, short snub nose, thin lips, high forehead, large tense eyes, powdered white wig, plain dark green military coat with red collar, looking straight at the camera, cold window light, dark background, real skin')
# opening
a('title', f'Extreme cinematic close-up of {CAT} at night in a dark green silk dress, one single candle lights half of her face, she holds a folded letter with a big red wax seal close to her cheek, her eyes stare straight into the lens, empty dark space in the lower third', 'cat')
a('throne', 'An empty golden throne with red velvet in a dark huge palace hall at night, a small imperial crown lies on the seat, one candle, long shadows, dust in the air')
a('manor', 'Pale northern summer night in light rain, July 1762, a two-storey yellow and white Russian country manor with columns in a dark park, one single window glows warm in the middle, puddles on the gravel')
a('guards', f'Close view through an iron gate in the rain at night, {G} stand guard, wet coats, one lantern, a dark manor house blurred behind them')
a('prisoner', 'A thin man in a long white nightshirt seen from behind stands at a window with closed green curtains in a small dim bedroom, one candle on the floor, on the wall beside him his shadow looks as if it wears a crown, 1762')
a('rider', 'A messenger in a dark green military cloak and tricorne gallops on a brown horse toward the camera through rain on a muddy forest road in a pale summer night, a sealed letter in his glove, mud flying')
a('sign', f'Close-up of {CAT} in a black silk dress at a desk at night, she signs an official paper with a white quill, a candle beside her, her face half in shadow, cold calm look', 'cat')
a('couple', f'{CAT} and {PET} stand side by side in golden court dress in a dark throne hall, wide empty space between them, they look in opposite directions, cold mood', 'cat', 'pet')
# act 1
a('ch1', 'Wide shot, winter 1744, a small horse-drawn sleigh carriage with two lanterns crosses an endless snowy plain at blue dusk toward the far lights and golden church domes of a Russian city, snow falling')
a('sophie', f'{CTY} in a simple grey blue travelling dress and fur collar looks out of a frosted carriage window in winter, breath on the glass, nervous and curious, soft snow light', 'cat')
a('wedding', f'Russian cathedral 1745, {CTY} in a heavy silver brocade wedding dress with a small crown and {PTY} in silver coat stand before an Orthodox priest seen from behind, hundreds of candles, gold icons, she looks worried', 'cat', 'pet')
a('toys', 'Macro shot, rows of small painted tin and wood toy soldiers in blue Prussian coats on a dark table, a pale male hand with lace cuff moves one forward, one candle, 18th century room')
a('petyoung', f'{PTY} in a blue Holstein uniform sits at a table and stares confused at an open old Russian book, an elderly Orthodox teacher in black waits beside him, window light, 1744', 'pet')
a('study', f'{CTY} in a simple night robe sits on the floor of a cold palace room at night between high stacks of old leather books, reading by one candle, snow at the window', 'cat')
a('church', f'{CTY} in a red and silver dress kneels in front of a gold icon wall in a dark Orthodox church, incense smoke in a beam of light, an archbishop seen from behind, 1744', 'cat')
a('wings', 'A very long dark palace corridor at night with one closed gilded door at the left and one closed gilded door at the right, warm light under both doors, the middle in deep darkness, one candle dying on a table')
a('apart', f'A long palace dining table for two in a huge cold room, {CAT} sits at the far left end and {PET} at the far right end, both look away, one row of candles between them, blue winter light', 'cat', 'pet')
a('grigcat', f'A tall handsome 27 year old Russian guards officer in a dark green coat with gold braid seen from behind bends to whisper to {CAT} on a dark palace staircase, she smiles a little, candle light', 'cat')
# act 2
a('ch2', 'Christmas night 1761 in the snow, a huge baroque green and white winter palace in Saint Petersburg with black mourning cloth hanging from the windows, church bells, crowds with candles kneel in the snow seen from behind, fog')
a('peterthrone', f'{PET} in a dark green uniform with a blue sash and a silver star, no crown, grins and leans back in a golden throne, one leg over the armrest, shocked old courtiers in black blurred behind him, candles', 'pet')
a('birth', 'April 1762, night, a big canopy bed with closed dark red curtains in a palace bedroom, two worried maids with linen and a water bowl seen from behind, one candle, secret mood')
a('baby', 'A palace servant in a dark cloak seen from behind hurries down a narrow stone back staircase at night with a newborn wrapped in white linen in his arms, only the linen bundle visible, one lantern')
a('hide', f'{CAT} pale and tired in a very wide loose black dress stands in front of a tall mirror and straightens her collar, a door behind her opens a little, tense mood, candle light', 'cat')
a('berlin', 'October 1760, Russian infantry in dark green coats and tricorne hats with muskets march through a stone city gate into Berlin, smoke, autumn sky, frightened citizens at the side, wide shot')
a('bust', f'{PET} in a blue Prussian uniform kneels and kisses a white marble bust of an old Prussian king in a candlelit hall, a glass of wine in his hand, officers behind him look disgusted', 'pet')
a('field', 'Snowy battlefield at grey dusk after a battle of 1759, rows of simple wooden Orthodox crosses, one Russian soldier in a green coat seen from behind kneels with his hat in his hand, crows, wind')
a('coat', 'A strong Russian guardsman in his shirt stares with anger at a new tight blue Prussian style uniform coat hanging on a wooden hook, his old green coat over his arm, barracks room 1762, window light')
a('parade', 'Summer 1762, hot sun, a long row of Russian soldiers in new tight blue Prussian style coats stand stiff on a dusty parade ground, sweat on their faces, an officer with a cane walks past, wide low angle')
a('banquet', f'June 1762, a huge golden palace banquet hall, very long table with hundreds of guests, candles and glasses, far at one end {PET} jumps up from his chair with his arm stretched out, everybody turns to look', 'pet')
a('shout', f'Close low angle of {PET} standing at a banquet table, red with rage, shouting and pointing at the camera, spilled wine, candles, guests frozen behind him', 'pet')
a('insult', f'Close-up of {CAT} seated at a banquet table in a silver dress, eyes full of tears but head high and jaw tight, every guest around her stares at her, candles', 'cat')
a('convent', 'A row of silent nuns in black seen from behind walk through a snowy stone convent yard at dusk, a heavy iron gate closes in the foreground, one empty cell with a barred window')
a('mistress', f'{PET} dances and laughs with a plump young lady in a yellow silk dress and red ribbon order at a candlelit palace ball, in the dark foreground the back of a woman in a dark dress watches', 'pet')
a('army', f'Night barracks of 1762, a crowd of angry Russian {G} sit around one lantern and look straight into the camera with hate, a torn blue coat on the floor')
# act 3
a('ch3', 'Pale white night of late June in Saint Petersburg 1762, a wide empty street with wooden barracks and a far golden spire, a group of soldiers whisper at a corner, one looks over his shoulder, long soft shadows, mist')
a('passek', 'A young Russian guards captain in a dark green coat is grabbed by two soldiers in a barracks doorway in pale night light, his hands are being tied with rope, his hat falls, shock on his face')
a('orlovs', f'{ALE} and three other tall young guards officers bend over one candle on a rough wooden table at night and whisper, swords, a map, fear and determination on their faces', 'ale')
a('bedroom', f'Dawn at a small seaside palace, {ALE} in a dusty green coat bursts through the white door of a pale bedroom, morning light behind him, in the foreground a woman in a white nightgown sits up in bed seen from behind', 'ale')
a('wake', f'Close-up of {CAT} in a white nightgown with loose hair sitting up in bed at dawn, wide awake, frightened and determined, pale blue light', 'cat')
a('alexquote', f'Close-up of {ALE} in a dusty dark green coat, out of breath, leaning toward the camera and speaking urgently, pale dawn light from a window, white bedroom door behind him', 'ale')
a('yard', f'Early summer morning 1762, a dusty black carriage races into a barracks yard, soldiers run out from wooden buildings on both sides, drums, dust in golden light, wide shot')
a('kneel', f'Hundreds of {G} kneel around {CAT} in a simple black dress in a barracks yard in morning sun, she stands in the middle, one old soldier kisses the hem of her dress', 'cat')
a('cheer', 'Summer morning 1762, a huge crowd of soldiers in green coats throw their black tricorne hats into the air in front of a church with golden domes, sun flares, joy')
a('uniform', f'{CAT} in a dark green guards uniform coat with red collar and gold braid, long loose hair, puts on a black tricorne hat with an oak branch and holds a sabre, mirror behind her, proud look', 'cat')
a('cguard', f'Pale golden white night, {CAT} in a dark green guards uniform and black tricorne with oak leaves rides a white horse at the head of thousands of marching Russian soldiers, sabre in her hand, flags without letters, dust, epic wide shot', 'cat')
a('oranien', f'{PET} in a blue uniform runs with a few panicked courtiers across the terrace of a yellow baroque seaside palace, grey sea and a small galley boat behind, summer wind, papers flying', 'pet')
a('peterbroken', f'{PET} without his wig, short thin hair, sits on the floor of a rich palace room in his white shirt, crying, his sword and blue sash beside him, two soldiers legs at the door', 'pet')
# midpoint
a('ch4', 'A straight dark park avenue at pale northern night in July 1762, old trees and fog, at the far end a country manor with one lit window, two guards with muskets walk away seen from behind')
a('lswindow', 'Night, a two-storey yellow manor facade seen straight from the front, everything dark, exactly in the centre of the picture one tall window glows with warm candle light, symmetrical, light rain')
a('lswrite', 'Perfect top-down shot, a dark wooden desk at night, exactly in the centre one sheet of old cream paper with a few lines of unreadable dark ink scribble, a strong male hand in a green cuff writes on it with a white quill, candle and ink pot at the edges')
a('lsseal', 'Perfect top-down macro shot, a dark wooden desk at night, exactly in the centre a folded old cream letter closed with one big round blood-red wax seal without any design, warm candle light, drops of red wax around it')
a('window', 'Dark night garden, looking up at one single lit window of an old manor, a candle stands behind the glass, the rest of the wall is black, rain drops on the glass, 1762')
a('letters3', 'Top-down shot of a dark table with candle light, three folded old letters in a row, the first two have broken red wax seals, the third on the right is open and unsealed and lies in a cold beam of light')
a('confess', 'Extreme close-up of two trembling strong male hands with green cuffs holding a dirty sheet of old grey paper near a candle, wine stains, night, unreadable ink scribble')
a('dinner', f'Dim wooden dining room at night 1762, {PET} without wig in a plain shirt plays cards and drinks wine with four rough guards officers in open green coats around a messy table, candle smoke, dangerous mood', 'pet')
a('fight', 'Motion blur, a dining table is pushed over in a dim room in 1762, wine glasses, cards and candles fly through the air, two men in shirts and green coats grab each other by the collar, faces hidden by movement')
a('pull', 'Low angle in a dim candlelit room 1762, several officers in green coats seen from behind crowd together and pull at someone on the floor who is not visible, long wild shadows on the wall')
a('overturned', 'An overturned wooden chair and a spilled wine glass on a wooden floor beside playing cards, one candle rolls on the floor, dark empty room 1762, red wine spreads on the boards')
a('snuffed', 'Extreme close-up of a candle that has just gone out, a thin line of grey smoke rises in a dark room, behind it blurred an empty chair and a closed green curtain with cold night light')
a('copyist', 'Late 18th century, night, a nobleman hand in a black velvet sleeve copies an old letter onto a new white sheet with a quill, two papers side by side, unreadable handwriting, candle, open secret cabinet behind')
# act 4
a('ch5', 'Winter dusk, a snowy monastery graveyard in Saint Petersburg, one plain stone slab without letters in the snow, bare trees full of crows, a dark church with domes in fog behind, 1773')
a('catrule', 'The empress Catherine at 44 years old (the woman in the reference picture, older and fuller, hair lightly powdered) in a rich silver gown with blue sash and small crown stands over a table with maps and papers, ministers in the shadow bow, strong cold look', 'cat')
a('whisper', 'Poor Russian peasants in a dark log house at night in winter 1773, an old man whispers to frightened faces around one oil lamp, snow storm at the tiny window')
a('pugspeak', f'{PUG} stands on a wooden cart in a snowy steppe village, one hand raised, speaks to a crowd of armed Cossacks in fur hats seen from behind, torches, wind', )
a('pugthrone', f'{PUG} sits in a big carved chair under a fur blanket like a tsar in a log house whose walls are covered with gold paper, two Cossacks with axes stand beside him, candle light')
a('escaped', 'A thin man in a white shirt and dark cloak seen from behind runs away through a foggy birch forest at pale night, far behind him a manor with lanterns, dreamlike, 1762')
a('serfs', 'Close shot of poor Russian serfs in ragged grey coats who kneel in the snow and look up with hope and tears, one old woman holds up a small icon, torch light')
a('court', f'A wild rebel court in a log hall with gold paper on the walls, rough bearded Cossacks wear stolen silk court coats, medals and powdered wigs over fur boots and hold sabres, half funny half threatening, torches, 1773')
a('torches', 'Summer night 1774, hundreds of rebels with torches in long wooden boats cross a very wide river toward a burning Russian town with a white church, orange reflections on the water')
a('volgafire', 'Wide epic view at night, summer 1774, an old Russian wooden town with a white stone kremlin burns on the high bank of a huge river, sparks fill the sky, tiny silhouettes of riders in front')
a('handed', f'{PUG} without his coat is held by his own angry Cossacks on a grassy steppe at dusk, they tie his arms with rope, betrayal in his eyes, September 1774')
a('cage', 'Winter morning January 1775, an iron cage on a wooden sledge pulled by horses through a snowy Moscow street, a bearded man in chains sits inside seen from the side, soldiers and a silent crowd, wide shot')
# act 5
a('ch6', 'November night 1796, inside a dark huge palace with marble columns, courtiers in black run with candles through a corridor, a small man in a green uniform and big boots seen from behind walks slowly the other way toward a golden door')
a('pauldesk', f'{PAU} in a dark green uniform stands alone at night in front of a big old portrait of a pale emperor in a wig and touches the frame, one candle, obsession in his eyes', 'pau')
a('dig', 'Night, November 1796, monks with torches and soldiers with shovels stand in a circle around an open floor grave in a dark stone church, seen from above and far away, snow blows through the open door')
a('opentomb', f'{PAU} in a black coat and tall boots holds a torch and looks down at the edge of an open stone grave in a dark monastery church, monks in black behind him, only his face and the stone edge are lit', 'pau')
a('crowncoffin', f'{PAU} places a golden imperial crown on top of a closed old coffin covered with gold cloth in a dark church, candles, monks, solemn', 'pau')
a('twocoffins', 'Two big closed coffins covered with gold and ermine cloth stand side by side on a high black catafalque under a giant canopy in a dark palace hall, a crown on each, hundreds of candles, tiny guards at the sides, 1796')
a('cathedral', 'Inside a tall baroque cathedral with green marble columns and golden icon wall, two white marble tombs with golden crosses stand side by side in a beam of cold light, dust, nobody there')
# finale
a('procession', 'Winter day December 1796, very high view of a long black funeral procession that crosses a white frozen river toward a fortress with a golden needle spire, black horses, torches, snow falls')
a('oldman', 'Seen from behind, a very tall heavy old man in a long black mourning cloak with grey hair stands alone in the snow while rows of soldiers look at him, winter fog, 1796')
a('orlovcrown', f'{OLD} in a long black mourning cloak walks in falling snow and carries a golden imperial crown on a red velvet cushion with both hands, behind him black horses and a coffin carriage, his face full of shame, front view', 'ale')
a('walkbehind', f'Side view, {OLD} in a black cloak walks alone in the snow behind a black funeral carriage with a gold covered coffin, two silent rows of soldiers on both sides watch him', 'ale')
a('crownclose', 'Macro shot, a golden 18th century imperial crown with pearls on a dark red velvet cushion held by two old wrinkled hands in black sleeves, snowflakes land on the gold, shallow focus')
a('oldorlov', f'Extreme close-up of the face of {OLD}, snow on his grey eyebrows, one tear, eyes look straight ahead, black cloak collar, cold blue light with one warm torch at the side', 'ale')
a('burnletter', 'Close-up of a womans hand with a lace sleeve and a ring holding an old letter with a red wax seal over a fireplace, the corner starts to burn, sparks, dark palace room')
if __name__ == '__main__': print(len(P)); json.dump(P, open('prompts.json', 'w')); print(len(json.dumps(P)))

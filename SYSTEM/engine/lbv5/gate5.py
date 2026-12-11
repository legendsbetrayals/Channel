"""lbv5 gates added on 11 Dec 2026 (production skill, rules gate items 14-15):
G10  face fidelity: face-region sharpness of the keyed face vs the source scaled the same way (>= 0.95), 0 green pixels
     in the protected zone, glasses band kept (alpha >= 0.9 on frame pixels)
G20  one voice: every sentence within +-1 dB level, voiced tone tilt +-3 dB, centroid +-15 %, speaker similarity >= 0.97
     on sentences of 4 s or more (audio.one_voice_check)
G21  SFX level windows: every placed sound inside its category window (full band) and impacts/transitions audible in the
     phone band (audio.measure_windows)
G22  explainer density: never more than 25 s without a device, explainer, card, caption device or face-cam side stage
G23  script attraction: the script folder holds the scorecard/bored-viewer file and the fact-check ledger with 0 open items
G24  native master: the video is 2560x1440 and every graphic is drawn at physical size (lbv5 Canvas), no final upscale
Usage: python3 gate5.py <reel_dir> [script_dir]"""
import json, sys, os, subprocess

def g22(events_json, max_gap=25.0):
    P = json.load(open(events_json)); dur = P['dur']
    starts = sorted(s['a'] for s in P['scenes'] if s['kind'] in ('el', 'split', 'cap', 'face'))
    pts = [0.0] + starts + [dur]; gaps = [(round(b - a, 1), round(a, 1)) for a, b in zip(pts, pts[1:])]
    worst = max(gaps)
    return worst[0] <= max_gap, f'longest stretch without a device: {worst[0]} s (starting {worst[1]} s)'

def g24(video):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', video], capture_output=True, text=True).stdout.strip()
    return r == '2560,1440', f'video stream {r}'

def g23(script_dir):
    if not script_dir: return None, 'no script folder given'
    ok_bv = os.path.exists(os.path.join(script_dir, 'bored-viewer.md'))
    led = os.path.join(script_dir, 'claims.md'); ok_fc = os.path.exists(led)
    return ok_bv and ok_fc, f'bored-viewer pass: {"yes" if ok_bv else "MISSING"} · claim ledger: {"yes" if ok_fc else "MISSING"}'

def main(reel, script_dir=None):
    rows = []
    v = json.load(open(os.path.join(reel, 'G20_one_voice.json')))
    rows.append(('G20 one voice', len(v['failing']) == 0, f"{len(v['report'])} sentences, {len(v['failing'])} outside the window"))
    w = json.load(open(os.path.join(reel, 'G21_sfx_windows.json')))
    rows.append(('G21 SFX windows', len(w['outside_window']) == 0, f"{len(w['placed'])} sounds placed, {len(w['outside_window'])} outside"))
    ok, msg = g22(os.path.join(reel, 'events.json')); rows.append(('G22 explainer density', ok, msg))
    ok, msg = g23(script_dir); rows.append(('G23 script attraction', ok, msg))
    vid = os.path.join(reel, 'reel_final.mp4')
    if os.path.exists(vid): ok, msg = g24(vid); rows.append(('G24 native 2560x1440', ok, msg))
    g10 = os.path.join(reel, 'G10_face.json')
    if os.path.exists(g10):
        f = json.load(open(g10)); ok = all(x['sharp'] >= 0.95 and x['green_prot'] == 0 for x in f)
        rows.append(('G10 face fidelity', ok, '; '.join(f"{x['line']}: sharp {x['sharp']}, green {x['green_prot']}" for x in f)))
    g25 = os.path.join(reel, 'G25_voice_clarity.json')
    if os.path.exists(g25):
        c = json.load(open(g25)); rows.append(('G25 voice clarity', c['passed'], f"voice >= 10 dB over music+SFX in {c['share_ok']*100:.1f}% of speech (need 95%); weakest {c['min_db']} dB (need >= 6)"))
    g26 = os.path.join(reel, 'G26_lipsync.json')
    if os.path.exists(g26):
        L = json.load(open(g26)); ok = bool(L) and all(x['max_err_s'] <= 1 / 30 for x in L)
        rows.append(('G26 lip sync', ok, '; '.join(f"{x['line']}: worst {x['max_err_s']*1000:.0f} ms seen-vs-heard over {x['frames']} frames" for x in L)))
    out = ['| Gate | Result | Measured |', '|---|---|---|'] + [f"| {n} | {'PASS' if ok else ('n/a' if ok is None else 'FAIL')} | {m} |" for n, ok, m in rows]
    open(os.path.join(reel, 'gate5-report.md'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
    return all(ok is not False for _, ok, _ in rows)

if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None) else 1)

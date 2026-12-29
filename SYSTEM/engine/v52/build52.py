"""parallax layers for every still of the plan that is ready; crowds and part-cut subjects stay one plane"""
import sys, os, time; sys.path.insert(0, '/home/claude/v52/code')
import px2
PLANE = set('appian b_sleep b_strip camp_below camp_burn cliffstone consuls corridor cross2 decim_backs demand edge_sea fields fill filmburn garganus gullbeach h_crowd h_line hoofprints hunger loot march_north march_red pass_empty pass_wide path pl_pirates pyre raft retreat roads romans_flee senate shepherds shield_row shields_grass sicily spit splitcamp strait survivors t_road t_vines tens thrace torch_leaves wagon wall_build wall_long informer whisper darkhorse sp_pyre'.split())
import plan52 as P
S = P.build()[0]; N = sorted({getattr(s['shot'], 'n', '') for s in S if type(s['shot']).__name__ == 'Still'} | {getattr(getattr(s['shot'], 'sh', None), 'n', '') for s in S if type(getattr(s['shot'], 'sh', None)).__name__ == 'Still'}); N = [n for n in N if isinstance(n, str) and n]
if __name__ == '__main__':
    while N:
        for n in list(N):
            p = P.UP + n + '.jpg'
            if os.path.exists(p) and time.time() - os.path.getmtime(p) > 3: px2.build(p, None, 'plane' if n in PLANE else None); N.remove(n)
        if N: time.sleep(20)

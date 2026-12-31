"""parallax layers for every still of the plan that is ready; crowds and part-cut subjects stay one plane"""
import sys, os, time; sys.path.insert(0, '/home/claude/v54/code')
import px2
PLANE = set('feast_floor hall_snow gold_heap g_treasury t_gold city_burn horde_ride bells_stop knife_plate gold_ceiling purses riders_grass camp_fires market_shut trap_grass veil_fold b_coin b_flap b_knot b_spill field_after empire_dust const_night burnt_village cups_row cup_macro blade_macro drip page_lamp silk_tent ch_funeral diggers grass_grave sons_fight dirge_fire riders_gather shieldwall hunger_camp pope_meets army_dawn door_night fist_door door_crack bed_alone hand_edge two_cups knife_bread chain_crown ch_scales ch_crown ch_ring erased_page oracle jewel_monster emperor_rings whisper_men wine_answer t_cavalry t_wall veil_floor city_gate'.split())
import plan54 as P
S = P.build()[0]; N = sorted({getattr(s['shot'], 'n', '') for s in S if type(s['shot']).__name__ == 'Still'} | {getattr(getattr(s['shot'], 'sh', None), 'n', '') for s in S if type(getattr(s['shot'], 'sh', None)).__name__ == 'Still'}); N = [n for n in N if isinstance(n, str) and n]
K_ = sys.argv[1:]
if K_: N = N[int(K_[0])::int(K_[1])]
if __name__ == '__main__':
    while N:
        for n in list(N):
            n_ = n; p = P.bgp(n)
            if os.path.exists(p) and time.time() - os.path.getmtime(p) > 3: px2.build(p, None, 'plane' if n in PLANE else None); N.remove(n)
        if N: time.sleep(20)

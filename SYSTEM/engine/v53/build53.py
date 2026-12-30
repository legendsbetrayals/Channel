"""parallax layers for every still of the plan that is ready; crowds and part-cut subjects stay one plane"""
import sys, os, time; sys.path.insert(0, '/home/claude/v53/code')
import px2
PLANE = set('a_bed abbey_ruin a_speech_wide a_trial antlers banner_down bank_faces calendar_wheel charge_empty chess_face christendom closed_door coins commission courtiers_floor cradles crowd_backs crowd_green crowd_lean door_dawn elizabeth_back empty_palace finger_date five_cells four_backs funeral glove_seat greenwich hall_doors hats hem henry_head henry_window indict ink_glow jane_ring king_shadow last_mark last_pearl ledge letter_stack letters_desk letter_back lords_curve lute_floor lute_rain magnifier mist_river more_candle night_barge norfolk_door norris_gate one_dot pawns_fall pearl_hand pearl_open pearl_roll pope_desk prayer_book red_column red_paper ring_off rope royal_box royal_room sacrament seats_red steel_straw straw_boards sword_table t_barge t_letter t_lords t_ribbon t_straw three_objects throne_empty thrones_sun tiltyard tower_wide turn_head two_chairs two_shadows wedding_bells women_sew young_hands scale windowseat arrow_chest george a_wait crom_chapuys chapuys_write'.split())
import plan53 as P
S = P.build()[0]; N = sorted({getattr(s['shot'], 'n', '') for s in S if type(s['shot']).__name__ == 'Still'} | {getattr(getattr(s['shot'], 'sh', None), 'n', '') for s in S if type(getattr(s['shot'], 'sh', None)).__name__ == 'Still'}); N = [n for n in N if isinstance(n, str) and n]
K_ = sys.argv[1:]
if K_: N = N[int(K_[0])::int(K_[1])]
if __name__ == '__main__':
    while N:
        for n in list(N):
            p = P.UP + n + '.jpg'
            if os.path.exists(p) and time.time() - os.path.getmtime(p) > 3: px2.build(p, None, 'plane' if n in PLANE else None); N.remove(n)
        if N: time.sleep(20)

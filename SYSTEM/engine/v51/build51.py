"""parallax layers for every still of the plan that is ready; crowds and part-cut subjects stay one plane"""
import sys, os, time; sys.path.insert(0, '/home/claude/v51/code')
import px2
PLANE = set('am_arrest am_cash am_dates am_list am_ten am_team ar_andre ar_boot ar_break ar_gate ar_hang ar_west ar_letter bs_empty bs_hands1 bs_hands2 bs_room bs_over cab_all cab_thread cab_wide cab_snap drw_fly drw_line drw_one drw_open drw_thread8 drw_two fi_cal fi_dc fu_chairs fu_code fu_early fu_mesa fu_shadow fu_shutter go_boot go_drug go_frost go_nappy go_park go_telegram go_wall ha_book ha_bridge ha_deal ha_diam ha_dust ha_lamps ha_mirror ha_wrong mo_brief mo_crown mo_dinner mo_empty mo_receipt mo_search mo_static mo_type op_chair op_file ow_batt ow_doubt ow_lisbon ow_lock ow_moor ow_morse pe_bench pe_end pe_film pe_follow pe_minox pe_u2 ph_blot ph_five ph_gone ph_istan ph_plane ph_smoke so_dawn so_desk so_stalin tr_boot tr_bridge am_bills am_sold'.split())
import plan51 as P
S = P.build()[0]; N = sorted({getattr(s['shot'], 'n', '') for s in S if type(s['shot']).__name__ == 'Still'} | {getattr(getattr(s['shot'], 'sh', None), 'n', '') for s in S if type(getattr(s['shot'], 'sh', None)).__name__ == 'Still'}); N = [n for n in N if isinstance(n, str) and n]
if __name__ == '__main__':
    while N:
        for n in list(N):
            p = P.UP + n + '.jpg'
            if os.path.exists(p) and time.time() - os.path.getmtime(p) > 3: px2.build(p, None, 'plane' if n in PLANE else None); N.remove(n)
        if N: time.sleep(20)

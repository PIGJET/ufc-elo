"""Import a reviewed official UFC results file while the detailed export lags.

No performance stats are inferred. Existing official event/fight IDs are reused;
subsequent historical ingestion attaches UFC Stats IDs to those same records.
Run: python -m data.ingest.ingest_official_results data/official_results/DATE.json
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import unicodedata

from data.db import init_db, log_provenance


def normalized(name):
    return ''.join(c for c in unicodedata.normalize('NFKD',name).casefold() if c.isalnum())


def import_results(payload, conn):
    events = conn.execute('SELECT * FROM events WHERE ufc_slug=? AND date=?',
                          (payload['ufc_slug'],payload['date'])).fetchall()
    if len(events) != 1:
        raise ValueError('Expected one existing official event with the exact slug and date')
    event_id=events[0]['id']
    fighters={}
    for row in conn.execute('SELECT id,name FROM fighters'):
        fighters.setdefault(normalized(row['name']),[]).append(row['id'])
    def resolve(name, ufcstats_id=None):
        if ufcstats_id is not None:
            row=conn.execute('SELECT id,name FROM fighters WHERE ufcstats_id=?',(ufcstats_id,)).fetchone()
            if row is None or normalized(row['name'])!=normalized(name):
                raise ValueError('Explicit fighter source ID does not match the reviewed name')
            return row['id']
        ids=fighters.get(normalized(name),[])
        if len(ids)!=1:
            raise ValueError(f'Unknown or ambiguous fighter: {name}')
        return ids[0]
    prepared=[]
    seen=set()
    for f in payload['fights']:
        red=resolve(f['red'],f.get('red_ufcstats_id'))
        blue=resolve(f['blue'],f.get('blue_ufcstats_id'))
        result=f.get('result','win')
        if result not in ('win','nc'):
            raise ValueError('Unsupported reviewed result')
        if result=='nc':
            if f.get('winner') is not None or f['method']!='NC':
                raise ValueError('A no contest must have no winner and method NC')
            winner=None
        elif normalized(f['winner'])==normalized(f['red']):
            winner=red
        elif normalized(f['winner'])==normalized(f['blue']):
            winner=blue
        else:
            raise ValueError('Winner is not one of the reviewed fighters')
        pair=frozenset((red,blue))
        if len(pair)!=2 or (result=='win' and winner not in pair) or pair in seen:
            raise ValueError('Invalid or repeated fighter pairing')
        seen.add(pair)
        if not (1 <= f['round'] <= f['scheduled_rounds'] and 0 <= f['time_seconds'] <= 300):
            raise ValueError('Invalid bout duration')
        if f['method']=='NC' and result!='nc':
            raise ValueError('Method NC requires a no-contest result')
        if f['method'] not in ('KO/TKO','SUB','U-DEC','S-DEC','M-DEC','DQ','NC'):
            raise ValueError('Unsupported method')
        if not f['source'].startswith('https://www.ufc.com/news/'):
            raise ValueError('Expected an official UFC results source')
        rows=conn.execute('SELECT * FROM fights WHERE event_id=? AND '
            '((fighter_red_id=? AND fighter_blue_id=?) OR '
            '(fighter_red_id=? AND fighter_blue_id=?))',(event_id,red,blue,blue,red)).fetchall()
        if len(rows)>1:
            raise ValueError('Ambiguous existing fight')
        existing=rows[0] if rows else None
        if existing is not None and existing['result_current'] not in (None,'upcoming'):
            if (existing['result_current'],existing['winner_id'],existing['method'],existing['round'],existing['time_seconds']) != (result,winner,f['method'],f['round'],f['time_seconds']):
                raise ValueError('Published result conflicts with an already completed bout')
            continue
        fields=dict(winner_id=winner,result_original=result,result_current=result,
            method=f['method'],method_detail=f.get('method_detail'),round=f['round'],
            time_seconds=f['time_seconds'],scheduled_rounds=f['scheduled_rounds'],
            weight_class=f['weight_class'],is_main_event=f['is_main_event'],
            card_position=f['card_position'],judge_scores=json.dumps(f['judge_scores']) if f.get('judge_scores') else None)
        prepared.append((red,blue,existing,fields,f['source']))
    with conn:
        for red,blue,existing,fields,source in prepared:
            if existing is None:
                cur=conn.execute('INSERT INTO fights (event_id,fighter_red_id,fighter_blue_id) VALUES (?,?,?)',(event_id,red,blue))
                fight_id=cur.lastrowid
            else:
                fight_id=existing['id']
            assignments=','.join(f'{key}=?' for key in fields)
            conn.execute(f"UPDATE fights SET {assignments},updated_at=datetime('now') WHERE id=?",tuple(fields.values())+(fight_id,))
            for key,value in fields.items():
                if value is not None and (existing is None or existing[key]!=value):
                    log_provenance(conn,'fights',fight_id,key,source,value)
        # Keep profile W/L/D counters consistent with newly completed results.
        for fighter_id in set().union(*seen):
            conn.execute("""UPDATE fighters SET
                wins=(SELECT count(*) FROM fights WHERE winner_id=? AND result_current IN ('win','dq')),
                losses=(SELECT count(*) FROM fights WHERE result_current IN ('win','dq')
                    AND winner_id IS NOT NULL AND winner_id<>? AND (fighter_red_id=? OR fighter_blue_id=?)),
                draws=(SELECT count(*) FROM fights WHERE result_current='draw' AND (fighter_red_id=? OR fighter_blue_id=?))
                WHERE id=?""", (fighter_id,)*7)
        if events[0]['status']!='completed':
            conn.execute("UPDATE events SET status='completed',updated_at=datetime('now') WHERE id=?",(event_id,))
            log_provenance(conn,'events',event_id,'status',payload['event_source'],'completed')
    return {'official_results_imported':len(prepared),'event_id':event_id,
            'performance_stats_imported':0}


def main():
    parser=argparse.ArgumentParser(__doc__)
    parser.add_argument('reviewed_results',type=Path)
    args=parser.parse_args()
    payload=json.loads(args.reviewed_results.read_text(encoding='utf-8'))
    conn=init_db()
    try:
        print(json.dumps(import_results(payload,conn)))
    finally:
        conn.close()


if __name__=='__main__':
    main()

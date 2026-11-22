import pytest

from data.db import init_db
from data.ingest.ingest_historical import find_existing_event,find_existing_fight
from data.ingest.ingest_official_results import import_results


def fixture_db():
    c=init_db(':memory:')
    c.executemany('INSERT INTO fighters(id,name) VALUES (?,?)',[(1,'A'),(2,'B')])
    c.execute("INSERT INTO events(id,name,date,status,ufc_slug) VALUES (1,'Card','2026-11-21','upcoming','card')")
    c.execute("INSERT INTO fights(id,event_id,fighter_red_id,fighter_blue_id,result_current,result_original) VALUES (1,1,1,2,'upcoming','upcoming')")
    c.commit()
    return c


def payload():
    return dict(ufc_slug='card',date='2026-11-21',event_source='https://www.ufc.com/event/card',fights=[dict(red='A',blue='B',winner='B',method='KO/TKO',round=2,time_seconds=298,scheduled_rounds=5,weight_class='Light Heavyweight',is_main_event=1,card_position=1,source='https://www.ufc.com/news/results')])


def test_official_results_reuse_rows_are_idempotent_and_do_not_invent_stats():
    c=fixture_db()
    assert import_results(payload(),c)['official_results_imported']==1
    assert import_results(payload(),c)['official_results_imported']==0
    assert c.execute('SELECT count(*) FROM fights').fetchone()[0]==1
    assert c.execute('SELECT count(*) FROM fight_stats').fetchone()[0]==0
    assert c.execute('SELECT winner_id FROM fights').fetchone()[0]==2
    assert c.execute('SELECT wins FROM fighters WHERE id=2').fetchone()[0]==1
    assert c.execute('SELECT losses FROM fighters WHERE id=1').fetchone()[0]==1
    assert c.execute('SELECT count(*) FROM provenance').fetchone()[0]>0
    assert find_existing_event(c.cursor(),'future-stats-id','2026-11-21')['id']==1
    assert find_existing_fight(c.cursor(),'future-fight-id',1,2,1)['id']==1
    c.close()


def test_invalid_official_results_are_rejected_before_any_write():
    c=fixture_db()
    data=payload()
    bad=dict(data['fights'][0],winner='Unknown')
    data['fights'].append(bad)
    with pytest.raises(ValueError):
        import_results(data,c)
    assert c.execute('SELECT winner_id FROM fights').fetchone()[0] is None
    assert c.execute('SELECT count(*) FROM provenance').fetchone()[0]==0
    c.close()


def test_delayed_export_matching_rejects_ambiguity():
    c=fixture_db()
    c.execute("INSERT INTO events(id,name,date,ufc_slug) VALUES (2,'Other','2026-11-21','other')")
    with pytest.raises(ValueError,match='Ambiguous'):
        find_existing_event(c.cursor(),'new-stats','2026-11-21')
    c.close()

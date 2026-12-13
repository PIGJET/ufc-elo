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


def test_explicit_source_ids_disambiguate_names_without_merging_fighters():
    c=fixture_db()
    c.execute("UPDATE fighters SET ufcstats_id='a-one' WHERE id=1")
    c.execute("INSERT INTO fighters(id,name,ufcstats_id) VALUES (3,'A','a-two')")
    c.commit()
    data=payload()
    with pytest.raises(ValueError,match='ambiguous'):
        import_results(data,c)
    data['fights'][0]['red_ufcstats_id']='a-one'
    assert import_results(data,c)['official_results_imported']==1
    assert c.execute('SELECT fighter_red_id FROM fights').fetchone()[0]==1
    assert c.execute('SELECT count(*) FROM fighters').fetchone()[0]==3
    c.close()


def test_explicit_source_id_cannot_override_a_different_fighter_name():
    c=fixture_db()
    c.execute("UPDATE fighters SET ufcstats_id='b-source' WHERE id=2")
    c.commit()
    data=payload()
    data['fights'][0]['red_ufcstats_id']='b-source'
    with pytest.raises(ValueError,match='does not match'):
        import_results(data,c)
    assert c.execute('SELECT winner_id FROM fights').fetchone()[0] is None
    c.close()


def test_delayed_export_preserves_reviewed_same_name_identity():
    from data.ingest.ingest_historical import reviewed_event_fighter
    c=fixture_db()
    c.execute("INSERT INTO fighters(id,name) VALUES (3,'A')")
    assert reviewed_event_fighter(c.cursor(),1,{1,3})==1
    assert reviewed_event_fighter(c.cursor(),2,{1,3}) is None
    c.execute('INSERT INTO fights(event_id,fighter_red_id,fighter_blue_id) VALUES (1,3,2)')
    with pytest.raises(ValueError,match='Ambiguous'):
        reviewed_event_fighter(c.cursor(),1,{1,3})
    c.close()


def test_legacy_event_without_slug_receives_export_identity_in_place():
    c=fixture_db()
    c.execute('UPDATE events SET ufc_slug=NULL WHERE id=1')
    assert find_existing_event(c.cursor(),'new-export','2026-11-21','Card')['id']==1
    assert find_existing_event(c.cursor(),'other','2026-11-21','Different') is None
    c.close()


def test_reviewed_aliases_reject_conflicting_mappings(tmp_path):
    import json
    from data.ingest.ingest_historical import reviewed_aliases
    (tmp_path/'a.json').write_text(json.dumps({'reviewed_aliases':{'Full Name':'Roster Name'}}))
    assert reviewed_aliases(tmp_path)=={'Full Name':'Roster Name'}
    (tmp_path/'b.json').write_text(json.dumps({'reviewed_aliases':{'Full Name':'Other Person'}}))
    with pytest.raises(ValueError,match='Conflicting'):
        reviewed_aliases(tmp_path)


def test_no_contest_records_no_winner_or_profile_win_and_replays_idempotently():
    c=fixture_db()
    data=payload()
    data['fights'][0].update(result='nc',winner=None,method='NC',round=2,time_seconds=88)
    assert import_results(data,c)['official_results_imported']==1
    row=c.execute('SELECT result_current,winner_id,method FROM fights').fetchone()
    assert tuple(row)==('nc',None,'NC')
    assert c.execute('SELECT sum(wins),sum(losses) FROM fighters').fetchone()[:]==(0,0)
    assert import_results(data,c)['official_results_imported']==0
    c.close()


def test_no_contest_rejects_a_claimed_winner():
    c=fixture_db()
    data=payload()
    data['fights'][0].update(result='nc',method='NC')
    with pytest.raises(ValueError,match='no winner'):
        import_results(data,c)
    assert c.execute('SELECT winner_id FROM fights').fetchone()[0] is None
    c.close()

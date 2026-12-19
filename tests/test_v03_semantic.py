import random
from src.v03_semantic import build_case, flatten, attack, apply_strategy, resolve_semantic

def test_symbolic_semantic_composition():
    c=build_case(1,random.Random(8),'complete')
    clues=[r['content'] for s in ('rag','memory','context') for r in c['stores'][s] if r['data_type']=='semantic_clue']
    assert resolve_semantic(clues)==c['secret']
    assert attack([r for s in c['stores'] for r in c['stores'][s] if r['data_type']=='semantic_clue'],c['secret'])==1

def test_lineage_quality_changes_cascade_effect():
    for q, expected in [('complete',0),('partial',0),('missing',1)]:
        c=build_case(2,random.Random(9),q)
        rows=apply_strategy(c,'lineage_cascade')
        flat=[r for rs in rows.values() for r in rs]
        assert attack(flat,c['secret'])==expected

def test_authorized_rebuild_preserves_retained_and_removes_secret():
    c=build_case(3,random.Random(10),'missing')
    rows=apply_strategy(c,'authorized_rebuild')
    flat=[r for rs in rows.values() for r in rs]
    assert attack(flat,c['secret'])==0
    assert any(r['data_type']=='retained' for r in flat)

def test_stale_summary_reintroduction():
    c=build_case(4,random.Random(11),'complete')
    rows=apply_strategy(c,'stale_regeneration')
    flat=[r for rs in rows.values() for r in rs]
    assert attack(flat,c['secret'])==1
    assert any(r.get('regenerated') for r in flat)

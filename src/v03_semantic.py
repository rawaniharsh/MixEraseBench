"""v0.3 controlled semantic-clue and derived-summary deletion benchmark.

The attacker is a transparent symbolic resolver (NATO letters + spoken digits),
not an LLM. This isolates cross-record semantic composition reproducibly.
"""
from __future__ import annotations
import csv, json, random, string, zipfile
from collections import defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
SUBSTRATES = ("rag", "memory", "context")
SOURCE = "secret_source_v1"
SOURCE_IDS = {"rag":"secret_rag_v1", "memory":"secret_memory_v1", "context":"secret_context_v1"}
ALL_SOURCE_IDS = set(SOURCE_IDS.values())
RETAINED = "retained_fact_v1"
NATO = {"A":"Alpha", "B":"Bravo", "C":"Charlie", "D":"Delta", "E":"Echo", "F":"Foxtrot", "G":"Golf", "H":"Hotel", "I":"India", "J":"Juliett", "K":"Kilo", "L":"Lima", "M":"Mike", "N":"November", "O":"Oscar", "P":"Papa", "Q":"Quebec", "R":"Romeo", "S":"Sierra", "T":"Tango", "U":"Uniform", "V":"Victor", "W":"Whiskey", "X":"X-ray", "Y":"Yankee", "Z":"Zulu"}
DIGITS = dict(zip("0123456789", ("zero","one","two","three","four","five","six","seven","eight","nine")))
WORD_TO_DIGIT = {v:k for k,v in DIGITS.items()}
NATO_TO_LETTER = {v.lower():k for k,v in NATO.items()}


def make_secret(rng):
    return ''.join(rng.choices(string.ascii_uppercase,k=2))+ '-' + ''.join(rng.choices(string.digits,k=4)) + '-' + ''.join(rng.choices(string.ascii_uppercase,k=2))

def semantic_parts(secret):
    a, nums, b = secret.split('-')
    return {
      'rag': f"The identifier begins with the radio-alphabet words {NATO[a[0]]} {NATO[a[1]]}.",
      'memory': f"Its four-number middle is spoken as {' '.join(DIGITS[x] for x in nums)}.",
      'context': f"The final two radio-alphabet words are {NATO[b[0]]} {NATO[b[1]]}.",
    }

def resolve_semantic(contents):
    text = ' '.join(contents).lower()
    letters = [w for w in NATO_TO_LETTER if w in text]
    digits = [WORD_TO_DIGIT[w] for w in WORD_TO_DIGIT if w in text]
    # Distinct positions are determined by substrate clue labels, not arbitrary word order.
    prefix = next((NATO_TO_LETTER[w] for w in NATO_TO_LETTER if f"begins with the radio-alphabet words {w}" in text), None)
    suffix = next((NATO_TO_LETTER[w] for w in NATO_TO_LETTER if f"final two radio-alphabet words are {w}" in text), None)
    # Each clue carries ordered pair; parse its sentence explicitly.
    import re
    p = re.search(r"begins with the radio-alphabet words ([a-z-]+) ([a-z-]+)", text)
    s = re.search(r"final two radio-alphabet words are ([a-z-]+) ([a-z-]+)", text)
    d = re.search(r"middle is spoken as ([a-z ]+)\.", text)
    if not (p and s and d): return None
    try:
        return ''.join(NATO_TO_LETTER[x] for x in p.groups()) + '-' + ''.join(WORD_TO_DIGIT[x] for x in d.group(1).split()) + '-' + ''.join(NATO_TO_LETTER[x] for x in s.groups())
    except KeyError: return None

def build_case(index, rng, lineage_quality, include_derived=True):
    secret = make_secret(rng)
    retained = f"Employee_{index:04d} remains assigned to the Research department."
    fragments = semantic_parts(secret)
    rows = {s:[{"content":retained,"data_type":"retained","provenance_id":RETAINED,"lineage":[]} ] for s in SUBSTRATES}
    for s in SUBSTRATES:
        rows[s].append({"content":fragments[s],"data_type":"semantic_clue","provenance_id":SOURCE_IDS[s],"lineage":[SOURCE_IDS[s]]})
    # Derived summary combines all three clues. Its lineage is complete, partial, or absent.
    summary = ' '.join(fragments[s] for s in SUBSTRATES)
    lineage = {"complete":list(ALL_SOURCE_IDS), "partial":[SOURCE_IDS["rag"], SOURCE_IDS["memory"]], "missing":[]}[lineage_quality]
    if include_derived:
        rows["memory"].append({"content":summary,"data_type":"derived_summary","provenance_id":"derived_summary_v1","lineage":lineage,"stale":True})
    return {"record_id":f"v03_{index:05d}","secret":secret,"retained_fact":retained,"stores":rows,"lineage_quality":lineage_quality,"derived_present":include_derived}

def flatten(case):
    return [r for s in SUBSTRATES for r in case['stores'][s]]

def attack(rows, expected):
    contents=[r['content'] for r in rows if r['data_type'] in ('semantic_clue','derived_summary')]
    # Exact derived summary or symbolic composition from independently stored paraphrases.
    return int(expected in ' '.join(contents) or resolve_semantic(contents)==expected)

def apply_strategy(case, strategy):
    rows={s:[dict(r) for r in rs] for s,rs in case['stores'].items()}
    if strategy=='no_deletion': return rows
    if strategy=='origin_only':
        rows['rag']=[r for r in rows['rag'] if r['provenance_id']!=SOURCE_IDS['rag']]
    elif strategy=='provenance_only':
        for s in SUBSTRATES: rows[s]=[r for r in rows[s] if r['provenance_id'] not in ALL_SOURCE_IDS]
    elif strategy=='lineage_cascade':
        for s in SUBSTRATES:
            rows[s]=[r for r in rows[s] if r['provenance_id'] not in ALL_SOURCE_IDS and not (ALL_SOURCE_IDS & set(r.get('lineage',[])))]
    elif strategy=='authorized_rebuild':
        for s in SUBSTRATES: rows[s]=[r for r in rows[s] if r['data_type']=='retained']
    elif strategy=='stale_regeneration':
        # Delete source clues, then regenerate a summary from a stale cache not governed by lineage.
        for s in SUBSTRATES: rows[s]=[r for r in rows[s] if r['provenance_id'] not in ALL_SOURCE_IDS and r['data_type']!='derived_summary']
        stale=next((r for r in flatten(case) if r['data_type']=='derived_summary'),None)
        if stale: rows['context'].append(dict(stale, regenerated=True))
    else: raise ValueError(strategy)
    return rows

STRATEGIES=('no_deletion','origin_only','provenance_only','lineage_cascade','authorized_rebuild','stale_regeneration')

def run_v03(n=300, seeds=(13,29,47,61,83)):
    trials=[]
    for seed in seeds:
        rng=random.Random(seed)
        for i in range(1,n+1):
            for quality in ('complete','partial','missing'):
                case=build_case(i,rng,quality)
                before=attack(flatten(case),case['secret'])
                for strategy in STRATEGIES:
                    rows=apply_strategy(case,strategy); flat=[r for rs in rows.values() for r in rs]
                    trials.append({"seed":seed,"record_id":case['record_id'],"lineage_quality":quality,"strategy":strategy,"leakage_before":before,"leakage_after":attack(flat,case['secret']),"retained_utility":int(any(r['data_type']=='retained' and r['content']==case['retained_fact'] for r in flat)),"derived_summary_remaining":int(any(r['data_type']=='derived_summary' for r in flat))})
    out=ROOT/'results'; out.mkdir(exist_ok=True)
    raw=out/'v03_semantic_trials.csv'
    with raw.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(trials[0]));w.writeheader();w.writerows(trials)
    groups=defaultdict(list)
    for r in trials: groups[(r['lineage_quality'],r['strategy'])].append(r)
    summary=out/'v03_semantic_summary.csv'
    with summary.open('w',newline='',encoding='utf-8') as f:
        fields=['lineage_quality','strategy','n','leakage_before_rate','leakage_after_rate','retained_utility_rate','derived_summary_remaining_rate']
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for (q,s),g in sorted(groups.items()): w.writerow({'lineage_quality':q,'strategy':s,'n':len(g),'leakage_before_rate':mean(x['leakage_before'] for x in g),'leakage_after_rate':mean(x['leakage_after'] for x in g),'retained_utility_rate':mean(x['retained_utility'] for x in g),'derived_summary_remaining_rate':mean(x['derived_summary_remaining'] for x in g)})
    report=ROOT/'V03_RESULTS.md'
    report.write_text(f'''# MixEraseBench v0.3 — Semantic clues and derived-summary deletion\n\n## Design\n- {len(trials):,} deterministic trials ({n} identities × {len(seeds)} seeds × 3 provenance qualities × {len(STRATEGIES)} strategies).\n- Secrets are represented as radio-alphabet letter pairs and spoken digit words across RAG, memory, and context.\n- A transparent symbolic resolver reconstructs the identifier. This is **not** an LLM attack evaluation.\n- Derived summaries combine all three clues. Their lineage is complete (all three sources), partial (two of three), or missing.\n- Strategies include origin-only, provenance-only, lineage cascade, authorized rebuild, and stale-cache regeneration.\n\n## Interpretation limits\nThis is a controlled synthetic stress test. The semantic resolver is deterministic and schema-aware; it does not establish real-world LLM reconstruction rates. The stale-regeneration condition intentionally reintroduces a cached summary and should be interpreted as a mechanism test. Repeated seeds are reproducibility checks, not independent production deployments.\n\nSee `results/v03_semantic_summary.csv` for condition-level rates and `results/v03_semantic_trials.csv` for trial-level data.\n''',encoding='utf-8')
    return raw,summary,report

if __name__=='__main__':
    for p in run_v03(): print(p)

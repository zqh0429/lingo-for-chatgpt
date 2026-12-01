"""Independent offline reference for v0.1 HLR-inspired rules, not a trained model."""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class Event:
    event_id: str
    session_id: str
    item_id: str
    skill: str
    outcome: str
    time: float  # days on a consistent UTC timeline
    exposure_count: int = 0
    kind: str = 'practice'
    evidence: str = 'test fixture'


def valid_events(events, known_ids):
    """First occurrence of ID AND key; invalid first occurrence also reserves them."""
    seen_ids, seen_keys = set(), set()
    out=[]
    for e in events:
        key=(e.session_id,e.item_id,e.skill)
        unique=e.event_id not in seen_ids and key not in seen_keys
        seen_ids.add(e.event_id); seen_keys.add(key)
        if (unique and e.event_id and e.session_id and e.item_id in known_ids
            and e.skill in ('receptive','productive') and e.outcome in ('correct','incorrect','assisted','exposure')
            and e.kind in ('practice','placement') and math.isfinite(e.time)
            and isinstance(e.exposure_count,int) and e.exposure_count>=0
            and (e.outcome!='exposure' or e.exposure_count>=1) and e.evidence):
            out.append(e)
    return out


def memory(events, item_id, skill, now, target=.85):
    if not 0<target<1: raise ValueError('retention target must be between 0 and 1')
    rows=[e for e in events if e.item_id==item_id and e.skill==skill]
    correct=[e.time for e in rows if e.outcome=='correct']
    c=len(correct); f=sum(e.outcome=='incorrect' for e in rows)
    delayed=sum(b-a>=1 for a,b in zip(correct,correct[1:]))
    h=min(365,max(.25,2**(math.log2(1+c)-.7*math.log2(1+f))))
    last=max(correct) if correct else None
    return dict(correct=c,incorrect=f,assisted=sum(e.outcome=='assisted' for e in rows),exposures=sum(e.exposure_count for e in rows),delayed=delayed,half_life=h,probability=None if last is None else 2**(-max(0,now-last)/h),due=None if last is None else last-h*math.log2(target))


def progress(events,item_id,baseline,now):
    r=memory(events,item_id,'receptive',now); p=memory(events,item_id,'productive',now)
    if r['correct']>=1 and p['correct']>=3 and p['delayed']>=1: return 'mastered'
    if baseline in ('self_reported','verified_receptive','verified_productive'): return 'foundation'
    if any(e.item_id==item_id and e.kind=='practice' for e in events): return 'learning'
    return 'candidate'


def allowed(items,events,stage,cap,now):
    """items: list of (item_id, stage, baseline) in immutable curriculum order."""
    states={i:progress(events,i,b,now) for i,_,b in items}
    slots=max(0,cap-sum(x=='learning' for x in states.values()))
    result={}
    for i,s,b in items:
        state=states[i]
        if state=='candidate':
            if s<=stage and slots>0:
                state='active'; slots-=1
            else: state='locked'
        result[i]=state
    return result

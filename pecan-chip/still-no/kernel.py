"""Small binding to the pinned A0BK candidate package. No upstream writes."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import os,sys,json,sqlite3
L=Path(__file__).resolve().parent
PIN='69b96159048f8fb0ef78db1ca7986f05b1aeac60'
ROOT=Path(os.environ.get('A0BK_ROOT',L.parents[1]/'tools/a0-zsa-kernel'))
sys.path.insert(0,str(ROOT/'src'))
import a0bk_kernel as abk
from a0bk_kernel.models import (GuardDefinition,GuardId,BudgetSnapshot,GrantSnapshot,
                                DecisionEffect,ConsequenceClass)
from a0bk_kernel.canonical import sha256_id,load_bytes_strict
from a0bk_kernel.accounting import ABKLifecycle as State
if abk.__version__!='0.2.0':raise RuntimeError('This profile uses A0BK v0.2.0')
LIMIT='Synthetic owner, fixed amber endpoint, no external execution'
SCOPE='pecan-local-review'
ISSUER='owner-panel'
SCHEMA='amber-lamp-v1'
TAG='504543414e2d454d4245522d31e13124'
def need(ok,reason):
    if not ok:raise ValueError(reason)
def ref(label):return sha256_id(dict(lab=label))
def freeze(v):return sha256_id(v)
def shadow(account,identity,slot,prior,deny=False,known=True,used=False):
    """Only an advisory permit to consider a simulation. Never an actuator grant."""
    stamp=datetime(2026,12,29,tzinfo=timezone.utc)+timedelta(seconds=slot)
    event=ref('review:'+identity)
    evidence=ref('known endpoint:'+identity)
    policy=abk.RouterPolicy(policy_id='one-lamp',policy_version=SCHEMA,
        source_ref=ref('host-policy'),scope=SCOPE,
        guards=[GuardDefinition(guard_id=g,source_ref=ref(g.value),source_version='1',
                    authority_ceiling='advisory only') for g in GuardId],
        allow_external_proposals=False,non_claims=[LIMIT])
    candidate=abk.CandidateProposal(candidate_id=identity,proposed_rank=0,action_id='REVIEW',
        target_ref='amber-simulator',predicted_consequence={'kind':'display one review'},
        meaningful_distinction='Should the new retirement reach review?',
        decision_effects=[DecisionEffect.CANDIDATE],evidence_refs=[evidence],uncertainty='0.0' if known else '1.0',
        action_cost=1,life_cost=0,reversible=True,consequence_class=ConsequenceClass.REVERSIBLE,
        summary_reason='One local review candidate')
    proposal=abk.ProposalPacket(packet_id=identity,root_goal='Honor the local owner decision',
        scoped_goal='Review only a current, eligible lamp request',active_account_ref=account.account_id,
        active_account_version=account.version,observation_ref=identity,observation_hash=identity,
        action_space=['REVIEW'],candidates=[candidate],prior_receipt_refs=[prior],
        candidate_generator_ref=ref(TAG),generated_at=stamp)
    grant=GrantSnapshot(grant_id=ref('shadow-permit:'+identity),issuer_id=ISSUER,
        actor_id='reviewer',purpose='local advisory review only',scope=SCOPE,allowed_action_ids=['REVIEW'],
        allowed_target_refs=['amber-simulator'],valid_from=stamp,valid_until=stamp+timedelta(seconds=1),
        revoked=deny,nonce_ref=event,trust_root_ref=ref('local fixture'))
    control=abk.ControlSnapshot(control_id=ref('snapshot:'+identity+str((deny,known,used))),
        evaluated_at=stamp,active_account_ref=account.account_id,active_account_version=account.version,
        current_observation_hash=identity,available_evidence_refs=[evidence] if known else [],
        available_trace_refs=[prior],budget=BudgetSnapshot(remaining_actions=1,remaining_lives=1,
        remaining_wall_clock_ms=10_000),grant=grant,serial_token_ref=event,
        consumed_serial_token_refs=[event] if used else [],policy=policy)
    result=abk.evaluate_route(abk.RoutingRequest(proposal=proposal,control=control))
    need(result.nonexecution_marker and result.authority=='NONE' and result.effect=='NONE','unexpected authority')
    return result

def opening():
    return abk.open_root('one amber lamp',abk.CutDeclaration(cut_ref=ref('lamp'),
        supplied_by='local fixture',scope=SCOPE,distinction_summary='Retirement and standing refusal',
        witness_refs=(ref('OFFER'),),limitations=(LIMIT,)),limitations=(LIMIT,))

if __name__=='__main__':
    obj=opening()
    for d,k,u in [(0,1,0),(1,1,0),(0,0,0),(0,1,1)]:
        r=shadow(obj.account,ref('e1'),1,obj.cut_receipt.header.receipt_id,bool(d),bool(k),bool(u))
        print(r.route.value,r.reason_codes)

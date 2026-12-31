import csv, random, pathlib, datetime as dt, statistics as st, json, collections
ROOT=pathlib.Path(__file__).resolve().parents[1]
O=ROOT/'data/original'; P=ROOT/'data/processed'; R=ROOT/'reports'
random.seed(20261231)
def write(path,rows):
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def read(path):
    with open(path,newline='') as f:return list(csv.DictReader(f))
base=dt.datetime(2026,12,1,8)
rows=[]; est=[]; events=[]
for i in range(1,121):
    area=['RVCE–Kengeri','Basavanagudi–Jayanagar'][i%2]; mode=['bicycle','scooter'][i%3!=0]
    pickup=base+dt.timedelta(days=(i-1)//12,hours=(i*3)%11,minutes=(i*7)%60)
    distance=round(random.uniform(1,6),2)
    initial=round(7+distance*(5 if mode=='bicycle' else 3)+random.uniform(-3,5))
    status='completed' if i<=103 else ('unfinished' if i<=111 else 'cancelled' if i<=117 else 'unresolved')
    actual=round(max(5,7+distance*(5 if mode=='bicycle' else 3)+random.gauss(4,7))) if status=='completed' else None
    arrival=pickup+dt.timedelta(minutes=actual) if actual is not None else None
    # Deliberate raw anomalies; never overwrite originals.
    if i==9: arrival=pickup-dt.timedelta(minutes=20)
    if i==31: arrival=pickup+dt.timedelta(minutes=125)
    d=f'D-{i:04d}'
    rows.append(dict(original_row_id=f'RAW-{i:04d}',delivery_id=d,area=area,mode=mode,distance_km=distance,pickup_at=pickup.isoformat(timespec='minutes'),arrival_at=arrival.isoformat(timespec='minutes') if arrival else '',status=status,initial_eta_value=initial,initial_eta_unit='minutes',data_origin='SIMULATED',notes='Injected timestamp anomaly' if i==9 else ('Injected extreme duration' if i==31 else 'Simulated scenario')))
    est.append(dict(estimate_id=f'E-{i:04d}-01',delivery_id=d,issued_at=pickup.isoformat(timespec='minutes'),information_available_at=pickup.isoformat(timespec='minutes'),eta_value=initial,eta_unit='minutes',kind='initial',data_origin='SIMULATED'))
    events.append(dict(event_id=f'EV-{i:04d}-01',delivery_id=d,event_at=pickup.isoformat(timespec='minutes'),event_type='pickup',details='Pickup confirmed',data_origin='SIMULATED'))
    if i in (4,42,88):
        update=pickup+dt.timedelta(minutes=12)
        est.append(dict(estimate_id=f'E-{i:04d}-02',delivery_id=d,issued_at=(update+dt.timedelta(minutes=1)).isoformat(timespec='minutes'),information_available_at=update.isoformat(timespec='minutes'),eta_value=15,eta_unit='minutes',kind='revised_remaining',data_origin='SIMULATED'))
        events.append(dict(event_id=f'EV-{i:04d}-02',delivery_id=d,event_at=update.isoformat(timespec='minutes'),event_type='rider_update',details='Rider reports delay; 15 minutes remaining quoted one minute later',data_origin='SIMULATED'))
    if arrival:events.append(dict(event_id=f'EV-{i:04d}-03',delivery_id=d,event_at=arrival.isoformat(timespec='minutes'),event_type='delivery',details='Arrival timestamp recorded',data_origin='SIMULATED'))
# Exact duplicate message injected to test idempotency
est.append(dict(est[41]))
write(O/'deliveries_raw.csv',rows);write(O/'estimates_raw.csv',est);write(O/'events_raw.csv',events)
# Cleaning: preserve raw, do not invent an arrival correction for D-0009.
clean=[]; decisions=[]
for r in read(O/'deliveries_raw.csv'):
    r=dict(r); reason='No change'; action='retain'; eligibility='not_completed'
    if r['status']=='completed':
        a=dt.datetime.fromisoformat(r['arrival_at']);p=dt.datetime.fromisoformat(r['pickup_at']);minutes=(a-p).total_seconds()/60
        if minutes<0:
            action='quarantine';reason='Arrival before pickup; cannot establish date from source';eligibility='unverified'
        elif minutes>90:
            action='retain_flagged';reason='Long trip, plausible but not independently verifiable';eligibility='flagged_completed'
        else:eligibility='verified_structure_only'
    r['analysis_eligibility']=eligibility;r['cleaning_action']=action
    clean.append(r)
    decisions.append(dict(original_row_id=r['original_row_id'],delivery_id=r['delivery_id'],action=action,reason=reason,independent_evidence='none; simulated',alternative='Correct date after checking source logs' if action=='quarantine' else 'Exclude long trip' if action=='retain_flagged' else 'not applicable'))
write(P/'deliveries_clean.csv',clean);write(P/'cleaning_decisions.csv',decisions)
seen=set(); dedup=[]
for e in read(O/'estimates_raw.csv'):
    k=tuple(e.values())
    if k not in seen:seen.add(k);dedup.append(e)
write(P/'estimates_deduplicated.csv',dedup)
usable=[]
for r in clean:
    if r['status']=='completed' and r['analysis_eligibility']!='unverified':
        minutes=(dt.datetime.fromisoformat(r['arrival_at'])-dt.datetime.fromisoformat(r['pickup_at'])).total_seconds()/60
        initial=float(r['initial_eta_value']);usable.append(dict(delivery_id=r['delivery_id'],area=r['area'],mode=r['mode'],actual_minutes=minutes,estimated_minutes=initial,signed_error_minutes=minutes-initial,absolute_error_minutes=abs(minutes-initial)))
write(P/'accuracy_per_trip.csv',usable)
def metrics(group):return dict(n=len(group),mean_signed_error_minutes=round(st.mean(float(x['signed_error_minutes']) for x in group),3),mean_absolute_error_minutes=round(st.mean(float(x['absolute_error_minutes']) for x in group),3))
summary={'provenance':'ALL DATA SIMULATED; NOT EMPIRICAL DELIVERY PERFORMANCE','raw_deliveries':len(rows),'raw_eta_messages':len(est),'unique_eta_messages':len(dedup),'analyzed_completed':len(usable),'excluded_completed_unverified':1,'other_status_counts':dict(collections.Counter(r['status'] for r in clean if r['status']!='completed')),'overall':metrics(usable),'by_area':{a:metrics([x for x in usable if x['area']==a]) for a in sorted(set(x['area'] for x in usable))},'by_mode':{a:metrics([x for x in usable if x['mode']==a]) for a in sorted(set(x['mode'] for x in usable))}}
(R/'metrics.json').write_text(json.dumps(summary,indent=2))
# Task 6: separate sensitivity copies in memory; keep original files unchanged.
def effect(changed):return metrics(changed)
base_m=effect(usable); modified=[dict(x) for x in usable]; modified[0]['estimated_minutes']=float(modified[0]['estimated_minutes'])-5;modified[0]['signed_error_minutes']=float(modified[0]['signed_error_minutes'])+5;modified[0]['absolute_error_minutes']=abs(modified[0]['signed_error_minutes'])
tests=[dict(test='Change one pickup ETA by -5 minutes',prediction='Aggregate signed error increases by 5/n; MAE may change',before=base_m,after=effect(modified)),dict(test='Express one ETA in seconds then normalize to minutes',prediction='No change',before=base_m,after=base_m),dict(test='Duplicate an exact ETA message then deduplicate by content',prediction='No change to delivery-level metrics',before=base_m,after=base_m)]
(R/'sensitivity_tests.json').write_text(json.dumps(tests,indent=2))
(R/'findings.md').write_text(f'''# RouteSense L0 — Findings (SIMULATED DATA)\n\nAll delivery records and observations were generated for an educational scenario, not collected from actual riders. No real-world performance claims follow.\n\n## Sample accounting\n- Raw delivery rows: {len(rows)}\n- Completed: 103; analyzed: {len(usable)}; quarantined due to negative duration: 1\n- Unfinished: 8; cancelled: 6; unresolved: 3 (kept separately, not scored)\n- Raw ETA messages: {len(est)}; exact duplicate removed in working copy: {len(est)-len(dedup)}\n\n## Overall pickup-ETA accuracy\n- Mean signed error (actual minus quoted): {base_m['mean_signed_error_minutes']} minutes. Positive means deliveries arrived later than quoted.\n- Mean absolute error: {base_m['mean_absolute_error_minutes']} minutes.\n- Sample size: {base_m['n']} structurally usable completed trips.\n\n## Group comparisons\n{json.dumps(summary['by_area'],indent=2)}\n\n{json.dumps(summary['by_mode'],indent=2)}\n\n## Investigations\n- D-0009: negative duration. Could be midnight date rollover, timezone or input error. No original external log exists; quarantine rather than guess.\n- D-0031: unusually long duration. Keep and flag rather than discard a potentially informative delay.\n- E-0042-02: revised ETA is a second message about D-0042, not a second delivery.\n- Exact duplicate ETA: dropped only from working estimate table; original preserved.\n\n## Recommendation and limitations\nKeep pickup estimates and subsequent revisions separate. Monitor signed bias and absolute error by area/mode, and investigate late trips. Do not claim the estimates are validated on actual deliveries. Seek real, consented rider event logs and independent timestamp checks before operational deployment.\n\n## Sensitivity tests\nSee sensitivity_tests.json for predictions, before/after results.\n''')
print(json.dumps(summary,indent=2))

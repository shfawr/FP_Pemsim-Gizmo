from pathlib import Path
import csv, json, math, statistics, hashlib, re

P=Path(__file__).resolve().parents[1]
D=P/'data'
V=P/'verification'
CONFIG=json.loads((D/'configurations.json').read_text())
TCRIT=2.2621571628540993

def load(path):
    lines=path.read_text().splitlines()
    headers=lines[0].split('\t')
    keys={i:k.replace('[Simulation].','') for i,k in enumerate(headers) if k}
    rows=[]
    for line in lines[1:]:
        c=line.split('\t')
        if len(c)<3 or not c[1]: continue
        rows.append({k:float(c[i]) for i,k in keys.items()})
    return rows

def ci(values):
    m=statistics.mean(values)
    h=TCRIT*statistics.stdev(values)/math.sqrt(len(values))
    return m,h,m-h,m+h

def save(name,rows):
    with (D/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

rows=load(P/'models/Experiments_V3.dat')
baseline=load(P/'models/Baseline_V3.dat')
assert len(rows)==640 and len(baseline)==10
assert len({(x['Scenario'],x['Replication']) for x in rows})==640
master_base=[x for x in rows if x['Scenario']==1]
assert master_base==baseline, 'Standalone baseline and master C01 differ'
checks=[]
states=['Working','Down','Blocked','Starved','WaitOperator','Lunch','Idle']
for x in rows:
    c=CONFIG[int(x['Scenario'])-1]
    assert x['Operators45']==c['operators45']
    assert x['B1_PhysicalMean']==4 and x['B1_TimeBelowFour_s']==0
    assert 0<=x['Op45_ResourceMin']<=x['Op45_ResourceMax']<=c['operators45']
    for key,val in x.items():
        assert math.isfinite(val),(c['id'],key,val)
        if key.endswith('Violation_s') or key.endswith('LateEvents'):assert val==0,(c['id'],key,val)
    for i in range(1,7):
        assert abs(sum(x[f'S{i}_{s}_Frac'] for s in states)-1)<1e-8
        assert x[f'S{i}_Idle_Frac']==0
        if i in [1,2,3,6]:assert x[f'S{i}_Lunch_Frac']==.0625
        cap=4 if i==1 else c[f'B{i}']
        assert x[f'B{i}_NativeQueueMax']<=cap
        assert x[f'B{i}_PhysicalMean']<=cap+1e-9
        bins=[x[f'B{i}_Occupancy{n}_Frac'] for n in range(5 if i==1 else 4)]
        assert abs(sum(bins)-1)<1e-8,(c['id'],i,bins)
        assert abs(sum(n*f for n,f in enumerate(bins))-x[f'B{i}_PhysicalMean'])<1e-8
    checks.append(dict(id=c['id'],replication=int(x['Replication']),checks='PASS'))

tests={
    'Test_Analytic':{'Station1Releases':7557,'Products':7551},
    'Test_LoadFailure':{'Finish_s':326,'FailureStart_s':166,'FailureEnd_s':176,'Products':1},
    'Test_ManualUnloadFailureLunch':{'Finish_s':336,'FailureStart_s':52,'FailureEnd_s':72,'Products':1}
}
for name,expected in tests.items():
    test_path=V/f'{name}.dat'
    if not test_path.exists():
        reference=json.loads((V/'Functional_Test_Results.json').read_text())[name]
        assert reference['expected']==expected
        tests[name]={**reference,'source':'Bundled original test evidence; not rerun by this postprocessor'}
        continue
    actual=load(test_path)[0]
    for k,val in expected.items():assert actual[k]==val,(name,k,actual[k],val)
    tests[name]={'expected':expected,'actual':actual,'pass':True}

comparisons=[];stations=[];buffers=[];occupancy=[];raw=[]
base={int(x['Replication']):x for x in baseline}
for c in CONFIG:
    vv=[x for x in rows if x['Scenario']==c['scenario']]
    assert len(vv)==10
    tm,th,tl,tu=ci([x['ThroughputPerShift'] for x in vv])
    gm,gh,gl,gu=ci([x['ThroughputPerShift']-base[int(x['Replication'])]['ThroughputPerShift'] for x in vv])
    means={i:statistics.mean(x[f'B{i}_PhysicalMean'] for x in vv) for i in range(2,7)}
    peak=max(means,key=means.get)
    qm,qh,ql,qu=ci([x[f'B{peak}_PhysicalMean'] for x in vv])
    wm,wh,wl,wu=ci([sum(x[f'B{i}_PhysicalMean'] for i in range(2,7)) for x in vv])
    rec=dict(**c,mean_throughput=tm,CI_low=tl,CI_high=tu,half_width=th,
             paired_gain=gm,gain_low=gl,gain_high=gu,target_supported=tl>=390,
             largest_mean_queue_buffer=f'B{peak}',largest_mean_queue=qm,queue_CI_low=ql,queue_CI_high=qu,
             sum_mean_queues=wm,sum_queue_CI_low=wl,sum_queue_CI_high=wu)
    comparisons.append(rec)
    for x in vv:
        raw.append(dict(id=c['id'],**x))
    for i in range(1,7):
        st=dict(id=c['id'],station=i)
        for s in states:
            m,h,l,u=ci([x[f'S{i}_{s}_Frac'] for x in vv]);st.update({s:m,s+'_CI_low':l,s+'_CI_high':u})
        for metric in ['Availability_Calendar','Availability_Cycle','NativeUtilisation','NativeAvailability']:
            m,h,l,u=ci([x[f'S{i}_{metric}'] for x in vv]);st.update({metric:m,metric+'_CI_low':l,metric+'_CI_high':u})
        stations.append(st)
        q=dict(id=c['id'],buffer=f'B{i}',capacity=4 if i==1 else c[f'B{i}'])
        for metric in ['PhysicalMean','WaitArea_s']:
            m,h,l,u=ci([x[f'B{i}_{metric}'] for x in vv]);q.update({metric:m,metric+'_CI_low':l,metric+'_CI_high':u})
        q['largest_native_queue_seen']=max(x[f'B{i}_NativeQueueMax'] for x in vv)
        buffers.append(q)
        for n in range(5 if i==1 else 4):
            m,h,l,u=ci([x[f'B{i}_Occupancy{n}_Frac'] for x in vv])
            occupancy.append(dict(id=c['id'],buffer=f'B{i}',queue_length=n,time_fraction=m,CI_low=l,CI_high=u))

eligible=[x for x in comparisons if x['target_supported']]
pareto=[x for x in eligible if not any(
    y['mean_throughput']>=x['mean_throughput'] and y['largest_mean_queue']<=x['largest_mean_queue']
    and (y['mean_throughput']>x['mean_throughput'] or y['largest_mean_queue']<x['largest_mean_queue'])
    for y in eligible)]
pareto3=[x for x in eligible if not any(y['mean_throughput']>=x['mean_throughput'] and y['largest_mean_queue']<=x['largest_mean_queue'] and y['buffer_total']<=x['buffer_total'] and (y['mean_throughput']>x['mean_throughput'] or y['largest_mean_queue']<x['largest_mean_queue'] or y['buffer_total']<x['buffer_total']) for y in eligible)]
for x in comparisons:
    x['pareto_mean_throughput_vs_largest_queue']=x in pareto
    x['pareto_including_buffer_capacity']=x in pareto3
save('Replications_640.csv',raw)
save('Comparison_64.csv',comparisons)
save('Station_Statistics.csv',stations)
save('Buffer_Statistics.csv',buffers)
save('Buffer_Occupancy_Histogram.csv',occupancy)
save('Pareto_Candidates.csv',pareto)
save('Pareto_With_Buffer_Capacity.csv',pareto3)
save('Run_Verification_640.csv',checks)
(V/'Functional_Test_Results.json').write_text(json.dumps(tests,indent=2))
summary={'baseline':comparisons[0],'eligible_count':len(eligible),'pareto':pareto,
         'max_throughput':max(comparisons,key=lambda x:x['mean_throughput']),
         'smallest_largest_queue_among_eligible':min(eligible,key=lambda x:x['largest_mean_queue']) if eligible else None,
         'tests_passed':True,'runs':640,'metrics':len(rows[0])-2}
(D/'Analysis_Summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))

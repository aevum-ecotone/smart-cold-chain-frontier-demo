#!/usr/bin/env python3
"""Independent reference oracle for cold-chain records. Does not call generator/agent."""
import argparse,csv,json,collections,hashlib
from pathlib import Path
from datetime import datetime,timedelta,timezone
import pyarrow.parquet as pq

def rows(path):
    with path.open(encoding='utf-8',newline='') as f:yield from csv.DictReader(f)
def run(data,evidence):
    evidence.mkdir(parents=True,exist_ok=True)
    m=json.loads((data/'generator_manifest.json').read_text())
    known={};checks=[]
    def log(name,expected,actual):
        checks.append(dict(rule=name,expected=expected,actual=actual,status='PASS' if expected==actual else 'FAIL',failure_reason='' if expected==actual else 'Mismatch'))
    for table,field in [('suppliers','supplier_id'),('customers','customer_id'),('products','product_id'),('batches','batch_id'),('nodes','node_id'),('vehicles','vehicle_id'),('sensors','sensor_id')]:
        values=list(rows(data/f'{table}.csv'));ids=[r[field] for r in values]
        log(f'{table} unique PK',len(ids),len(set(ids)));known[table]={r[field]:r for r in values};log(f'{table} manifest count',m['tables'][table],len(ids))
    log('batches product/supplier foreign keys',0,sum(r['product_id'] not in known['products'] or r['supplier_id'] not in known['suppliers'] for r in known['batches'].values()))
    log('sensors vehicle foreign keys',0,sum(r['vehicle_id'] not in known['vehicles'] for r in known['sensors'].values()))
    ships={};bad_fk=bad_time=0;scenarios=collections.Counter()
    for s in rows(data/'shipments.csv'):
        bad_fk+=int(s['batch_id'] not in known['batches'] or s['vehicle_id'] not in known['vehicles'] or s['customer_id'] not in known['customers'] or s['origin_node_id'] not in known['nodes'] or s['destination_node_id'] not in known['nodes'])
        d,p,a=[datetime.strptime(s[k],'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc) for k in ['depart_utc','planned_arrival_utc','actual_arrival_utc']]
        bad_time+=int(not (d<p and d<a));ships[s['shipment_id']]=s;scenarios[s['scenario']]+=1
    log('shipments unique PK',m['shipments'],len(ships));log('shipments FK errors',0,bad_fk);log('shipments invalid chronology',0,bad_time)
    for k,v in m['scenario_counts'].items():log('scenario '+k,v,scenarios[k])
    link_ids=set();link_fk=0;links=0;batches=set()
    for b in rows(data/'shipment_batches.csv'):
        links+=1;link_ids.add(b['shipment_batch_id']);link_fk+=int(b['shipment_id'] not in ships or b['batch_id'] not in known['batches']);batches.add(b['batch_id'])
    log('shipment_batches count',m['shipment_batch_links'],links);log('shipment_batches unique PK',links,len(link_ids));log('shipment_batches FK errors',0,link_fk)
    types=collections.Counter();event_ids=set();event_fk=event_bad_time=0
    for e in rows(data/'events.csv'):
        event_ids.add(e['event_id']);types[e['event_type']]+=1;s=ships.get(e['shipment_id'])
        event_fk+=int(s is None or (s and e['sensor_id'] not in known['sensors']))
        if s:event_bad_time+=int(not(s['depart_utc']<=e['event_utc']<=s['actual_arrival_utc']))
    log('events count',m['events'],sum(types.values()));log('events unique PK',m['events'],len(event_ids));log('events FK errors',0,event_fk);log('events invalid chronology',0,event_bad_time)
    nreading=bad_read_fk=bad_read_time=duplicate=out_count=0;last_id=-1;out_ships=set();by_ship=collections.Counter();last_time={}
    for batch in pq.ParquetFile(data/'temperature_readings.parquet').iter_batches(batch_size=65536):
        for r in batch.to_pylist():
            nreading+=1;rid=r['reading_id'];duplicate+=int(rid<=last_id);last_id=rid
            sid=r['shipment_id'];s=ships.get(sid);sensor=r['sensor_id']
            bad_read_fk+=int(not s or sensor not in known['sensors'] or (s and known['sensors'][sensor]['vehicle_id']!=s['vehicle_id']))
            if not s:continue
            start=datetime.strptime(s['depart_utc'],'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
            ts=r['reading_utc'];bad_read_time+=int(not(start<=ts<start+timedelta(hours=24)))
            if sid in last_time:bad_read_time+=int(ts<=last_time[sid])
            last_time[sid]=ts;by_ship[sid]+=1
            if not float(s['min_temp_c'])<=r['temperature_c']<=float(s['max_temp_c']):out_count+=1;out_ships.add(sid)
    log('readings row count',m['readings'],nreading);log('reading IDs strictly increasing, unique',0,duplicate);log('reading foreign key and sensor-to-vehicle',0,bad_read_fk);log('reading timestamp sequence',0,bad_read_time)
    expected_readings=sum(72 if s['scenario'] in ('missing_readings','combined') else 96 for s in ships.values())
    expected_out=sum(10 if s['scenario']=='combined' else 24 if s['scenario']=='temp_excursion' else 0 for s in ships.values())
    gaps=sum(n<96 for n in by_ship.values());late=sum(s['actual_arrival_utc']>s['planned_arrival_utc'] for s in ships.values())
    log('independent expected reading count',expected_readings,nreading);log('independent out of range values',expected_out,out_count)
    log('independent flagged shipments',scenarios['combined']+scenarios['temp_excursion'],len(out_ships));log('independent gap shipments',scenarios['missing_readings']+scenarios['combined'],gaps);log('independent delayed shipments',scenarios['delay']+scenarios['combined'],late)
    expected_events={'dispatched':len(ships),'delivered':len(ships),'temperature_excursion':len(out_ships),'sensor_gap':gaps,'arrival_delay':late}
    for k,v in expected_events.items():log('event count '+k,v,types[k])
    truth=dict(shipment_count=len(ships),temperature_reading_count=nreading,event_count=sum(types.values()),out_of_range_reading_count=out_count,shipments_with_out_of_range=len(out_ships),shipments_with_sensor_gap=gaps,delayed_shipments=late,batches_linked_to_shipments=len(batches),scenario_counts=dict(scenarios),event_types=dict(types),total_rows=sum(m['tables'].values())+len(ships)+links+sum(types.values())+nreading)
    (evidence/'ground_truth.json').write_text(json.dumps(truth,ensure_ascii=False,indent=2)+'\n')
    with (evidence/'quality_checks.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['rule','expected','actual','status','failure_reason']);w.writeheader();w.writerows(checks)
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(data.iterdir()) if p.is_file()}
    (evidence/'sha256.json').write_text(json.dumps(hashes,indent=2)+'\n')
    passed=sum(x['status']=='PASS' for x in checks)
    summary=dict(check_count=len(checks),passed=passed,failed=len(checks)-passed,ground_truth=truth)
    (evidence/'test_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False))
    if passed!=len(checks):raise SystemExit(1)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('data'));p.add_argument('--evidence',type=Path,default=Path('evidence'));a=p.parse_args();run(a.data,a.evidence)

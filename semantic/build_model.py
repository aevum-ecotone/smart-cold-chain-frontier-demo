#!/usr/bin/env python3
"""Generate a TMSL model.bim for Power BI Import mode from semantic/model_contract.json.
Does not deploy, authenticate or validate remote model engine. Requires tenant SQL endpoint.
"""
import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def build(contract,server,database):
    tables=[]
    for name,spec in contract['tables'].items():
        cols=[dict(name=k,dataType={'string':'string','double':'double','int64':'int64','datetime':'dateTime'}[v],sourceColumn=k,type='data') for k,v in spec['columns'].items()]
        sql='SELECT '+', '.join('['+c+']' for c in spec['columns'])+' FROM [dbo].['+spec['source']+']'
        expr=['let',f'  Source = Sql.Database("{server}", "{database}"),',f'  Rows = Value.NativeQuery(Source, "{sql}", null, [EnableFolding=true])','in','  Rows']
        tables.append(dict(name=name,columns=cols,partitions=[dict(name=name+'-Import',mode='import',source=dict(type='m',expression=expr))]))
    next(t for t in tables if t['name']==contract['measure_table'])['measures']=[dict(name=k,expression=v,formatString=('0.00%' if 'Rate' in k or 'Completeness' in k else '#,0')) for k,v in contract['measures'].items()]
    relationships=[dict(name='relationship_'+str(i),fromTable=r['to_table'],fromColumn=r['to_column'],toTable=r['from_table'],toColumn=r['from_column'],isActive=r['active'],crossFilteringBehavior='oneDirection') for i,r in enumerate(contract['relationships'],1)]
    return dict(compatibilityLevel=1600,model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',tables=tables,relationships=relationships))

def main():
    p=argparse.ArgumentParser();p.add_argument('--server',required=True);p.add_argument('--database',required=True);p.add_argument('--out',type=Path,default=ROOT/'model.bim');a=p.parse_args()
    assert all(c not in a.server+a.database for c in ['"','\r','\n'])
    spec=json.loads((ROOT/'model_contract.json').read_text());a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(build(spec,a.server,a.database),ensure_ascii=False,indent=2)+'\n')
    print('Generated',a.out,'; model deployment and refresh NOT RUN')
if __name__=='__main__':main()

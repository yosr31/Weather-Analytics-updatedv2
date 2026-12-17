from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import csv, io, json, random
from data_validator import normalize_csv
from benchmark_runner import benchmark, ROOT

app=FastAPI(title='Weather Analytics Benchmark',version='1.0.0')
FRONT=ROOT/'frontend'; DATA=ROOT/'datasets'; DATA.mkdir(exist_ok=True)
CURRENT=DATA/'validated_weather.csv'; META=DATA/'validation_report.json'
app.mount('/assets',StaticFiles(directory=FRONT),name='assets')

def ensure_sample():
    sample=DATA/'sample_weather.csv'
    if not sample.exists():
        random.seed(42)
        with sample.open('w',newline='',encoding='utf-8') as f:
            w=csv.writer(f);w.writerow(['date','city','temp_c','humidity_pct','wind_kmh','precip_mm'])
            cities=['Cairo','Alexandria','Giza','Aswan','Mansoura','Luxor']
            from datetime import datetime,timedelta
            start=datetime(2024,1,1)
            for i in range(20000):
                d=start+timedelta(hours=i)
                temp=round(21+10*__import__('math').sin(i/180)+random.uniform(-5,5),2)
                w.writerow([d.isoformat(timespec='minutes'),cities[i%len(cities)],temp,round(random.uniform(20,95),2),round(random.uniform(0,45),2),round(max(0,random.gauss(0.8,1.7)),2)])
        normalize_csv(sample.read_bytes(),str(CURRENT)); META.write_text(json.dumps({'valid_rows':20000,'rejected_rows':0,'imputed_values':0,'errors':[],'columns':['date','city','temp_c','humidity_pct','wind_kmh','precip_mm']},indent=2))
    elif not CURRENT.exists(): normalize_csv(sample.read_bytes(),str(CURRENT))
ensure_sample()

@app.get('/')
def home(): return FileResponse(FRONT/'index.html')
@app.get('/api/status')
def status():
    report=json.loads(META.read_text()) if META.exists() else None
    return {'ready':CURRENT.exists(),'dataset':CURRENT.name,'report':report}
@app.post('/api/upload')
async def upload(file:UploadFile=File(...)):
    if not file.filename.lower().endswith('.csv'): raise HTTPException(400,'Please upload a .csv file.')
    raw=await file.read()
    if len(raw)>100*1024*1024: raise HTTPException(413,'Dataset exceeds the 100 MB upload limit.')
    try: report=normalize_csv(raw,str(CURRENT))
    except ValueError as e: raise HTTPException(422,str(e))
    META.write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report
@app.get('/api/preview')
def preview(limit:int=20):
    if not CURRENT.exists(): raise HTTPException(404,'Upload a dataset first.')
    with CURRENT.open(encoding='utf-8',newline='') as f:
        r=csv.DictReader(f); rows=[]
        for i,row in enumerate(r):
            if i>=max(1,min(limit,200)): break
            rows.append(row)
    return {'columns':['date','city','temp_c','humidity_pct','wind_kmh','precip_mm'],'rows':rows,'total_rows':sum(1 for _ in CURRENT.open(encoding='utf-8'))-1}
@app.post('/api/benchmark')
def run_benchmark(payload:dict|None=None):
    payload=payload or {}; counts=payload.get('thread_counts',[2,4]); repeats=payload.get('repeats',3)
    if not isinstance(counts,list) or not counts or any(not isinstance(x,int) or x<2 or x>64 for x in counts): raise HTTPException(400,'Thread counts must be integers from 2 to 64.')
    if not isinstance(repeats,int) or repeats<1 or repeats>10: raise HTTPException(400,'Repeats must be from 1 to 10.')
    try: return benchmark(CURRENT,tuple(sorted(set(counts))),repeats)
    except Exception as e: raise HTTPException(500,str(e))
@app.get('/api/results')
def results():
    p=ROOT/'results/latest_benchmark.json'
    if not p.exists(): raise HTTPException(404,'No benchmark results yet.')
    return json.loads(p.read_text())
@app.get('/api/download/canonical')
def download_canonical(): return FileResponse(CURRENT,filename='validated_weather.csv',media_type='text/csv')
@app.get('/api/download/results')
def download_results():
    p=ROOT/'results/latest_benchmark.json'
    if not p.exists(): raise HTTPException(404,'No results yet.')
    return FileResponse(p,filename='benchmark_results.json',media_type='application/json')

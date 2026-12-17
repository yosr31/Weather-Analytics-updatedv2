import json, os, subprocess, time
from statistics import median
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/'results'; RESULTS.mkdir(exist_ok=True)
KEYS=['count','temp_sum','temp_min','temp_max','humidity_sum','wind_sum','rain_sum','hot_count','rainy_count']

def compile_all():
    cmds=[(['javac','-d',str(ROOT/'benchmarks'),str(ROOT/'java/sequential/WeatherSequential.java')]),
          (['javac','-d',str(ROOT/'benchmarks'),str(ROOT/'java/multithreaded/WeatherParallel.java')]),
          (['gcc','-O2','-std=c11',str(ROOT/'c/sequential/weather_sequential.c'),'-o',str(ROOT/'benchmarks/weather_sequential'),'-lm']),
          (['gcc','-O2','-std=c11','-pthread',str(ROOT/'c/pthreads/weather_pthreads.c'),'-o',str(ROOT/'benchmarks/weather_pthreads'),'-lm'])]
    for cmd in cmds:
        p=subprocess.run(cmd,capture_output=True,text=True,cwd=ROOT)
        if p.returncode: raise RuntimeError('Build failed: '+p.stderr[-3000:])

def run(cmd):
    p=subprocess.run(cmd,capture_output=True,text=True,cwd=ROOT,timeout=300)
    if p.returncode: raise RuntimeError(f'Command failed ({p.returncode}): {p.stderr[-2000:]}')
    out={}
    for line in p.stdout.splitlines():
        if '=' in line:
            k,v=line.split('=',1)
            if k in KEYS or k in ('time_ns','serial_ns'): out[k]=int(v)
    if any(k not in out for k in KEYS+['time_ns']): raise RuntimeError('Benchmark returned incomplete output: '+p.stdout)
    return out

def benchmark(dataset, thread_counts=(2,4), repeats=3):
    compile_all(); runs=[]
    cp=str(ROOT/'benchmarks'); d=str(dataset)
    seq={'Java':['java','-cp',cp,'WeatherSequential',d],'C':[cp+'/weather_sequential',d]}
    par={'Java':['java','-cp',cp,'WeatherParallel',d],'C':[cp+'/weather_pthreads',d]}
    ref=None; base={}; frac={}
    def measure(cmd):
        nonlocal ref
        out=[run(cmd) for _ in range(repeats)]
        for o in out:
            stats={k:o[k] for k in KEYS}; ref=ref or stats
            if stats!=ref: raise RuntimeError('Output differs from sequential reference: '+' '.join(cmd))
        return out
    for lang in seq:
        out=measure(seq[lang]); samples=[o['time_ns'] for o in out]; base[lang]=median(samples)
        runs.append({'language':lang,'mode':'Sequential','threads':1,'time_ns':base[lang],'samples_ns':samples,'stats':ref,'correct':True})
        # Serial (file reading) share, measured with one worker thread, independent of speedup.
        frac[lang]=median([o['serial_ns']/o['time_ns'] for o in measure(par[lang]+['1'])])
    for n in thread_counts:
        for lang in par:
            samples=[o['time_ns'] for o in measure(par[lang]+[str(n)])]; t=median(samples)
            speed=base[lang]/t; f=frac[lang]
            runs.append({'language':lang,'mode':'Multithreaded','threads':n,'time_ns':t,'samples_ns':samples,'speedup':speed,
                         'efficiency_pct':speed/n*100,'stats':ref,'correct':True,
                         'amdahl_serial_fraction_estimate':f,'amdahl_theoretical_speedup':1/(f+(1-f)/n)})
    result={'dataset':Path(dataset).name,'created_at':time.strftime('%Y-%m-%dT%H:%M:%S'),'repeats':repeats,'logical_cpus':os.cpu_count(),
            'thread_counts':list(thread_counts),'correctness':'PASS','runs':runs,
            'methodology':'Median elapsed wall-clock nanoseconds; same canonical CSV; Java and C outputs checked against sequential reference.'}
    (RESULTS/'latest_benchmark.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    return result

import os,time,sys,json,resource
from streamlit.testing.v1 import AppTest
sys.path.insert(0,os.getcwd())
a=AppTest.from_file(os.path.abspath('streamlit_app.py'),default_timeout=240)
def run(label):
 t=time.perf_counter();a.run();elapsed=time.perf_counter()-t
 assert not a.exception and not a.error,(a.exception,a.error)
 print(label,round(elapsed,4),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,','.join(x for x in ['plotly.express','engine','document_pipeline','sklearn','pandas'] if x in sys.modules),len(a.get('plotly_chart')),flush=True)
def click(s):
 next(w for w in a.button if w.label==s).click();run(s)
run('home')
click('Cluster documents')
click('Load bundled mixed-document demo archive')
click('Run clustering and matched baseline')
for i in range(3):run('repeat')

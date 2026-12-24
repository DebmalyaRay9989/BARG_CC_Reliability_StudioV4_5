"""Exercise the fast path and make deferred cost regressions visible."""
import sys
from streamlit.testing.v1 import AppTest
a=AppTest.from_file('streamlit_app.py',default_timeout=240).run()
def ok():
    assert not a.exception and not a.error,(a.exception,a.error)
def click(name):
    next(w for w in a.button if w.label==name).click().run()
    ok()
ok()
assert not {'engine','document_pipeline','plotly.express','sklearn'}.intersection(sys.modules)
click('Focus')
assert a.session_state.page_size==10 and a.session_state.density=='Compact'
click('Roomy')
assert a.session_state.page_size==25 and a.session_state.density=='Comfortable'
click('Cluster documents')
assert not {'engine','document_pipeline','plotly.express','sklearn'}.intersection(sys.modules)
a.sidebar.radio[0].set_value('Home').run()
click('Run 18-document demo')
r=a.session_state.cluster_result
assert len(r['details'])==18 and r['profile']=='Research'
assert not a.get('plotly_chart') and 'projection' not in r
assert 'plotly.express' not in sys.modules
print('PASS display presets, deferred imports, single-action Research run and chart deferral',flush=True)
click('Audit one-refit stability')
from insights import summary,audit_note
d=a.session_state.doc_audit
assert 'Slider changed' in audit_note(d,.2,.1)
s=summary(r,d,.1)
assert 'Overall coverage' in s and all(f not in s for f in r['details'].filename)
assert 'No completed audit' in summary(r,None,None)
click('Run seed-sensitivity audit')
assert a.session_state.seed_audit is not None
a.sidebar.radio[0].set_value('Home').run()
assert not any(w.label=='Run 18-document demo' for w in a.button)
click('Resume last document run')
assert a.session_state.cluster_result is r
print('PASS audit warning, aggregate report, seed sensitivity and protected resume')

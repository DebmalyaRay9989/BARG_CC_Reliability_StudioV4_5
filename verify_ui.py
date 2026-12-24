from streamlit.testing.v1 import AppTest
a=AppTest.from_file('streamlit_app.py',default_timeout=120).run()
def check():
    assert not a.exception and not a.error,(a.exception,a.error)
def button(label):
    next(b for b in a.button if b.label==label).click().run()
    check()
def pick(label,value):
    next(b for b in a.selectbox if b.label==label).set_value(value).run()
    check()
check()
pick('Spacing','Compact')
pick('Documents per page',10)
pick('PCA and keywords','Always show')
button('Reset view')
assert a.session_state['page_size']==25 and a.session_state['density']=='Comfortable'
button('Cluster documents')
button('Load bundled mixed-document demo archive')
button('Run clustering and matched baseline')
assert 'projection' not in a.session_state['cluster_result']
button('Pin this run for comparison')
next(i for i in a.number_input if i.label=='Maximum K').set_value(5).run()
button('Run clustering and matched baseline')
assert a.session_state['cluster_result']['reused_fits']==3
assert any('ARI' in m.label for m in a.metric)
next(t for t in a.toggle if 'PCA' in t.label).set_value(True).run()
check()
assert a.session_state['cluster_result']['keywords']
a.text_input[0].set_value('missing_record_975332').run()
check()
button('Clear session data')
assert 'fit_cache' not in a.session_state and 'records' not in a.session_state
print('PASS preferences, reset, home navigation, lazy PCA, pin, incremental fit, search and session clear')

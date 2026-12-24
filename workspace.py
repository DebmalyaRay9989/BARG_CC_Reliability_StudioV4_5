"""Navigation, view preferences and public demo. Keep startup independent of the ML engine."""
from pathlib import Path
import csv
import json
import streamlit as st
from studio_theme import PALETTES, css_variables

ROOT=Path(__file__).resolve().parent
PAGES=['Home','01 · Results','02 · Bounded gate lab','03 · Document features','04 · Diagnostics','05 · Archive upload & clustering','06 · View-loss certification','07 · Research & provenance']
DEFAULTS=dict(studio_palette=next(iter(PALETTES)),density='Comfortable',detail_mode='On demand',page_size=25)
def go(index):
    st.session_state['workspace']=PAGES[index]

def reset():
    st.session_state.update(DEFAULTS)
    st.session_state['pref_revision']=st.session_state.get('pref_revision',0)+1

def restore(key):
    upload=st.session_state.get(key)
    if not upload:
        return
    try:
        if upload.size>2048:
            raise ValueError()
        obj=json.loads(upload.getvalue())
        choices=dict(studio_palette=list(PALETTES),density=['Comfortable','Compact'],detail_mode=['On demand','Always show'],page_size=[10,25,50,100])
        if not isinstance(obj,dict) or set(obj)!=set(choices) or any(type(obj[k]) is not type(v[0]) or obj[k] not in v for k,v in choices.items()):
            raise ValueError()
        st.session_state.update(obj)
        st.session_state['pref_msg']='Preferences restored'
    except (ValueError,TypeError,RecursionError):
        st.session_state['pref_msg']='Invalid preferences file. Settings unchanged.'

@st.cache_data(max_entries=2,show_spinner=False)
def style(mtime):
    return (ROOT/'assets/streamlit_theme.css').read_text(encoding='utf8')

def navigation():
    state=st.session_state
    for k,v in DEFAULTS.items():
        state.setdefault(k,v)
    with st.sidebar:
        st.markdown('<div class="wordmark"><b>◈</b> BARG-CC <small>4.1</small></div>',unsafe_allow_html=True)
        page=st.radio('Workspace',PAGES,key='workspace')
        st.caption('DISPLAY')
        st.selectbox('Appearance',list(PALETTES),key='studio_palette')
        with st.expander('Customize view'):
            a,b=st.columns(2)
            a.button('Focus',on_click=preset,args=(True,),help='Compact spacing, ten rows, charts on demand')
            b.button('Roomy',on_click=preset,args=(False,),help='Comfortable spacing, 25 rows, charts on demand')
            st.selectbox('Spacing',['Comfortable','Compact'],key='density')
            st.selectbox('PCA and keywords',['On demand','Always show'],key='detail_mode')
            st.selectbox('Documents per page',[10,25,50,100],key='page_size')
            st.button('Reset view',on_click=reset)
            st.download_button('Save preferences',json.dumps({k:state[k] for k in DEFAULTS}),'studio-view.json','application/json',on_click='ignore')
            key='restore_'+str(state.get('pref_revision',0))
            st.file_uploader('Restore preferences',type=['json'],key=key,on_change=restore,args=(key,))
            if 'pref_msg' in state:
                st.caption(state.pop('pref_msg'))
        if state.get('records'):
            st.caption(f"{len(state.records)} records in this session")
            if st.button('Clear session data'):
                revision=state.get("upload_revision",0)+1
                for k in list(state):
                    if k not in DEFAULTS and k!='workspace':
                        del state[k]
                state.upload_revision=revision
                st.rerun()
    css=style((ROOT/'assets/streamlit_theme.css').stat().st_mtime_ns)
    if state.density=='Compact':
        css+='.workspace-intro{padding:14px 20px;margin:0}.page-description{font-size:.9rem}[data-testid="stMetric"]{padding:8px;min-height:0}.stMainBlockContainer [data-testid="stVerticalBlock"]{gap:.55rem}'
    st.markdown('<style>'+css_variables(state.studio_palette)+css+'</style>',unsafe_allow_html=True)
    return page

@st.cache_data(max_entries=2,show_spinner=False)
def archived(mtime):
    with (ROOT/'reference/results/conditional_coverage_audit/conditional_coverage.csv').open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def launch():
    st.session_state.launch_example=True
    go(5)

def preset(compact):
    st.session_state.update(density='Compact' if compact else 'Comfortable',
                            page_size=10 if compact else 25, detail_mode='On demand')

@st.fragment
def explorer():
    f=ROOT/'reference/results/conditional_coverage_audit/conditional_coverage.csv'
    rows=archived(f.stat().st_mtime_ns)
    levels=[float(r['dropout_probability']) for r in rows]
    level=st.select_slider('Simulated dropout probability',options=levels,value=.1,format_func=lambda p:f'{p:.0%}')
    r=rows[levels.index(level)]
    count=int(r['n_dropped'])
    n=int(r['n'])
    a,b,c=st.columns(3)
    a.metric('All records certified',format(float(r['certification_all']),'.1%'))
    b.metric('Affected records certified',format(float(r['certification_dropped']),'.1%') if count else 'N/A')
    c.metric('Records affected',f'{count:,} / {n:,}')
    bars=[]
    for p,row in zip(levels,rows):
        score=float(row['certification_all'])
        bars.append(f'<div class="bar {"active" if level==p else ""}"><span>{p:.0%}</span><i><em style="width:{score:.5%}"></em></i><strong>{score:.1%}</strong></div>')
    st.markdown('<div class="trend"><div>View loss &nbsp; / &nbsp; Overall certification</div>'+''.join(bars)+'</div>',unsafe_allow_html=True)
    if count:
        changed=int(round(count*(1-float(r['unchanged_dropped']))))
        st.caption(f'{changed} of the {count} affected records changed assignment. A missing certificate leaves the outcome unresolved.')
    else:
        st.caption('No records lost a view. Affected coverage has no denominator.')

def home():
    st.markdown('<div class="hero"><div class="section-kicker">BARG-CC &nbsp; / &nbsp; Reliability Studio 4.1</div><h1>Explore clustering stability</h1><p>Group documents, compare assignments and test what happens when a view goes missing.</p></div>',unsafe_allow_html=True)
    a,b,c=st.columns(3)
    if 'records' not in st.session_state:
        a.button('Run 18-document demo',on_click=launch,type='primary',width='stretch')
    else:
        a.button('Resume last document run' if st.session_state.get('cluster_result') is not None else 'Resume import',on_click=go,args=(5,),type='primary',width='stretch')
    b.button('Cluster documents',on_click=go,args=(5,),width='stretch')
    c.button('Explore benchmark results',on_click=go,args=(1,),width='stretch')
    with st.container(border=True):
        st.subheader('What changes when a view is lost?')
        st.caption('Archived Digits experiment · 1,797 records · Move the slider to inspect a recorded experiment.')
        explorer()
        st.button('Run a fresh simulation',on_click=go,args=(6,))

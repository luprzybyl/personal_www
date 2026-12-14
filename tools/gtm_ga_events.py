import os, json
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
creds=Credentials.from_authorized_user_file(ROOT+'/.ga-token.json')
gtm=build('tagmanager','v2',credentials=creds)
cp='accounts/6437858134/containers/327803119'
ws=cp+'/workspaces/2'

# 1) built-in {{Event}} variable
try:
    r=gtm.accounts().containers().workspaces().built_in_variables().create(parent=ws,type=['event']).execute()
    print('builtin event var:',r.get('builtInVariable',r))
except Exception as e:
    print('builtin var:',e)

# 2) dataLayer variables for event props
dlvars={}
existing={v['name']:v['path'] for v in gtm.accounts().containers().workspaces().variables().list(parent=ws).execute().get('variable',[])}
for name in ('place','section','variant','target','to','percent'):
    vn='DLV - '+name
    if vn in existing:
        dlvars[name]=existing[vn]; print('var',name,'exists',dlvars[name]); continue
    v=gtm.accounts().containers().workspaces().variables().create(parent=ws,body={
        'name':vn,'type':'v',
        'parameter':[{'type':'template','key':'dataLayerVersion','value':'2'},
                     {'type':'boolean','key':'setDefaultValue','value':'false'},
                     {'type':'template','key':'name','value':name}]}).execute()
    dlvars[name]=v['path']; print('var',name,v['path'])

# 3) custom event trigger
existing_tr={t['name']:t for t in gtm.accounts().containers().workspaces().triggers().list(parent=ws).execute().get('trigger',[])}
if 'CE - custom analytics events' in existing_tr:
    tr=existing_tr['CE - custom analytics events']; print('trigger exists:',tr['path'],tr['triggerId'])
else:
    tr=gtm.accounts().containers().workspaces().triggers().create(parent=ws,body={
        'name':'CE - custom analytics events','type':'customEvent',
        'customEventFilter':[
            {'type':'MATCH_REGEX','parameter':[
                {'type':'template','key':'arg0','value':'{{_event}}'},
                {'type':'template','key':'arg1','value':'^(cta_contact|cta_how_i_start|contact_email|contact_linkedin|nav_click|lang_switch|section_view|training_view)$'}]}]}).execute()
    print('trigger:',tr['path'],tr['triggerId'])

# 4) GA4 event tag, name from {{Event}}, params from DLVs
params=[{'type':'template','key':'eventName','value':'{{Event}}'},{'type':'template','key':'measurementIdOverride','value':'G-MWMB88PZ7H'}]
maps=[]
for n in dlvars:
    maps.append({'type':'map','map':[
        {'type':'template','key':'name','value':n},
        {'type':'template','key':'value','value':'{{DLV - '+n+'}}'}]})
if maps:
    params.append({'type':'list','key':'eventParameters','list':maps})
existing_tg={t['name']:t for t in gtm.accounts().containers().workspaces().tags().list(parent=ws).execute().get('tag',[])}
if 'GA4 Event - custom analytics' in existing_tg:
    tag=existing_tg['GA4 Event - custom analytics']; print('tag exists:',tag['path'])
else:
    tag=gtm.accounts().containers().workspaces().tags().create(parent=ws,body={
        'name':'GA4 Event - custom analytics','type':'gaawe',
        'parameter':params,'firingTriggerId':[tr['triggerId']]}).execute()
    print('tag:',tag['path'])

# 5) version + publish
v=gtm.accounts().containers().workspaces().create_version(path=ws,body={'name':'GA4 custom events'}).execute()
cv=v['containerVersion']['path']; print('version:',cv)
p=gtm.accounts().containers().versions().publish(path=cv).execute()
print('published:',json.dumps(p)[:300])

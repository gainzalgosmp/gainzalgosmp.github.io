import json,re,urllib.request,urllib.error,time
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
def get(url,h=None):
    r=urllib.request.Request(url,headers={'User-Agent':UA,'Accept-Language':'en-US,en;q=0.9','Cookie':'CONSENT=YES+1',**(h or {})})
    try:
        with urllib.request.urlopen(r,timeout=30) as f: return f.status,f.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','replace')[:3000]
    except Exception as e: return -1,str(e)
R={}
# Google sheet (only names/handles; we only record status + row count)
st,t=get('https://docs.google.com/spreadsheets/d/1ZbFSFi7BgEX57UyRQGs683OmTdAyy8zFkplp_2gntoA/gviz/tq?tqx=out:csv&gid=2018019836')
R['sheet']={'status':st,'rows':t.count('\n')}
# YouTube
for h in ['gainzalgo','danieltradezzz','roz.trades']:
    st,t=get(f'https://www.youtube.com/@{h}/shorts')
    i=t.find('var ytInitialData');seg=t[i:t.find('</script>',i)] if i>=0 else ''
    ids=list(dict.fromkeys(re.findall(r'"videoId":"([\w-]{11})"',seg)))
    w={}
    if ids:
        s2,wt=get('https://www.youtube.com/watch?v='+ids[0])
        w={'status':s2,'publishDate':(re.search(r'"(?:publishDate|uploadDate)":\{?"?(?:simpleText":")?([^"]+)"',wt) or [None,None])[1] if s2==200 else None,'dateText':(re.search(r'"dateText":\{"simpleText":"([^"]+)"',wt) or [None,None])[1] if s2==200 else None,'itemprop':(re.search(r'itemprop="(?:datePublished|uploadDate)" content="([^"]+)"',wt) or [None,None])[1] if s2==200 else None,'viewCount':(re.search(r'"viewCount":"(\d+)"',wt) or [None,None])[1] if s2==200 else None,'consent':'consent.youtube' in wt}
    R['youtube:'+h]={'status':st,'ids':len(ids),'watch':w,'consentPage':'consent.youtube' in t}
    time.sleep(2)
# Instagram (signed out)
for h in ['gab.charts','trades.kang']:
    st,t=get(f'https://www.instagram.com/api/v1/users/web_profile_info/?username={h}',{'X-IG-App-ID':'936619743392459','Accept':'*/*'})
    info={'status':st}
    try:
        u=json.loads(t)['data']['user'];e=u['edge_owner_to_timeline_media']
        info.update(posts=e['count'],got=len(e['edges']),views=[x['node'].get('video_view_count') for x in e['edges']][:12],bio_link=(u.get('bio_links') or [{}])[0].get('url'))
    except Exception as ex: info['err']=str(ex)[:80];info['body']=t[:200]
    R['instagram:'+h]=info
    s3,t3=get(f'https://www.instagram.com/{h}/reels/')
    R['instagram:'+h]['html']={'status':s3,'len':len(t3),'shortcodes':len(set(re.findall(r'"code":"([\w-]{11})"',t3))),'play_count':len(re.findall(r'"(?:play_count|video_view_count|view_count)":\d+',t3)),'has_known':'DhcTSZbM8oJ' in t3 or 'Dha0JHkPk_I' in t3}
    time.sleep(3)
# TikTok
for h in ['dan.tradezz','gainzalgo']:
    st,t=get(f'https://www.tiktok.com/@{h}')
    m=re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>',t,re.S)
    info={'status':st,'len':len(t)}
    if m:
        try:
            ud=json.loads(m.group(1))['__DEFAULT_SCOPE__']['webapp.user-detail'];info.update(sc=ud.get('statusCode'),vc=ud.get('userInfo',{}).get('stats',{}).get('videoCount'),items=len(ud.get('itemList') or []))
        except Exception as ex: info['err']=str(ex)[:80]
    else: info['noData']=True;info['body']=t[:200]
    R['tiktok:'+h]=info
    time.sleep(3)
print(json.dumps(R,indent=1))
open('cloudtest-result.json','w').write(json.dumps(R,indent=1))

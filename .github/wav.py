from pathlib import Path
import io,sys,wave,hashlib,json,zipfile
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
items=[]
for name in ['CarlCox','MarcSpoon']:
    files=sorted(p for p in (root/name).iterdir() if p.suffix.lower()=='.wav')
    out=Path(name+'.zip')
    count=0
    with zipfile.ZipFile(out,'w') as z:
        for p in files:
            if '(R)' in p.name and p.with_name(p.name.replace('(R)','(L)')) in files: continue
            other=p.with_name(p.name.replace('(L)','(R)'))
            stem=p.stem
            if other!=p and other in files:
                with wave.open(str(p)) as l,wave.open(str(other)) as r:
                    assert l.getparams()==r.getparams() and l.getnchannels()==1 and l.getsampwidth()==2
                    n=l.getnframes()
                    pcm=bytearray(n*4)
                    for i,stream in enumerate((l,r)):
                        data=stream.readframes(n)
                        pcm[i*2::4]=data[0::2]
                        pcm[i*2+1::4]=data[1::2]
                    buf=io.BytesIO()
                    with wave.open(buf,'wb') as w:
                        w.setparams((2,2,l.getframerate(),n,'NONE','not compressed'))
                        w.writeframes(pcm)
                    raw=buf.getvalue()
                    stem=stem.replace('(L)','')
            else:
                raw=p.read_bytes()
            entry=stem+'.wav'
            if not count: first=entry
            z.writestr(zipfile.ZipInfo(name+'/'+entry),raw)
            count+=1
    assert count==52
    print(name,count)
    items.append(dict(name=name,folder=name,icon='wav',entry=first,asset='loops-v1.0.1/'+out.name,size=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest()))
Path('catalog.json').write_text(json.dumps(items,indent=2)+'\n')

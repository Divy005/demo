import json,wave,sys,numpy as np
from faster_whisper import WhisperModel
lang,task,out=sys.argv[1],sys.argv[2],sys.argv[3]
wf=wave.open('audio.wav');a=np.frombuffer(wf.readframes(wf.getnframes()),np.int16).astype(np.float32)/32768
m=WhisperModel('medium',device='cpu',compute_type='int8',cpu_threads=2)
segs,info=m.transcribe(a,language=lang,task=task,word_timestamps=True,vad_filter=False,condition_on_previous_text=False,beam_size=5,
   initial_prompt="ગોળ, ખાંડ, glycemic index, jaggery, sugar, minerals, iron, calcium, blood sugar")
res=[]
for s in segs:
    res.append({'start':s.start,'end':s.end,'text':s.text,'words':[{'w':w.word,'s':w.start,'e':w.end} for w in (s.words or [])]})
    print(f"[{s.start:6.2f}-{s.end:6.2f}]{s.text}",flush=True)
json.dump(res,open(out,'w'),ensure_ascii=False,indent=1)

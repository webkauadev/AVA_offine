"""Remoção estrita de blocos de entrega; falha em estrutura não reconhecida."""
import html,re
from html.parser import HTMLParser
WARNING='''<div class="ava-message" role="note" aria-label="Informação sobre a atividade"><strong>Atividade disponível apenas para consulta</strong><p>Não é possível enviar atividades pelo AVA Offline. Nesta página, você pode consultar as instruções, os prazos e os materiais disponibilizados pelo professor.</p><p>Para realizar o envio da atividade, acesse normalmente o AVA oficial utilizando a rede do campus.</p></div>'''
VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
BLOCKS = {'submissionstatustable', 'feedback', 'submissionaction'}
SUBMISSION = re.compile(
 r'submissionstatustable|assignsubmission_|assignfeedback_|adicionar envio|editar envio|'
 r'remover envio|editsubmission|removesubmission', re.I
)

class Spans(HTMLParser):
 def __init__(self,s):
  super().__init__(convert_charrefs=False);self.s=s;self.lines=[0]+[m.end() for m in re.finditer('\n',s)];self.stack=[];self.ranges=[];self.markers=[];self.intro=[];self.controls=[]
 def pos(self):
  l,c=self.getpos();return self.lines[l-1]+c
 def handle_starttag(self,t,attrs):
  attributes = dict(attrs)
  cl=set((attributes.get('class') or '').split());p=self.pos()
  if t=='div' and cl & BLOCKS:self.markers.append((p,cl))
  if t=='div' and attributes.get('id')=='intro':cl.add('#intro')
  if (t=='input' and (attributes.get('type') or '').lower()=='file'
      or 'submission' in (attributes.get('data-region') or '').lower()):
   self.controls.append(p)
  if t not in VOID:self.stack.append((t,p,cl))
 def handle_startendtag(self,t,a):
  self.handle_starttag(t,a)
  if t not in VOID:self.handle_endtag(t)
 def handle_endtag(self,t):
  for i in range(len(self.stack)-1,-1,-1):
   if self.stack[i][0]==t:
    tag,start,cl=self.stack[i];end=self.s.find('>',self.pos())+1
    if end and tag=='div' and cl & BLOCKS:self.ranges.append((start,end,cl))
    if end and '#intro' in cl:self.intro.append((start,end))
    del self.stack[i:];return

def inspect(s):
 x=Spans(s);x.feed(s);x.close()
 if len(x.intro)!=1:raise ValueError('Descrição da atividade ausente ou incompatível')
 return x

def validate(s, original_intro):
 x=inspect(s)
 start,end=x.intro[0]
 if s[start:end]!=original_intro:
  raise ValueError('Descrição da atividade alterada')
 outside=s[:start]+s[end:]
 if x.controls or any(not start <= pos < end or cl - {'feedback'} for pos,cl in x.markers) or SUBMISSION.search(outside):
  raise ValueError('Registros ou controles de entrega remanescentes')

def adequar(s):
 x=inspect(s)
 intro_start,intro_end=x.intro[0]
 original_intro=s[intro_start:intro_end]
 if WARNING in s:
  validate(s, original_intro)
  return s,0
 spans=sorted(span for span in x.ranges if not intro_start <= span[0] < intro_end)
 markers=[marker for marker in x.markers if not intro_start <= marker[0] < intro_end]
 if sum('submissionstatustable' in cl for _,_,cl in spans)!=1 or len(spans)!=len(markers):raise ValueError('Estrutura de entrega incompatível')
 if any(spans[i][1]>spans[i+1][0] for i in range(len(spans)-1)):raise ValueError('Blocos de entrega sobrepostos')
 kept=[]
 for start,end,cl in spans:
  if 'submissionstatustable' in cl:
   for row in re.findall(r'<tr\b[^>]*>.*?</tr\s*>',s[start:end],re.I|re.S):
    m=re.search(r'<th\b[^>]*>(.*?)</th\s*>',row,re.I|re.S);label=html.unescape(re.sub('<[^>]+>',' ',m.group(1))).strip().lower() if m else ''
    if label in ('data de entrega','data de vencimento','vencimento','prazo de entrega','data limite'):kept.append(row)
 for a,b,_ in reversed(spans):s=s[:a]+s[b:]
 count=len(spans)
 for f in reversed(list(re.finditer(r'<form\b[^>]*>.*?</form\s*>',s,re.I|re.S))):
  if re.search(r'editsubmission|removesubmission|adicionar envio|editar envio|remover envio|type=["\']file',f.group(),re.I):s=s[:f.start()]+s[f.end():];count+=1
 intro,_=inspect(s).intro[0]
 extra='<table class="generaltable"><tbody>'+''.join(kept)+'</tbody></table>' if kept else ''
 s=s[:intro]+WARNING+extra+s[intro:]
 validate(s, original_intro)
 return s,count

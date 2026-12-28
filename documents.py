"""Generate the updated project report and editable presentation."""
from pathlib import Path
import json, tempfile
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import A4
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
P=Path(__file__).resolve().parent; O=P/'dist'; d=json.loads((O/'results.json').read_text()); T=Path(tempfile.mkdtemp())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#29425f','xtick.color':'#536b87','ytick.color':'#536b87','figure.facecolor':'white','axes.facecolor':'white'})
def chart(name,fn):
 fig,ax=plt.subplots(figsize=(10,4));fn(ax);ax.grid(axis='y',alpha=.2);fig.tight_layout();p=T/(name+'.png');fig.savefig(p,dpi=150,bbox_inches='tight');plt.close(fig);return p
m=d['metro'];f=d['future'];b=d['bus'];bf=d['bus_future']; best=d['models'][d['best']]
def trend(ax):
 a=np.array([x['trips']/1e5 for x in m]);p=np.array([x['trips']/1e5 for x in f]);i=np.arange(len(a)); j=np.arange(len(a)-1,len(a)+len(p));ax.plot(i,a,c='#1670e8',lw=2.5,label='Observed');ax.plot(j,np.r_[a[-1],p],c='#7951e7',ls='--',lw=2.5,label='Forecast/nowcast');ax.fill_between(j[1:],[x['low']/1e5 for x in f],[x['high']/1e5 for x in f],color='#d8cbfb',alpha=.6);labels=[x['month'] for x in m+f];ticks=list(range(0,len(labels),12));ax.set_xticks(ticks,[labels[x] for x in ticks]);ax.set_ylabel('Lakh trips/month');ax.legend()
def retro(ax):
 r=d['retro'];x=np.arange(len(r));ax.plot(x,[a['actual']/1e5 for a in r],marker='o',label='Published actual',c='#1670e8');ax.plot(x,[a['predicted']/1e5 for a in r],marker='o',ls='--',label='Original forecast',c='#7951e7');ax.set_xticks(x,[a['month'] for a in r]);ax.set_ylabel('Lakh trips');ax.legend()
def models(ax):
 ms=d['models'];ax.barh([x['name'] for x in ms],[x['validation']['mae']/1e5 for x in ms],color=['#00a58c' if i==d['best'] else '#97b9ec' for i in range(len(ms))]);ax.invert_yaxis();ax.set_xlabel('Validation MAE (lakh trips, lower is better)')
def bus(ax):
 a=[x['passengers_per_day']/1e5 for x in b];p=[x['passengers_per_day']/1e5 for x in bf];x=np.arange(len(a)+len(p));ax.bar(x[:len(a)],a,color='#00a58c',label='Completed FY');ax.bar(x[len(a):],p,color='#7951e7',alpha=.7,label='Scenario');ax.scatter([len(a)],[d['bus_interim']['passengers_per_day']/1e5],c='#f28a28',s=85,label='Interim actual');ax.set_xticks(x,[x['year'] for x in b+bf]);ax.set_ylabel('Lakh passengers/day');ax.legend()
def depot(ax):
 rows=d['depot'];r={x['region']:0 for x in rows}
 for x in rows:r[x['region']]+=x['fleet']
 rr=sorted(r.items(),key=lambda x:x[1]);ax.barh([x[0] for x in rr],[x[1] for x in rr],color='#1670e8');ax.set_xlabel('Fleet strength')
CH={k:chart(k,fn) for k,fn in [('trend',trend),('retro',retro),('models',models),('bus',bus),('depot',depot)]}
pages=[
('TransitIQ 2.0','Public Transportation Demand Forecasting Using Data Analytics','68 monthly metro records • 10 financial-year rail totals • 35 bus depots. Official CMRL and MTC records extend the user-supplied data. Latest metro actual: November 2026; future estimates run to December 2028.','2027: 12.35 crore | 2028: 12.89 crore metro trips (forecast).','trend'),
('Past to future','Metro demand and new predictions','The history begins April 2021. The model excludes the 2021 lockdown period from training. December 2026 is an unfinished-month nowcast: 98.51 lakh trips. Calendar year 2026 comprises 11 actual months plus December nowcast: 11.87 crore trips.','Forecasts: 2027 12.35 crore; 2028 12.89 crore. Long-range values are extrapolations.','trend'),
('Validation','Model selection without future leakage',f"Five candidates tested with {d['folds']} rolling 12-month windows; final six months held out. {best['name']} selected using lowest validation MAE. Validation MAPE {best['validation']['mape']}%; final holdout MAPE {best['test']['mape']}%.",'Error bands summarize observed validation errors, and widen for longer extrapolations. They are not calibrated confidence intervals.','models'),
('Retrospective','Original model vs new actuals',f"July–November 2026 original June-cutoff predictions were compared retrospectively with CMRL publications. MAPE {d['retro_score']['mape']}%. October had the biggest miss; the Yellow Line opening was a network change not represented in the model.",'The evaluation is a retrospective check, not evidence of a forecast published in June.','retro'),
('Bus intelligence','MTC daily ridership and FY scenarios','MTC reported 34.88 lakh passengers/day through November 2026, 4,304 buses and 68.59% occupancy. Current-year numbers are interim. Full-year forecasts use median recent annual change.','FY26–27: 35.10 lakh/day; FY27–28: 36.20; FY28–29: 37.30 (planning scenarios).','bus'),
('Depot analytics','Thirty-five depots across seven regions','Fleet data dated 12 October 2026 gives depot-level supply. The individual scheduled-services rows total 3,985, while MTC reports 3,988 systemwide. This discrepancy is retained rather than corrected without evidence.','Fleet strength and scheduled services measure supply, not depot-level passenger demand.','depot'),
('AI and data provenance','Secure API-backed conversational assistant','The no-key Vercel edition computes answers from verified project records. The optional WebLLM language model runs in a compatible browser with WebGPU. It downloads on explicit user activation; no paid API or backend key is needed.','Data links: CMRL FY reports, ticket-media releases and Nov press release; MTC performance and fleet tables; OpenCity bus resource. See appendix/CSV provenance.',None)]
def wrap(text,n=92):
 import textwrap
 return textwrap.wrap(text,width=n)
pdf=canvas.Canvas(str(O/'TransitIQ_Report.pdf'),pagesize=A4);W,H=A4
for i,(section,title,body,detail,fig) in enumerate(pages,1):
 pdf.setFillColor(HexColor('#112848'));pdf.rect(0,H-90,W,90,fill=1,stroke=0);pdf.setFillColor(white);pdf.setFont('Helvetica-Bold',12);pdf.drawString(33,H-32,'TRANSITIQ 2.0 / '+section.upper());pdf.setFont('Helvetica',10);pdf.drawRightString(W-33,H-32,'DEC 2026')
 pdf.setFillColor(HexColor('#112848'));pdf.setFont('Helvetica-Bold',22);yy=H-126
 for line in wrap(title,43):pdf.drawString(33,yy,line);yy-=25
 yy-=10;pdf.setFont('Helvetica',12)
 for line in wrap(body,84):pdf.drawString(33,yy,line);yy-=18
 if fig:pdf.drawImage(str(CH[fig]),28,yy-250,width=W-56,height=235,preserveAspectRatio=True,anchor='c');yy-=266
 pdf.setFillColor(HexColor('#eaf1fb'));pdf.roundRect(30,yy-75,W-60,72,10,fill=1,stroke=0);pdf.setFillColor(HexColor('#112848'));pdf.setFont('Helvetica-Bold',11);ty=yy-20
 for line in wrap(detail,83):pdf.drawString(43,ty,line);ty-=15
 pdf.setFont('Helvetica',9);pdf.drawString(33,37,'Data snapshot 28 Dec 2026 | See source appendix and CSVs');pdf.drawRightString(W-33,37,f'{i}/{len(pages)+1}');pdf.showPage()
pdf.setFont('Helvetica-Bold',20);pdf.drawString(33,H-50,'Source appendix and limitations');yy=H-82
for key,url in d['sources'].items():
 pdf.setFont('Helvetica-Bold',10);pdf.drawString(33,yy,key.upper());yy-=15;pdf.setFillColor(HexColor('#1765e7'));pdf.setFont('Helvetica',8)
 for line in wrap(url,106):pdf.drawString(33,yy,line);pdf.linkURL(url,(33,yy-2,W-32,yy+10));yy-=12
 pdf.setFillColor(HexColor('#112848'));yy-=12
pdf.setFont('Helvetica-Bold',11);pdf.drawString(33,yy,'Interpretation notes');yy-=16;pdf.setFont('Helvetica',9)
for note in d['notes']:
 for line in wrap(note,105):pdf.drawString(33,yy,line);yy-=12
 yy-=5
pdf.save()
prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
for i,(section,title,body,detail,fig) in enumerate(pages,1):
 s=prs.slides.add_slide(prs.slide_layouts[6]);bg=s.background.fill;bg.solid();bg.fore_color.rgb=RGBColor.from_string('F4F7FC')
 def box(x,y,w,h,text,size,bold=False,color='112848'):
  shape=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));p=shape.text_frame.paragraphs[0];p.text=text;p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=RGBColor.from_string(color);shape.text_frame.word_wrap=True
 box(.55,.24,12,.35,'TRANSITIQ 2.0 / '+section.upper(),15,True,'1765E7');box(.55,.72,12.1,.75,title,32,True);box(.55,1.55,12.1,1.2,body,18)
 if fig:s.shapes.add_picture(str(CH[fig]),Inches(.75),Inches(2.75),width=Inches(8.0));box(9.0,2.85,3.7,3.4,detail,21,True,'245B9E')
 else:box(.65,3.0,12,2.3,detail,24,True,'245B9E')
 box(.55,7.02,12,.3,f'Data snapshot 28 Dec 2026 | {i}/{len(pages)}',11,False,'586D87')
prs.save(str(P/'TransitIQ_Presentation.pptx'))
print('Generated report and slides')

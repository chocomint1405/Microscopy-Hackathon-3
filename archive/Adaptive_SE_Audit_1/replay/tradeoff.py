import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
import numpy as np,pandas as pd
s=pd.read_csv('bench.csv',index_col=0)
r=pd.read_csv('roi.csv')
tab=[]
for count in range(1,5):
 z=r.sort_values('risk',kind='stable').groupby('spec').head(count)
 mask=z.err_final>5
 tab.append(dict(coverage_pct=25*count,mae=z.err_final.mean(),wrong_all=sum(mask)/12,wrong_accepted=mask.mean(),cost=s.loc['adaptive','cost'],n=len(z)))
pd.DataFrame(tab).to_csv('coverage.csv',index=False)
print(tab)
plt.rcParams['font.family']='Segoe UI' if Path('C:/Windows/Fonts/segoeui.ttf').exists() else 'DejaVu Sans'
ink='#122F41';teal='#00786D';sub='#405D70';orange='#AB4316'
fig,(a,b)=plt.subplots(1,2,figsize=(16,8),gridspec_kw={'width_ratios':[1.6,1]})
fig.subplots_adjust(left=.069,right=.965,bottom=.23,top=.77,wspace=.26)
fig.text(.051,.92,'Adaptive SE trên 12 vùng của ba mẫu phát triển',color=ink,fontsize=26,weight='bold')
for ax in [a,b]:
 ax.grid(axis='y',color='#D5E2E6')
 ax.spines[['top','right']].set_visible(False)
 ax.spines[['bottom','left']].set_color('#B0C0C8')
 ax.tick_params(colors=sub,labelsize=12)
 ax.set_ylabel('MAE (pp)',color=ink,fontsize=14)
a.set_xscale('log')
a.set_xlim(.87,38);a.set_ylim(0,17)
a.set_xticks([1,2,4,8,16,26],['1×','2×','4×','8×','16×','26×'])
a.minorticks_off()
a.set_xlabel('Chi phí tương đối, trục log',fontsize=14,color=ink)
a.set_title('Chi phí đo khi chấp nhận đủ 12 vùng',loc='left',fontsize=17,weight='bold',color=ink,pad=18)
for key,txt,col,ox,oy in [('adaptive','Cố định 10/5',teal,8,-12),('feature_and_gate','Nested LOSO',orange,45,6),('noSE_B','A/B',ink,-23,10),('A','Luôn A',ink,9,1),('B','Luôn B',ink,9,0),('C','Luôn C',ink,9,0),('otsu_low','Otsu low',ink,9,0),('otsu_high','Otsu high',ink,-86,0),('otsu_quality','Otsu theo chất lượng',ink,-164,6),('train','Trung bình tập học',ink,9,-2)]:
 val=s.loc[key]
 a.scatter(val.cost,val.mae,c=col,s=77,ec='white',lw=.8,zorder=4)
 a.annotate(txt,(val.cost,val.mae),xytext=(ox,oy),textcoords='offset points',color=col,fontsize=12,va='center',arrowprops=dict(arrowstyle='-',lw=.9,color=col) if key=='feature_and_gate' else None)
b.set_title('Thử xếp hạng theo rủi ro R',loc='left',fontsize=17,weight='bold',color=ink,pad=18)
b.set_xticks([25,50,75,100],['25%','50%','75%','100%'])
b.set_xlim(18,107)
b.set_ylim(0,2.5)
b.set_xlabel('Tỷ lệ vùng chấp nhận trong mỗi mẫu',fontsize=14,color=ink)
b.plot([z['coverage_pct'] for z in tab],[z['mae'] for z in tab],'-o',lw=2,c=teal,ms=9)
for z in tab:b.text(z['coverage_pct'],z['mae']+.13,('%.2f'%z['mae']).replace('.',','),ha='center',color=ink,fontsize=13)
fig.text(.05,.114,'Bên phải, mỗi mẫu giữ 1 đến 4 vùng có R thấp nhất sau khi đo. Chi phí vẫn là 1,0625×. Điểm R = max(d/10, s/5) chưa qua hiệu chuẩn.',color=sub,fontsize=13)
fig.text(.05,.064,'Phép thử thăm dò trên bản cố định, seed 17. Cả 12 vùng đều có sai số ≤ 5 pp nên chưa đánh giá được khả năng phát hiện lần dừng sai.',color=sub,fontsize=13)
fig.savefig('Chi_phi_va_coverage.pdf')
fig.savefig('trade.png',dpi=65)


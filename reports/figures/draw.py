from pathlib import Path
import numpy as np, math
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Polygon,Rectangle,Circle
from matplotlib.font_manager import FontProperties
from PIL import Image
import fitz
ink='#122F41';sub='#405D70';teal='#00786D';tint='#E3F4EE';rule='#CDDEE1';slate='#597A91';pale='#F0F5F8';gold='#A24616';apricot='#FFF1E4';white='#FFFFFF'
mpl.rcParams.update({'pdf.fonttype':42,'svg.fonttype':'none','axes.unicode_minus':False,'image.composite_image':False})
fonts=[FontProperties(fname='C:/Windows/Fonts/'+n+'.ttf') for n in ['segoeui','seguisb','segoeuib']]
def tx(x,y,s,sz=20,c=ink,b=0,h='left',**kw):
 return ax.text(x,y,s,fontsize=sz*0.72,color=c,ha=h,va='center',fontproperties=fonts[b],zorder=6,**kw)
def rect(x,y,w,h,fc,ec='none',r=0,lw=1.4):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={r}',facecolor=fc,edgecolor=ec,linewidth=lw*.72,zorder=1))
def line(x,y,X,Y,c=rule,w=1.5,dash='-'):
 ax.plot((x,X),(y,Y),c=c,linewidth=w*.72,solid_capstyle='round',linestyle=dash,zorder=2)
def arrow(x,y,X,Y,c=sub):
 a=math.atan2(Y-y,X-x)
 dx,dy=np.cos(a),np.sin(a)
 u,v=X-14*dx,Y-14*dy
 line(x,y,u,v,c,2.6)
 ax.add_patch(Polygon([[X,Y],[u-7*dy,v+7*dx],[u+7*dy,v-7*dx]],closed=True,ec='none',fc=c,zorder=5))
def image(x,y,w,name):
 a=np.asarray(Image.open(src/(name+'.png')))
 ax.imshow(a,extent=[x,x+w,y+w,y],cmap='gray',vmin=0,vmax=255,zorder=4,aspect='auto',interpolation='antialiased')
def num(x,n=2):return f'{x:.{n}f}'.replace('.',',')
sections=[]
def page(title,category):
 global fig,ax
 fig=plt.figure(figsize=(16,9),dpi=100,facecolor='white')
 ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,1600);ax.set_ylim(900,0);ax.axis('off')
 rect(58,32,6,24,teal)
 tx(79,43,'ADAPTIVE SE',20,teal,2);tx(1540,43,'MicHack3    /    '+category+'     '+str(len(sections)+1).zfill(2)+' / 05',18,sub,1,'right')
 tx(56,102,title,45,ink,2)
 line(59,151,1541,151,rule,1.7)
def save(n):
 name='Adaptive_SE_'+n
 sections.append(name)
 fig.savefig(name+'.pdf',dpi=250,metadata={'Title':'Adaptive SE / '+n})
 fig.savefig(name+'.svg',dpi=180)
 fig.savefig(name+'.png',dpi=180)
 
 plt.close(fig)
import pandas as pd
def foot(t):tx(58,866,t,17,sub)
def bl(x,y,lines,sz=23,c=ink,b=0,step=34):
 for i,t in enumerate(lines):tx(x,y+i*step,t,sz,c,b)
def table(xs,y,rows,dy,hi=-1,sz=23):
 for i,row in enumerate(rows):
  yy=y+i*dy
  if i==hi:rect(xs[0]-10,yy-dy*.46,xs[-1]-xs[0]+20,dy*.92,tint)
  for j,(x,t) in enumerate(zip(xs,row)):tx(x,yy,t,sz if i else sz-2,teal if i==hi else (sub if not i else ink),2 if i in (0,hi) else 1,'right' if j else 'left')
  if not i:line(xs[0],yy+dy*.5,xs[-1],yy+dy*.5)
page('Một ảnh SE giúp giảm MAE từ 3,58 xuống 2,68 pp','KẾT QUẢ TRÊN 20 SEED')
tx(59,199,'Ba mẫu HCCI, mỗi mẫu có bốn vùng. Mỗi lượt kiểm tra giữ riêng toàn bộ một mẫu và học trên hai mẫu còn lại.',24)
table([70,693,951,1150,1338,1524],269,[
['Phương án','MAE (pp)','IoU','FP','FN','Ảnh SE'],
['Luôn A, bỏ phiếu','5,63','0,7656','7,28%','2,36%','0'],
['Luôn B, hồi quy trên BSE','8,50','0,6997','3,62%','9,22%','0'],
['Luôn C, hồi quy trên BSE và SE','6,72','0,7386','2,02%','7,81%','12'],
['Giữ luật, thay C bằng B','3,58 ± 0,35','0,7742','4,40%','4,00%','0'],
['Adaptive SE, đủ đặc trưng','2,68 ± 0,36','0,7886','3,46%','3,96%','1']],55,5)
tx(59,622,'Khi nào cần thêm SE?',26,ink,2)
bl(59,671,['Nếu d = |A − B| ≤ 10 pp, chọn B. Nếu d > 10 pp,','chọn A khi s ≤ 5 pp và chụp SE để dùng C khi s > 5 pp.','s đo độ nhạy của tỷ phần A với ngưỡng phân đoạn.'],22)
tx(857,622,'Giới hạn của phép kiểm tra',26,ink,2)
bl(857,671,['Nhóm chọn ngưỡng 10/5 sau khi xem ba mẫu này.','20 seed chỉ thay đổi cách lấy pixel huấn luyện.','Cả 13 lần vượt 5 pp đều ở cùng một vùng.'],22)
foot('MAE tính bằng điểm phần trăm (pp). Dấu ± chỉ độ lệch chuẩn giữa các seed. FP và FN tính trên toàn ảnh. B dùng 21 đặc trưng, C dùng 46.')
save('01_Results')
page('Ép chụp một ảnh SE mỗi mẫu làm MAE tăng lên 3,91 pp','SAI SỐ VÀ CHI PHÍ QUÉT')
tx(59,202,'Trong từng mẫu, xếp bốn vùng theo min(d/10, s/5) từ cao xuống thấp. Vùng ngoài nhóm chọn SE giữ kết quả A hoặc B.',23)
q=pd.read_csv('../recomputed/budgets.csv')
p=fig.add_axes([.079,.272,.49,.397])
for key,c,marker,ln in [('uniform',slate,'s','--'),('exact',ink,'o','-'),('cap',teal,'D','-')]:
 t=q[q.method==key].drop_duplicates('relative_cost_mean')
 p.plot(t.relative_cost_mean,t.mae_pp_mean,marker=marker,color=c,ls=ln,lw=2.2,ms=7)
p.set_xlim(.955,2.055);p.set_ylim(2.15,7.18)
p.set_xticks([1,1.25,1.5,1.75,2],['1,00×','1,25×','1,50×','1,75×','2,00×'])
p.set_yticks([2.5,3.5,4.5,5.5,6.5],['2,5','3,5','4,5','5,5','6,5'])
p.grid(axis='y',color=rule);p.spines[['top','right','left']].set_visible(False);p.spines['bottom'].set_color(rule)
for a in p.get_xticklabels()+p.get_yticklabels():a.set_fontproperties(fonts[0]);a.set_fontsize(14);a.set_color(sub)
p.tick_params(length=0,pad=9)
tx(58,260,'MAE (pp)',21,ink,2)
for xx,cc,lab in [(226,ink,'Đúng k vùng'),(451,slate,'Ngẫu nhiên'),(674,teal,'Tối đa k vùng')]:
 line(xx,260,xx+36,260,cc,4,'--' if cc==slate else '-');tx(xx+47,260,lab,19,cc,1)
p.annotate('10/5     2,68 pp',(1.0625,2.67636),xytext=(14,-2),textcoords='offset points',fontproperties=fonts[2],fontsize=15,color=teal)
tx(510,730,'Chi phí quét so với chỉ chụp BSE low',21,sub,1,'center')
table([988,1190,1366,1528],270,[['k / mẫu','SE tổng','Chi phí','MAE (pp)']]+[[str(i),str(i*3),num(u.relative_cost_mean,3)+'×',num(u.mae_pp_mean)] for i,u in enumerate(q[q.method=='exact'].itertuples())],49,2,22)
bl(985,576,['Với mức trần k ≥ 1, chỉ một vùng có điểm','trên 1. Luật 10/5 dùng một ảnh SE cho cả','ba mẫu, với chi phí 1,0625×.'],22,ink,0,32)
tx(59,803,'Ở AsCast Detail Vilella, ép dùng C thay A làm sai số tăng từ 4,32 lên 19,94 pp, tính trung bình trên 20 seed.',23,gold,2)
foot('Bảng dùng đúng k vùng mỗi mẫu. Đường ngẫu nhiên lấy kỳ vọng trên mọi tổ hợp cùng k. Chi phí tính theo thời gian lưu mỗi pixel nhân số pixel.')
save('02_Error_cost')
r=pd.read_csv('../recomputed/roi.csv')
for i in [1,0]:
 err=i==0
 k='AsCast_Overview_Vilella' if err else 'Q980_0h_WC_Overview_Nital'
 t=r[(r.seed==17)&(r.roi==k)].set_index('method')
 a=np.load('../case%d.npz'%i)
 gt=a['gt']; sel='A' if err else 'C';m=a[sel]
 pix=np.zeros((*gt.shape,3),dtype='uint8');pix[m&gt]=[188,207,216];pix[m&~gt]=[226,112,40];pix[~m&gt]=[29,117,184]
 page('Nhánh A ít nhạy với ngưỡng nhưng dự đoán thừa 9,11 pp' if err else 'Tại vùng cần SE, sai số giảm từ 13,88 xuống 2,76 pp',k.replace('_Overview_',' / OVERVIEW ').upper()+'    SEED 17')
 labs=['BSE low','Nhãn tham chiếu','B dùng BSE','A được chọn','A so với nhãn gốc'] if err else ['BSE low','SE low','B dùng BSE','C được chọn','C so với nhãn gốc']
 for ix,(name,pic) in enumerate(zip(labs,[a['bse'],gt if err else a['se'],a['B'],m,pix])):
  left=58+ix*301
  tx(left+138,201,name,21,ink,2,'center')
  ax.imshow(pic,extent=[left,left+278,512,234],cmap='gray',vmin=0,vmax=1 if pic.dtype==bool else 255,zorder=4,aspect='auto',interpolation='antialiased')
 for j,(co,l) in enumerate([('#BCCFD8','Đúng carbide'),('#E27028','Thừa (FP)'),('#1D75B8','Sót (FN)'),('#000000','Đúng nền')]):
  xx=734+j*209;rect(xx,536,17,17,co);tx(xx+27,544,l,18,sub,1)
 tx(59,546,'Tỷ phần tham chiếu '+num(gt.mean()*100)+'%',22,ink,2)
 data=[['Nhánh','Tỷ phần','Sai số (pp)','IoU','FP','FN']]
 for nm,method in zip('ABC',['A_only','B_only','C_all']):
  v=t.loc[method]
  assert np.isclose(v.iou,(a[nm]&gt).sum()/(a[nm]|gt).sum())
  data.append([nm,num(100*a[nm].mean())+'%',num(v.mae_pp),num(v.iou,3),num(v.FP_pct)+'%',num(v.FN_pct)+'%'])
 table([59,326,494,610,750,879],611,data,50,1 if err else 3,22)
 line(926,596,926,797)
 tx(961,610,'Vì sao A vẫn sai?' if err else 'SE giảm phần diện tích dư',24,ink,2)
 bl(961,654,(['d = 11,07 pp và s = 2,69 pp nên luật chọn A.','Trong số pixel A gán nhầm là carbide, 26,2%','có điểm A trên 0,90. Điểm này chưa được','hiệu chuẩn thành xác suất.'] if err else ['d = 12,00 pp và s = 6,94 pp nên luật chọn C.','Trên 20 seed, chỉ vùng này dùng SE. IoU','trung bình tại đây tăng từ 0,402 lên 0,575','khi thay B bằng C.']),21,ink,0,32)
 tx(58,817,'R = 1,107, cao thứ 5 trong 12 vùng. Cả 13 lần sai đều ở đây. Không dùng R để từ chối vùng.' if err else 'Các nhánh cùng dự đoán trên lưới 256 × 256. Mỗi pixel dự đoán đại diện cho một ô 4 × 4 trên ảnh gốc.',20,sub)
 foot('FP và FN tính trên toàn bộ 1024 × 1024 pixel. Nhãn HCCI là xấp xỉ. Ảnh và nhãn của Bachmann và cộng sự, Zenodo 21931379, CC BY 4.0.')
 save('04_Confident_error' if err else '03_SE_gain')
page('Quyết định sau BSE mất 167 ms, dưới mốc 300 ms','THỜI GIAN XỬ LÝ')
tx(59,204,'Trên 12 vùng, cả 84 lần đo đều dưới 300 ms. Lần chậm nhất mất 294,3 ms khi ảnh và mô hình đã ở trong bộ nhớ.',23)
table([70,849,1122,1519],285,[['Tác vụ','Trung vị (ms)','Q1 đến Q3 (ms)'],['Trích đặc trưng BSE','128,5','116,5 đến 136,4'],['Tính A, B và áp dụng luật','32,3','30,4 đến 41,4'],['Toàn bộ quyết định sau BSE','167,3','153,5 đến 177,2'],['Xử lý thêm khi gọi C ở vùng đã chọn','187,4','170,1 đến 208,8'],['Huấn luyện B và C cho một fold','775,9','731,2 đến 936,2']],51,3)
tx(59,614,'Thời gian quét ước tính',25,ink,2)
bl(59,664,['Một ảnh low 1024 × 1024 mất 315 ms với Nital','hoặc 524 ms với Vilella. BSE high mất 10,49 s.','Các mốc này chỉ tính thời gian lưu trên pixel.'],22)
tx(835,614,'Cách đo',25,ink,2)
bl(835,664,['Khởi động một lượt rồi đo bảy lượt mỗi vùng.','Bảng lấy trung vị từng vùng trước khi tổng hợp.','Đo riêng C ở một vùng và huấn luyện trên ba fold.'],22)
tx(59,806,'Chưa tính đọc tệp, truyền ảnh, di chuyển bàn mẫu hay điều khiển kính. Đo trên máy tính chưa xác nhận thời gian vận hành kính.',20,sub)
foot('Intel Core Ultra 5 125U, 1 luồng, Python 3.14.0, OpenCV 5.0.0, seed 17. Huấn luyện gồm lấy 8 × 4.096 pixel và khớp hai mô hình từ đặc trưng có sẵn.')
save('05_Runtime')
pdf=fitz.open()
for name in sections:
 with fitz.open(name+'.pdf') as src:pdf.insert_pdf(src)
pdf.save('../Adaptive_SE_Benchmark_Full.pdf',garbage=4,deflate=True)
for i,s in enumerate(pdf):s.get_pixmap(matrix=fitz.Matrix(.78,.78)).save('../page%d.png'%i)



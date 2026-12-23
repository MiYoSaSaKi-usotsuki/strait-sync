"""Typeset three data graphics from the CSV files. Set FONT and BOLD for other OSes."""
import os, csv
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.font_manager import FontProperties
from study import ROOT,OUT

F = os.getenv('FONT','C:/Windows/Fonts/msyh.ttc')
B = os.getenv('BOLD','C:/Windows/Fonts/msyhbd.ttc')
navy,white,teal,orange,grey='#0b3141','#faf8ef','#007a70','#c74c26','#506970'
mint,peach='#72efcc','#ff966e'
def rows(f):
    with (OUT/(f+'.csv')).open() as file:
        return list(csv.DictReader(file))
def txt(x,y,s,size,color=None,bold=False,align='left'):
    ax.text(x,y,str(s),ha=align,va='center',color=color or ink,
            fontproperties=FontProperties(fname=B if bold else F,size=size*.72))
def bar(x,y,w,h,c):
    ax.add_patch(Rectangle((x,y),w,h,facecolor=c,edgecolor='none'))
def dot(x,y,r,c):
    ax.add_patch(Circle((x,y),r,facecolor=c,edgecolor='none'))
def line(x,y,x2,y2,c,lw=2):
    ax.plot([x,x2],[y,y2],color=c,lw=lw*.72,solid_capstyle='round',zorder=0)
def begin(i,cat,dark=False):
    global fig,ax,ink,bg,accent,muted,rule
    bg,ink,accent,muted,rule=(navy,white,mint,'#b3cdd1','#45606b') if dark else (white,navy,teal,grey,'#c5cfc9')
    fig=plt.figure(figsize=(10.8,14.4),dpi=100,facecolor=bg)
    ax=fig.add_axes([0,0,1,1],xlim=(0,1080),ylim=(1440,0))
    ax.set_axis_off()
    txt(67,70,'湛海高铁   /   海口接驳实验',29,accent,True)
    txt(1013,70,f'{cat}     0{i} / 03',27,ink,True,'right')
    line(68,115,1012,115,rule)
    line(68,1299,1012,1299,rule)
    txt(68,1343,'海口 → 长流方向 48 班时刻样本  ·  船班与延误为假设',25,muted)
    txt(68,1388,'STRAIT SYNC    /    2026.12',23,accent,True)
    txt(1012,1388,'情景研究，非官方运行图',24,muted,False,'right')
def save(n):
    folder=ROOT/'media'
    folder.mkdir(exist_ok=True)
    fig.savefig(folder/(n+'.png'),dpi=100)
    if os.getenv('PROOF'):
        fig.savefig(ROOT.parent/(n+'-proof.png'),dpi=48)
    plt.close(fig)

def overview():
    begin(1,'接续',True)
    txt(65,214,'船晚到 5 分钟，',81,ink,True)
    txt(65,323,'还能赶上哪班车？',81,ink,True)
    txt(68,439,'假设 08:30 起，每半小时有一批旅客到站。',36)
    txt(68,502,'晚到 0–5 分钟，都能等到同一班车且等候不超 10 分钟，',31,muted)
    txt(68,552,'才算有保障。每行 28 个点，按时间排列。',31,muted)
    data=rows('connections')
    for j,(k,name,c) in enumerate([('original','原时刻表',peach),('punctual','按准点排图',white),('robust','为晚点留余量',mint)]):
        y=659+157*j
        txt(68,y,name,40,ink,True)
        txt(1010,y-3,str(sum(bool(r[k]) for r in data))+' / 28',54,c,True,'right')
        for i,r in enumerate(data):
            dot(83+i*33.8,y+64,13.3,c if r[k] else '#365565')
    txt(68,1145,'同样是 48 班，单班最多前后挪 5 分钟。',35,accent,True)
    txt(68,1214,'两套优化方案均改动 38 班，前 7 班与末班固定。',31,muted)
    save('01-transfer')

def proof():
    begin(2,'上限')
    txt(63,211,'为什么上限是 19 批？',74,ink,True)
    txt(67,323,'看中午 12:00 能上车的那批旅客。',39)
    txt(67,391,'若最多晚到 5 分钟，又最多等 10 分钟，',33,muted)
    txt(67,448,'能保住这批旅客的车，只能在 12:05–12:10 发。',33,muted)
    x=lambda m:110+(m+5)*28
    for m in range(-5,26,5):
        line(x(m),564,x(m),848,rule)
        txt(x(m),880,'11:55' if m<0 else f'12:{m:02d}',25,muted,False,'center')
    txt(68,535,'旅客需要的发车窗口',30,teal,True)
    bar(x(5),590,140,32,teal)
    for m in [5,10]:
        dot(x(m),606,16,teal)
    txt(68,708,'原定 12:20 的车，最早只能提前到 12:15',31,orange,True)
    bar(x(15),763,280,32,orange)
    dot(x(15),779,16,orange)
    dot(x(25),779,16,orange)
    dot(x(20),779,9,white)
    line(x(10),663,x(15),663,navy,3)
    txt(x(12.5),642,'差 5 分钟',24,navy,True,'center')
    txt(68,995,'28 批里有 9 批，窗口内无车可调。',45,orange,True)
    txt(68,1082,'因此最多保住 19 批。动态规划又找到了',36)
    txt(68,1142,'恰好达到 19 批的排法，上限可以实现。',36)
    txt(68,1239,'未获保障的旅客仍可等下一班车。',29,muted)
    save('02-bound')

def phase():
    begin(3,'敏感性')
    txt(63,212,'首批早到 18 分钟，',75,ink,True)
    txt(63,314,'能再保住 5 批。',75,teal,True)
    txt(68,422,'横轴是首批旅客就绪时刻，后续每 30 分钟一批。',32)
    txt(68,477,'每个起点都重排一次市郊车，单班最多挪 5 分钟。',31,muted)
    vals=[int(r['protected']) for r in rows('phases') if r['radius']=='5']
    txt(68,574,'有保障的批次  /  共 28 批',29,navy,True)
    y=lambda v:1045-v*16.5
    x=lambda j:145+j*29
    for v in [0,5,10,15,20,25]:
        line(116,y(v),1013,y(v),rule)
        txt(96,y(v),v,25,muted,False,'right')
    for j,v in enumerate(vals):
        c=orange if j==20 else teal if j==2 else '#85bcb1'
        bar(x(j)-10,y(v),20,1045-y(v),c)
        if j in [2,20]:
            txt(x(j),y(v)-33,v,40,c,True,'center')
        if j in (0,5,10,15,20,25,29):
            txt(x(j),1086,'08:'+str(10+j),24,muted,False,'center')
    txt(68,1176,'08:12 可保 24 批，08:30 可保 19 批。',39,teal,True)
    txt(68,1244,'按晚到 0–5 分钟、等同一班车不超过 10 分钟计算。',29,muted)
    save('03-phase')

if __name__=='__main__':
    overview()
    proof()
    phase()

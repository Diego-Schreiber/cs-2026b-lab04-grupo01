import json, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import FancyBboxPatch
RED='#C8310E'; NAVY='#1A3A5C'; GREEN='#1E7B34'; BLUE='#2E75B6'; GRAY='#8C8C8C'
# ---- ruta unidad III ----
fig,ax=plt.subplots(figsize=(12,2.9)); ax.set_xlim(0,12.5); ax.set_ylim(0,3); ax.axis('off')
labs=[('Lab 09','Tema 12','Prompt\nEngineering'),('Lab 10','Tema 13','Sistemas\nagénticos'),('Lab 11','Tema 14','Protocolos y\nconectividad (MCP)'),
      ('Lab 12','Tema 15','Desarrollo\nasistido por IA'),('Lab 13','Tema 16','Pruebas, seguridad\ny evaluación')]
for i,(l1,l2,l3) in enumerate(labs):
    act=i==2; x0=0.1+i*2.5
    ax.add_patch(FancyBboxPatch((x0,0.35),2.25,2.2,boxstyle="round,pad=0.02,rounding_size=0.12",fc=RED if act else '#EEF2F8',ec=RED if act else NAVY,lw=1.4))
    c='white' if act else NAVY
    ax.text(x0+1.12,2.15,l1,ha='center',fontsize=12.5,weight='bold',color=c)
    ax.text(x0+1.12,1.8,l2,ha='center',fontsize=9.5,color=c)
    ax.text(x0+1.12,1.05,l3,ha='center',va='center',fontsize=10.5,color=c,weight='bold' if act else 'normal')
    if i<4: ax.annotate('',xy=(x0+2.5,1.45),xytext=(x0+2.27,1.45),arrowprops=dict(arrowstyle='-|>',color=GRAY))
ax.text(6.25,0.05,'Unidad III — Capítulo IV: IA en la Ingeniería de Software. El agente del Lab 10 se conecta al mundo mediante MCP.',ha='center',fontsize=9.5,color='#444',style='italic')
plt.savefig('img/ruta.png',dpi=200,bbox_inches='tight'); plt.close()
# ---- métricas reales del tráfico MCP ----
ev=[json.loads(l) for l in open('ej/trazas/mcp_trafico.jsonl',encoding='utf-8')]
m=json.load(open('metricas_mcp.json'))
tools=next(e['msg']['result']['tools'] for e in ev if e['dir']=='servidor->host' and 'tools' in e['msg'].get('result',{}))
tok={t['name']:len(json.dumps(t,ensure_ascii=False))//4 for t in tools}
fig,axs=plt.subplots(1,2,figsize=(12.5,4.1),gridspec_kw={'width_ratios':[1.1,1]})
ax=axs[0]; met=[k for k in ['server/discover','tools/list','resources/read','tools/call']]
vals=[np.mean(m['latencia_ms'][k]) for k in met]; n=[len(m['latencia_ms'][k]) for k in met]
b=ax.bar(range(4),vals,color=[GRAY,BLUE,BLUE,GREEN]); ax.set_yscale('log')
for i_,(v,c) in enumerate(zip(vals,n)): ax.text(i_,v*1.15,f'{v:.1f} ms\n({c} llamada{"s" if c>1 else ""})',ha='center',fontsize=9)
ax.set_xticks(range(4)); ax.set_xticklabels(met,fontsize=9.5); ax.set_ylabel('Latencia media (ms, escala log)'); ax.set_ylim(1,4000)
ax.set_title('Latencia por método JSON-RPC (stdio)',fontsize=12,weight='bold',color=NAVY)
ax.text(0,1.5,'incluye el\narranque del\nservidor',ha='center',fontsize=8,color='white')
ax=axs[1]; it=sorted(tok.items(),key=lambda kv:kv[1])
ax.barh([k for k,_ in it],[v for _,v in it],color=RED)
for i_,(k,v) in enumerate(it): ax.text(v+3,i_,f'~{v} tokens',va='center',fontsize=9.5)
ax.set_xlim(0,max(tok.values())*1.35); ax.set_xlabel('Tamaño de la definición (≈ caracteres / 4)')
ax.set_title(f'Contexto que ocupa cada herramienta (total ~{sum(tok.values())} tokens)',fontsize=12,weight='bold',color=NAVY)
for a_ in axs:
    for s_ in ['top','right']: a_.spines[s_].set_visible(False)
plt.tight_layout(); plt.savefig('img/metricas_mcp.png',dpi=200,bbox_inches='tight'); plt.close()
print(tok, sum(tok.values()), m['mensajes'], m['bytes'])
# ---- semana ----
fig,ax=plt.subplots(figsize=(11,3.6))
dias=['Lun 23/11','Mar 24/11','Mié 25/11','Jue 26/11','Vie 27/11','Sáb 28/11']
tasks=[('Lectura previa',0,1,BLUE),('Sesión presencial de 100 min (según grupo)',1,5,RED),('Trabajo autónomo: E4–E8',1,5.6,'#7F9CC4'),('',5.6,6,GREEN)]
for i,(t,s,e,c) in enumerate(tasks[::-1]):
    ax.barh(i,e-s,left=s,color=c,edgecolor='white',height=0.6); ax.text(s+0.08,i,t,va='center',color='white',fontsize=10,weight='bold')
ax.text(5.55,0,'Entrega 23:59 (tag v1.1-mcp)',ha='right',va='center',fontsize=10,weight='bold',color=GREEN)
for x_,lab in [(1.5,'G1 Mar\n11:30'),(2.5,'G2 Mié\n18:30'),(4.5,'G3 Vie\n14:00')]: ax.text(x_,3.52,lab,ha='center',va='bottom',fontsize=8.5,color=RED)
ax.set_xticks([i+0.5 for i in range(6)]); ax.set_xticklabels(dias,fontsize=10); ax.set_xlim(0,6); ax.set_yticks([]); ax.set_ylim(-0.6,4.1)
for s in ['top','right','left']: ax.spines[s].set_visible(False)
for i in range(7): ax.axvline(i,color='#DDDDDD',lw=0.8,zorder=0)
ax.set_title('Plan de la semana 14: 23/11/2026 – 28/11/2026',fontsize=13,weight='bold',color=NAVY,pad=22)
plt.savefig('img/semana.png',dpi=200,bbox_inches='tight'); plt.close()

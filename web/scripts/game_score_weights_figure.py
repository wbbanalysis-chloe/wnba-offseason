# Draws web/public/figures/wnba-game-score/fig1_weights.png (run from the repo root).
# Weights are typed in from pipeline/wnba_game_score_weights.csv (version 1) and the
# 2026 shot values from the possession formulas in docs/decisions.md (ppp 1.06).
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
stats = ["Made 3","Made 2","Made FT","Missed FT","Missed FG","Off. rebound","Def. rebound","Assist","Steal","Block","Turnover","Foul"]
holl  = [2.7,1.7,1.0,-0.4,-0.7,0.7,0.3,0.7,1.0,0.7,-1.0,-0.4]
wnba  = [1.94,0.94,0.53,-0.47,-0.79,0.20,0.67,1.03,1.05,0.41,-1.03,-0.15]
B,O,T2,GR="#257de0","#f47230","#666666","#e6e6e6"
fig,ax=plt.subplots(figsize=(8,5.6),dpi=200)
y=list(range(len(stats)))[::-1]
for yi,h,w in zip(y,holl,wnba):
    ax.plot([h,w],[yi,yi],color="#c8c8c8",lw=2,zorder=1)
ax.scatter(holl,y,s=70,color=O,zorder=3,edgecolor="white",linewidth=2,label="Hollinger (NBA, set by judgment)")
ax.scatter(wnba,y,s=70,color=B,zorder=3,edgecolor="white",linewidth=2,label="WNBA Game Score (fit to WNBA data)")
ax.axvline(0,color="#999999",lw=1,zorder=0)
ax.set_yticks(y); ax.set_yticklabels(stats,fontsize=10,color="#191919")
ax.axhline(6.5,color=GR,lw=1,ls="--")
ax.text(-1.25,11.35,"Shots: 2026 values,\nreset each season",fontsize=8,color=T2,ha="left",va="top")
ax.text(-1.25,6.35,"Everything else:\nfixed weights",fontsize=8,color=T2,ha="left",va="top")
ax.set_xlabel("Points of Game Score per event",fontsize=10,color=T2)
ax.set_xlim(-1.3,2.95)
ax.grid(axis="x",color=GR,lw=0.8); ax.set_axisbelow(True)
for s in ["top","right","left"]: ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#bbbbbb"); ax.tick_params(colors=T2,length=0)
ax.legend(loc="upper center",bbox_to_anchor=(0.45,1.1),ncol=2,frameon=False,fontsize=9)
fig.tight_layout()
fig.savefig("web/public/figures/wnba-game-score/fig1_weights.png",facecolor="white")

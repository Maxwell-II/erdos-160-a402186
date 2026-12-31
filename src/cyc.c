// tabu search: colour 1..n with k colours so each L-AP sees >= q colours. args: n0 k L q seconds seed outdir
// climbs: when n is solved, writes it and tries n+1 (keeping the colouring, new end random; or shifting)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#define MN 400
#define MA 40000
static int n,k,L,q,nap,ap[MA][8],deg[MN],inc[MN][MN*3]; static int col[MN],cnt[MA][20],dis[MA],delta[MN][20]; static long tabu[MN][20];
static uint64_t s; static uint32_t rnd(){s^=s<<13;s^=s>>7;s^=s<<17;return s>>32;}
static void build(){nap=0;memset(deg,0,sizeof deg);for(int d=1;2*d<n;d++)for(int a=0;a<n;a++){for(int t=0;t<L;t++){int v=(a+t*d)%n;ap[nap][t]=v;inc[v][deg[v]++]=nap;}nap++;}}
static inline void contrib(int p,int sg){for(int t=0;t<L;t++){int v=ap[p][t],o=col[v];int d0=dis[p]-(cnt[p][o]==1);int bad=dis[p]<q;for(int c=0;c<k;c++)if(c!=o){int d=d0+(cnt[p][c]==0);delta[v][c]+=sg*((d<q)-bad);}}}
static int init(){int cost=0;memset(cnt,0,sizeof cnt);memset(delta,0,sizeof delta);memset(tabu,0,sizeof tabu);for(int p=0;p<nap;p++){dis[p]=0;for(int t=0;t<L;t++)if(!cnt[p][col[ap[p][t]]]++)dis[p]++;cost+=dis[p]<q;contrib(p,1);}return cost;}
static char*od;static int dump(){char f[200];sprintf(f,"%s/c_%d_%d_%d_%d.txt",od,L,q,k,n);FILE*g=fopen(f,"w");for(int i=0;i<n;i++)fprintf(g,"%d ",col[i]);fprintf(g,"\n");fclose(g);return 0;}
int main(int c_,char**v){n=atoi(v[1]);od=v[7];k=atoi(v[2]);L=atoi(v[3]);q=atoi(v[4]);double T=atof(v[5]);s=atoi(v[6])*7919+12345;for(int i=0;i<20;i++)rnd();
 time_t t0=time(0);int best_n=0;for(int i=0;i<n;i++)col[i]=rnd()%k;
 while(time(0)-t0<T){build();int cost=init(),best=cost;long it=0,last=0;int restart=0;
  while(cost){it++;if(!(it&1023)&&time(0)-t0>=T)break;
   int bc=1<<30,bv=-1,bk=0,nb=0;
   for(int i=0;i<n;i++){int o=col[i];for(int c=0;c<k;c++)if(c!=o){int d=delta[i][c];if(d>bc)continue;if(tabu[i][c]>it&&cost+d>=best)continue;if(d<bc){bc=d;nb=1;bv=i;bk=c;}else if(rnd()%++nb==0){bv=i;bk=c;}}}
   if(bv<0)continue;int o=col[bv];
   for(int x=0;x<deg[bv];x++)contrib(inc[bv][x],-1);
   for(int x=0;x<deg[bv];x++){int p=inc[bv][x];if(!--cnt[p][o])dis[p]--;if(!cnt[p][bk]++)dis[p]++;}
   col[bv]=bk;for(int x=0;x<deg[bv];x++)contrib(inc[bv][x],1);
   for(int c=0;c<k;c++)delta[bv][c]=0;
   for(int x=0;x<deg[bv];x++){int p=inc[bv][x];int d0=dis[p]-(cnt[p][bk]==1),bad=dis[p]<q;for(int c=0;c<k;c++)if(c!=bk)delta[bv][c]+=((d0+(cnt[p][c]==0))<q)-bad;}
   cost+=bc;tabu[bv][o]=it+4+rnd()%8+cost/2;
   if(cost<best){best=cost;last=it;}
   if(it-last>400000){restart=1;break;}}
  if(!cost){best_n=n;return printf("cyc L=%d q=%d k=%d m=%d OK it=%ld\n",L,q,k,n,it),dump();char f[200];sprintf(f,"%s/w_%d_%d_%d_%d.txt",v[7],L,q,k,n);FILE*g=fopen(f,"w");for(int i=0;i<n;i++)fprintf(g,"%d ",col[i]);fprintf(g,"\n");fclose(g);
    if(rnd()&1){memmove(col+1,col,n*sizeof(int));col[0]=rnd()%k;}else col[n]=rnd()%k;n++;}
  else if(restart){if(rnd()%3==0)for(int i=0;i<n;i++)col[i]=rnd()%k;else for(int j=0;j<n/4;j++)col[rnd()%n]=rnd()%k;}
 }
 printf("cyc L=%d q=%d k=%d m=%d no\n",L,q,k,n);}

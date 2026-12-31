// tabu on the circle Z_m (m odd): colour residues so that x -> col[x mod m] is a valid colouring of 1..3m (4-term APs, >=3 colours).
// step d with 3d != 0 mod m: four distinct residues, need 3 colours. 3d == 0: three residues, need all 3 different.
// args: m k seconds seed outdir [start word file -> optional]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#define MN 400
#define MA 60000
static int n,k,nap,ap[MA][4],len[MA],deg[MN],inc[MN][MN*3],col[MN],cnt[MA][24],dis[MA],delta[MN][24];static long tabu[MN][24];
static uint64_t s;static uint32_t rnd(){s^=s<<13;s^=s>>7;s^=s<<17;return s>>32;}
static void build(){for(int d=1;2*d<n;d++){int g=3*d%n==0;for(int a=0;a<(g?n/3:n);a++){len[nap]=g?3:4;for(int t=0;t<len[nap];t++){int v=(a+t*d)%n;ap[nap][t]=v;inc[v][deg[v]++]=nap;}nap++;}}}
static inline void contrib(int p,int sg){int bad=dis[p]<3;for(int t=0;t<len[p];t++){int v=ap[p][t],o=col[v],d0=dis[p]-(cnt[p][o]==1);for(int c=0;c<k;c++)if(c!=o)delta[v][c]+=sg*((d0+(cnt[p][c]==0)<3)-bad);}}
int main(int c_,char**v){n=atoi(v[1]);k=atoi(v[2]);double T=atof(v[3]);s=atoi(v[4])*7919+12345;for(int i=0;i<20;i++)rnd();
 time_t t0=time(0);build();int gb=1<<30;
 for(;;){for(int i=0;i<n;i++)col[i]=rnd()%k;int cost=0;memset(cnt,0,sizeof cnt);memset(delta,0,sizeof delta);memset(tabu,0,sizeof tabu);
  for(int p=0;p<nap;p++){dis[p]=0;for(int t=0;t<len[p];t++)if(!cnt[p][col[ap[p][t]]]++)dis[p]++;cost+=dis[p]<3;contrib(p,1);}
  int best=cost;long it=0,last=0;
  while(cost){it++;if(!(it&1023)&&time(0)-t0>=T){printf("cyc k=%d m=%d no (best %d)\n",k,n,gb);return 1;}
   int bc=1<<30,bv=-1,bk=0,nb=0;
   for(int i=0;i<n;i++){int o=col[i];for(int c=0;c<k;c++)if(c!=o){int d=delta[i][c];if(d>bc)continue;if(tabu[i][c]>it&&cost+d>=best)continue;if(d<bc){bc=d;nb=1;bv=i;bk=c;}else if(rnd()%++nb==0){bv=i;bk=c;}}}
   if(bv<0)continue;int o=col[bv];
   for(int x=0;x<deg[bv];x++)contrib(inc[bv][x],-1);
   for(int x=0;x<deg[bv];x++){int p=inc[bv][x];if(!--cnt[p][o])dis[p]--;if(!cnt[p][bk]++)dis[p]++;}
   col[bv]=bk;for(int x=0;x<deg[bv];x++)contrib(inc[bv][x],1);
   for(int c=0;c<k;c++)delta[bv][c]=0;
   for(int x=0;x<deg[bv];x++){int p=inc[bv][x];int d0=dis[p]-(cnt[p][bk]==1),bad=dis[p]<3;for(int c=0;c<k;c++)if(c!=bk)delta[bv][c]+=((d0+(cnt[p][c]==0))<3)-bad;}
   cost+=bc;tabu[bv][o]=it+3+rnd()%8+cost/2;if(cost<best){best=cost;last=it;if(best<gb)gb=best;}
   if(it-last>300000)break;}
  if(!cost){char f[200];sprintf(f,"%s/c_%d_%d.txt",v[5],k,n);FILE*g=fopen(f,"w");for(int i=0;i<n;i++)fprintf(g,"%d ",col[i]);fprintf(g,"\n");fclose(g);printf("cyc k=%d m=%d OK -> M(%d)>=%d\n",k,n,k,3*n);return 0;}}}

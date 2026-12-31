// Exhaustive search, no SAT solver. Is there a k-colouring of 1..n with every L-term AP having at least L-1 colours?
// Rule used: in each AP at most ONE pair of equal colours. Forward checking on colour sets, fewest-options-first.
// Colour names: a new colour is only tried as the lowest unused one. usage: dfs n k L [part parts depth]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint32_t u32; typedef uint64_t u64;
#ifndef MN
#define MN 56
#endif
static int n,k,L,nap,(*ap)[8],deg[MN],inc[MN][300]; static u32 full;
#ifndef MA
#define MA 512
#endif
typedef struct{u32 dom[MN];int8_t col[MN];int nset,used;uint8_t eq[MA],seen[MA];}St;
static St st[MN]; static u64 nodes,sols; static int part,parts=1,cutd=-1; static u64 cutc; static int first[MN];
// assign v=c in S, propagate; returns 0 on conflict
static int put(St*S,int v0,int c0){int qv[MN],qc[MN],h=0,t=0;qv[t]=v0;qc[t++]=c0;S->dom[v0]=1u<<c0;
 while(h<t){int v=qv[h],c=qc[h++];u32 b=1u<<c;S->col[v]=c;S->nset++;if(c>=S->used)S->used=c+1;
  for(int x=0;x<deg[v];x++){int p=inc[v][x];int hit=(S->seen[p]&b)!=0;if(hit&&S->eq[p])return 0;
   S->seen[p]|=b;if(hit)S->eq[p]=1;
   if(S->eq[p]){u32 rm=S->seen[p];for(int i=0;i<L;i++){int u=ap[p][i];if(S->col[u]<0&&(S->dom[u]&rm)){int was=__builtin_popcount(S->dom[u]);S->dom[u]&=~rm;int now=__builtin_popcount(S->dom[u]);if(!now)return 0;
        if(now==1&&was>1){qv[t]=u;qc[t++]=__builtin_ctz(S->dom[u]);}}}}}}
 return 1;}
static void rec(int d){St*S=&st[d];nodes++;
 if(d==cutd){if((int)(cutc++%parts)!=part)return;}
 int bv=-1,bs=99,bd=0;u32 lim=S->used<k?(2u<<S->used)-1:full;
 for(int v=0;v<n;v++)if(S->col[v]<0){int s=__builtin_popcount(S->dom[v]&lim);int cd=-abs(2*v-n+1);if(s<bs||(s==bs&&cd>bd)){bs=s;bv=v;bd=cd;}}
 if(bv<0){if(!sols++){for(int i=0;i<n;i++)printf("%d ",S->col[i]);printf("\n");fflush(stdout);}return;}
 u32 m=S->dom[bv]&lim;
 while(m){int c=__builtin_ctz(m);m&=m-1;St*N=&st[d+1];memcpy(N,S,sizeof(St));if(put(N,bv,c))rec(d+1);if(sols)return;}}
int main(int a,char**v){n=atoi(v[1]);k=atoi(v[2]);L=atoi(v[3]);if(a>6){part=atoi(v[4]);parts=atoi(v[5]);cutd=atoi(v[6]);}
 full=(1u<<k)-1;ap=calloc(4096,sizeof*ap);
 for(int d=1;(L-1)*d<n;d++)for(int s=0;s+(L-1)*d<n;s++){for(int t=0;t<L;t++){ap[nap][t]=s+t*d;inc[s+t*d][deg[s+t*d]++]=nap;}nap++;if(nap>MA||n>MN||k>8)return 9;}
 St*S=&st[0];memset(S,0,sizeof*S);for(int i=0;i<n;i++){S->dom[i]=full;S->col[i]=-1;}
 rec(0);printf("n=%d k=%d L=%d part %d/%d: %s nodes=%llu\n",n,k,L,part,parts,sols?"FOUND":"NONE",(unsigned long long)nodes);return 0;}

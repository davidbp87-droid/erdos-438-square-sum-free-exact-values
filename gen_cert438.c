#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#define MAXV 256
#define WORDS 4
static int N, target, nv;
static int verts[MAXV];
static uint64_t adj[MAXV][WORDS];
static FILE *out;
static long nodes=0, leaves=0, branches=0;
static int best=0;
typedef struct { uint64_t w[WORDS]; } Mask;
static int popcnt_mask(Mask m){int s=0;for(int i=0;i<WORDS;i++)s+=__builtin_popcountll(m.w[i]);return s;}
static int is_empty(Mask m){for(int i=0;i<WORDS;i++)if(m.w[i])return 0;return 1;}
static int has(Mask m,int v){return (m.w[v/64]>>(v%64))&1ULL;}
static Mask and_mask(Mask a,Mask b){Mask r;for(int i=0;i<WORDS;i++)r.w[i]=a.w[i]&b.w[i];return r;}
static Mask adj_mask(int v){Mask r;for(int i=0;i<WORDS;i++)r.w[i]=adj[v][i];return r;}
static int first_bit(Mask m){for(int i=0;i<nv;i++)if(has(m,i))return i;return -1;}
static int degree_in(Mask m,int v){return popcnt_mask(and_mask(m,adj_mask(v)));}
/* Greedy clique-cover bound: partition mask into cliques.
   Start each clique with the smallest-index remaining vertex; repeatedly
   add the candidate (common neighbour of clique members, still remaining)
   with most neighbours inside the candidate set, ties by smallest index.
   Returns number of cliques. The checker re-derives and verifies this
   partition; the bound is valid for ANY clique partition. */
static int clique_cover_bound(Mask mask){
    int bound=0; Mask m=mask;
    while(!is_empty(m)){
        int v=first_bit(m);
        Mask cand=and_mask(m,adj_mask(v));
        m.w[v/64]&=~(1ULL<<(v%64));
        while(!is_empty(cand)){
            int u=-1,bestd=-1;
            for(int w=0;w<nv;w++) if(has(cand,w)){
                int d=popcnt_mask(and_mask(cand,adj_mask(w)));
                if(d>bestd){bestd=d;u=w;}
            }
            m.w[u/64]&=~(1ULL<<(u%64));
            cand=and_mask(cand,adj_mask(u));
        }
        bound++;
    }
    return bound;
}
static void rec(Mask mask,int cur){
    nodes++;
    int reds[MAXV]; int nred=0;
    while(1){
        if(is_empty(mask)) break;
        int found=-1;
        for(int v=0;v<nv;v++) if(has(mask,v)){
            if(degree_in(mask,v)<=1){found=v;break;}
        }
        if(found<0) break;
        reds[nred++]=found;
        Mask nb=and_mask(mask,adj_mask(found));
        for(int i=0;i<WORDS;i++) mask.w[i]&=~nb.w[i];
        mask.w[found/64]&=~(1ULL<<(found%64));
        cur++;
    }
    if(is_empty(mask)){
        if(cur>best)best=cur;
        fprintf(out,"R"); for(int i=0;i<nred;i++)fprintf(out," %d",verts[reds[i]]);
        fprintf(out," ; L\n"); leaves++; return;
    }
    if(cur+clique_cover_bound(mask)<=target){
        fprintf(out,"R"); for(int i=0;i<nred;i++)fprintf(out," %d",verts[reds[i]]);
        fprintf(out," ; L\n"); leaves++; return;
    }
    int v=-1,bestd=-1;
    for(int w=0;w<nv;w++) if(has(mask,w)){
        int d=degree_in(mask,w);
        if(d>bestd){bestd=d;v=w;}
    }
    fprintf(out,"R"); for(int i=0;i<nred;i++)fprintf(out," %d",verts[reds[i]]);
    fprintf(out," ; B %d\n",verts[v]); branches++;
    Mask inc=mask; Mask nb=and_mask(mask,adj_mask(v));
    for(int i=0;i<WORDS;i++) inc.w[i]&=~nb.w[i];
    inc.w[v/64]&=~(1ULL<<(v%64));
    rec(inc,cur+1);
    Mask exc=mask; exc.w[v/64]&=~(1ULL<<(v%64));
    rec(exc,cur);
}
int main(int argc,char**argv){
    N=atoi(argv[1]); target=atoi(argv[2]);
    out=fopen(argv[3],"w");
    int sq[10000]={0};
    for(int s=2;s*s<=2*N;s++)sq[s*s]=1;
    nv=0;
    for(int a=1;a<=N;a++) if(!(2*a<=2*N&&sq[2*a])) verts[nv++]=a;
    memset(adj,0,sizeof(adj));
    for(int i=0;i<nv;i++)for(int j=0;j<nv;j++)
        if(i!=j&&verts[i]+verts[j]<=2*N&&sq[verts[i]+verts[j]])
            adj[i][j/64]|=1ULL<<(j%64);
    fprintf(out,"# cert438 N=%d target=%d vertices=%d\n",N,target,nv);
    fprintf(out,"# preorder nodes: R <forced takes...> ; B <branch vertex> | L (leaf)\n");
    Mask full; for(int i=0;i<WORDS;i++)full.w[i]=0;
    for(int i=0;i<nv;i++)full.w[i/64]|=1ULL<<(i%64);
    printf("N=%d target=%d nv=%d root_bound=%d\n",N,target,nv,clique_cover_bound(full));
    rec(full,0);
    fclose(out);
    printf("nodes=%ld branches=%ld leaves=%ld best=%d\n",nodes,branches,leaves,best);
    return best==target?0:1;
}

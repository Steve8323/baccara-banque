/* Full 6-deck, 3-player, traditional baccara banque. Conditional actions unweighted.
   Aggregate integer counts into a common (312)_9 denominator. */
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
typedef __int128 I;
typedef long long L;
typedef struct {int a,b,t,k,lo,hi,mul;} Pair;
typedef struct {I a,b,c,d;} Entry;
static Entry table[12][12][44][6][6];
static int cmp(int a,int b){return (a>b)-(a<b);}
static void field(I x){
  char buf[64],*end=buf+sizeof(buf)-1,*p=end; *p=0;
  if(x<0){putchar('-');x=-x;}
  do{*--p='0'+(int)(x%10);x/=10;}while(x);
  fputs(p,stdout);
}
static int take(int *c,Pair p){
  int n=c[p.a]--; return p.mul*n*c[p.b]--;
}
static void restore(int *c,Pair p){c[p.a]++;c[p.b]++;}
int main(int argc,char **argv){
  int decks=argc==1?6:atoi(argv[1]);
  assert(decks>=1 && decks<=12);
  int c[10],N=decks*52;
  for(int i=0;i<10;i++)c[i]=(i?4:16)*decks;
  Pair h[55]; int len=0,types=0;
  for(int a=0;a<10;a++)for(int b=a;b<10;b++){
    int v=(a+b)%10, k=v==5?++types:0;
    h[len++]=(Pair){a,b,v,k,v>=8?11:v>=6?10:0,v>=8?11:v>=5?10:9,1+(a!=b)};
  }
  int j=-1;
  for(int l=0;l<55;l++){
    Pair z=h[l]; if(z.t>=8) continue;
    ++j; int bank=z.t;
    int diff[10][10];
    for(int v=0;v<10;v++)for(int r=0;r<10;r++)diff[v][r]=cmp(v,(bank+r)%10)-cmp(v,bank);
    L f=take(c,z);
    for(int g=0;g<55;g++){
      Pair p=h[g]; L fp=f*take(c,p);
      for(int u=0;u<55;u++){
        Pair q=h[u]; if(p.t>=8 && q.t>=8)continue;
        L fq=fp*take(c,q);
        if(fq){
          int base[10]={0};
          for(int v=0;v<10;v++)for(int r=0;r<10;r++)base[v]+=c[r]*diff[v][r];
          for(int s=p.lo;s<=p.hi;s++){
            int m=N-6-(s<10);
            L fs=fq*(s<10?c[s]:1);
            if(!fs)continue;
            if(s<10)c[s]--;
            int v=(p.t+(s<10?s:0))%10;
            for(int t=q.lo;t<=q.hi;t++){
              int w=(q.t+(t<10?t:0))%10;
              int n=m-(t<10);
              I wt=(I)fs*(t<10?c[t]:1);
              if(n>=N-7)wt*=N-8;
              if(n==N-6)wt*=N-7;
              Entry *e=&table[s][t][j][p.k][q.k];
              if(s!=11){
                e->a+=wt*n*cmp(v,bank);
                e->c+=wt*(base[v]-(s<10?diff[v][s]:0)-(t<10?diff[v][t]:0));
              }
              if(t!=11){
                e->b+=wt*n*cmp(w,bank);
                e->d+=wt*(base[w]-(s<10?diff[w][s]:0)-(t<10?diff[w][t]:0));
              }
            }
            if(s<10)c[s]++;
          }
        }
        restore(c,q);
      }
      restore(c,p);
    }
    restore(c,z);
  }
  assert(j==43 && types==5);
  for(int s=0;s<12;s++)for(int t=0;t<12;t++)for(int b=0;b<44;b++)
  for(int i=0;i<6;i++)for(int k=0;k<6;k++){
    Entry e=table[s][t][b][i][k];
    if(e.a||e.b||e.c||e.d){
      printf("%d %d %d %d %d ",s,t,b,i,k);
      field(e.a);putchar(' ');field(e.b);putchar(' ');field(e.c);putchar(' ');field(e.d);putchar('\n');
    }
  }
  return 0;
}

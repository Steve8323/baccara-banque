/* Independent finite-shoe audit for traditional six-deck baccara banque.
   Condition on visible third cards first, then deal the six hidden values.
   Enumerate both orderings of the Banker hand through the outer pair loop,
   and all 100 ordered initial hands independently for each Player.
   The eight-card multiplicity fits int64_t since 96^8 < 2^63.
   Nine-card totals, including padding and signed outcomes, use __int128.
*/
#include <stdio.h>
#include <stdint.h>
#include <assert.h>

typedef __int128 Wide;
typedef int64_t Count;
typedef struct { int a, b, total, id; } Hand;
typedef struct { Wide e1, e2, d1, d2, mass; } Cell;
static int deck[10] = {96,24,24,24,24,24,24,24,24,24};
static Hand hand[12][100];
static int used[12];
static Wide live, sum[2][2], nat[2], total;
static int dealt[6];

static int result(int x,int y) { return (x>y)-(x<y); }
static Wide pad(int n) {
    Wide m=1;
    for (int k=n;k<9;k++) m*=312-k;
    return m;
}
static void decimal(Wide n,FILE *out) {
    char b[50], *p=b+sizeof b;
    *--p=0;
    if(n<0){ fputc('-',out); n=-n; }
    do { *--p=(char)('0'+(int)(n%10)); n/=10; } while (n);
    fputs(p,out);
}
/* Reference incidence count uses the round-robin *physical* deal order.
   Neither signal eligibility nor the composition chart is used here. */
static void original_order(int slot,Count multiplicity) {
    if (slot==6) {
        int x=(dealt[0]+dealt[3])%10;
        int y=(dealt[1]+dealt[4])%10;
        int z=(dealt[2]+dealt[5])%10;
        total+=multiplicity;
        if (z<8 && (x<8 || y<8)) live+=multiplicity;
        if (z>=8 || x>=8) nat[0]+=multiplicity*result(x,z);
        if (z>=8 || y>=8) nat[1]+=multiplicity*result(y,z);
        return;
    }
    for (int v=0;v<10;v++) {
        dealt[slot]=v;
        Count weight=deck[v]--;
        original_order(slot+1,multiplicity*weight);
        deck[v]++;
    }
}
static void make_hands(void) {
    /* Complementary first cards have the same type label. */
    const int labels[10]={1,2,3,3,2,1,4,5,5,4};
    for (int x=0;x<10;x++) for (int y=0;y<10;y++) {
        int p=(x+y)%10;
        for (int s=0;s<12;s++) {
            if (s==11 ? p<8 : s==10 ? (p<5 || p>7) : p>5) continue;
            Hand h={x,y,s==11?-1:s==10?p:(p+s)%10,p==5?labels[x]:0};
            hand[s][used[s]++]=h;
        }
    }
    for(int s=0;s<12;s++) assert(used[s]==(s==11?20:s==10?30:60));
}
/* Public draw values have already been removed. Player naturals contribute
   zero here because the separate natural ledger cancels seat by seat. */
static void hidden(int s,int t,int a,int b,Count visible,Cell bins[6][6]) {
    int ht=(a+b)%10;
    Count bw=visible*(deck[a]--);
    bw*=deck[b]--;
    for (int l=0;l<used[s];l++) {
        Hand p=hand[s][l];
        Count w=bw*(deck[p.a]--);
        w*=deck[p.b]--;
        int x=p.total<0?0:result(p.total,ht);
        for (int r=0;r<used[t];r++) {
            Hand q=hand[t][r];
            Count n=w*(deck[q.a]--);
            n*=deck[q.b]--;
            int y=q.total<0?0:result(q.total,ht);
            int win1=0,win2=0,m=0;
            /* Every legal Banker third value, weighted by remaining copies. */
            for (int g=0;g<10;g++) {
                int z=(ht+g)%10;
                int f=deck[g];
                m+=f;
                if (p.total>=0) win1+=f*result(p.total,z);
                if (q.total>=0) win2+=f*result(q.total,z);
            }
            assert(m==306-(s<10)-(t<10));
            Cell *k=&bins[p.id][q.id];
            Wide weight=(Wide)n*m;
            k->mass+=weight;
            k->e1+=weight*x;
            k->e2+=weight*y;
            k->d1+=(Wide)n*win1-weight*x;
            k->d2+=(Wide)n*win2-weight*y;
            deck[q.b]++; deck[q.a]++;
        }
        deck[p.b]++; deck[p.a]++;
    }
    deck[b]++; deck[a]++;
}
int main(void) {
    original_order(0,1);
    assert(total*pad(6)==pad(0) && nat[0]==0 && nat[1]==0);
    make_hands();
    unsigned rows=0;
    for(int s=0;s<12;s++) for(int t=0;t<12;t++) {
        if (s==11 && t==11) continue;
        Count seen=1;
        if (s<10) seen*=deck[s]--;
        if (t<10) seen*=deck[t]--;
        Wide boost=pad(7+(s<10)+(t<10));
        int bno=0;
        for (int a=0;a<10;a++) for(int b=a;b<10;b++) {
            if ((a+b)%10>=8) continue;
            Cell bins[6][6]={0};
            hidden(s,t,a,b,seen,bins);
            if(a!=b) hidden(s,t,b,a,seen,bins);
            for(int i=0;i<6;i++) for(int k=0;k<6;k++) {
                Cell r=bins[i][k];
                for(int u=0;u<2;u++) for(int v=0;v<2;v++)
                    if ((!i || u==(s<10)) && (!k || v==(t<10)))
                        sum[u][v]+=boost*r.mass;
                if(!(r.e1 || r.e2 || r.d1 || r.d2)) continue;
                printf("%d %d %d %d %d ",s,t,bno,i,k);
                decimal(boost*r.e1,stdout); putchar(' ');
                decimal(boost*r.e2,stdout); putchar(' ');
                decimal(boost*r.d1,stdout); putchar(' ');
                decimal(boost*r.d2,stdout); putchar('\n');
                rows++;
            }
            bno++;
        }
        assert(bno==44);
        if(t<10) deck[t]++;
        if(s<10) deck[s]++;
    }
    for(int x=0;x<10;x++) assert(deck[x]==(x==0?96:24));
    for(int u=0;u<2;u++) for(int v=0;v<2;v++) assert(sum[u][v]==live*pad(6));
    fprintf(stderr,"Ordered enumeration: %u rows, live ",rows);
    decimal(live*pad(6),stderr); fputs(" of ",stderr); decimal(pad(0),stderr);
    fputs(", natural settlement zero each, all four incidence checks passed.\n",stderr);
    return fflush(stdout) || ferror(stdout);
}

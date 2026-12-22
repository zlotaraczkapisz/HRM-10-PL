/* Tryby HRM-10: 0 zwykly, 1 zwarcie, 2 porownanie, 3 ogniwo, 4 dobieranie */
typedef unsigned int u32; typedef unsigned char u8; typedef int i32;
#include "img.h"
#define SYS   0x200004c0u
#define RD(a) (*(volatile u32*)(a))
#define RF(a) (*(volatile float*)(a))
#define LANG  RD(SYS+0x100)
#define SCR   RD(SYS+0x110)
#define GRP   RD(SYS+8)
#define VOLT  RF(SYS+0x9dc)
#define HOLD  RD(0x200000fc)
#define LABEL RD(0x20000120)
#define MS    RD(0x200003c0)
#define NMAX 60
#define XRAW  RF(0x20000e28)   /* reaktancja z firmware, 1 kHz: cewka +, kondensator - */
#define RELOFF RD(0x20013268)
#define RLABEL RD(0x20013270)
#define W 6197.1142f   /* 2*pi*986.3 Hz: TIM6 = 72 MHz / 73 / 1000 probek, a nie rowne 1000 Hz */
#define CAPM (s->mode==5||s->mode==7)
#define CAPm (m==5||m==7)
#define PSC1 (*(volatile u32*)0x40012c28u)
#define PSC6 (*(volatile u32*)0x40001028u)
struct S { u32 mode; float cur, prev, min, ref; u32 cnt, open, stable, fresh, tbeep, thint, near_, n, dirty; char txt[56]; float r[NMAX]; float x, x0, xref; u32 rel, lab, vunit, vlab, top, tunit; u32 done, nrow, sav, tsav, gr, lf, p1; };
#define s ((struct S*)0x20013280u)
#define FIL_   ((void*)0x20013440u)              /* 2088 B, zerowane przy starcie */
#define f_open  ((int(*)(void*,const char*,u32))0x801aa55u)
#define f_lseek ((int(*)(void*,u32))0x801a8d5u)
#define f_gets  ((char*(*)(char*,int,void*))0x801a891u)
#define f_printf ((int(*)(void*,const char*,...))0x801ac07u)
#define f_sync  ((int(*)(void*))0x801b121u)
#define FSOK RD(SYS+0x9cc)
#define TMV(i) RD(SYS+0x9f8+4*(i))
#define set_col  ((void(*)(u32,u32,u32))0x8027e95u)
#define img_col  ((void(*)(u32,u32,u32))0x8027d8du)
#define img_opa  ((void(*)(u32,u32,u32))0x8027da5u)
#define set_src  ((void(*)(u32,const void*))0x80233bbu)
#define hide     ((void(*)(u32,u32))0x8024801u)
#define show     ((void(*)(u32,u32))0x8024d09u)
#define VBOX RD(0x20000130)
#define VMINUS RD(0x20001b90)
#define set_text ((void(*)(u32,const char*))0x8024001u)
#define beep     ((void(*)(u32))0x8007ed1u)
#define usbpoll  ((void(*)(void))0x8010929u)
static const char *const HINT[2][8]={
 {"Tryb zwykły","ZWARCIE / dół: kasuj min","PORÓWNAJ / dół: wzór","OGNIWO / dół: grupa","PARY / dół: od nowa","KONDENS. / dół: wzór","CEWKA / dół: wzór","KOND. 125 Hz / dół: wzór"},
 {"Normal mode","SHORT / down: clear min","COMPARE / down: set ref","CELL / down: group","MATCH / down: restart","CAPACITOR / down: ref","COIL / down: ref","CAP 125 Hz / down: ref"}};
static char *ps(char*p,const char*q){ while(*q){ *p++=*q++; } return p; }
static char *pu(char*p,u32 v,int w){ char t[10];int i=0; do{t[i++]='0'+v%10;v/=10;}while(v||i<w); while(i)*p++=t[--i]; return p; }
static char *pdec(char*p,u32 v,u32 div,int w){ p=pu(p,v/div,1);*p++='.';return pu(p,v%div,w); }
static char *pr(char*p,float r){
  if(r<1.0f){ p=pdec(p,(u32)(r*100000.0f+0.5f),100,2); return ps(p,"mΩ"); }
  if(r<100.0f) p=pdec(p,(u32)(r*1000.0f+0.5f),1000,3); else p=pdec(p,(u32)(r*10.0f+0.5f),10,1);
  return ps(p,"Ω"); }
static char *pp(char*p,float x,float ref){
  float d=(x-ref)/ref*1000.0f; *p++= d<0?'-':'+'; if(d<0)d=-d; if(d>9999.0f)d=9999.0f;
  p=pdec(p,(u32)(d+0.5f),10,1); *p++='%'; return p; }
static char *p3(char*p,float v){ if(v<10.0f)return pdec(p,(u32)(v*100.0f+0.5f),100,2); if(v<100.0f)return pdec(p,(u32)(v*10.0f+0.5f),10,1); return pu(p,(u32)(v+0.5f),1); }
/* ta sama tablica kalibracji, ktorej firmware uzywa dla R: punkty 1m,10m,100m,1,10,100,1000 om */
static float xcal(float x){
  float R=RF(0x20000e38),m=x*x+R*R,g,n=0.001f; __asm__("vsqrt.f32 %0,%1":"=t"(m):"t"(m));
  if(!(m>0.001f&&m<1200.0f))return x;
  volatile float*y=(volatile float*)(SYS+0xc8); int i=0; while(i<5&&m>=y[i+1]){ i++; n*=10.0f; }
  float d=y[i+1]-y[i]; if(!(d>0))return x;
  g=(n+(m-y[i])*9.0f*n/d)/m; return g>0.85f&&g<1.15f?x*g:x; }
/* ESR ponizej 1% reaktancji: ponizej mozliwosci miernika */
static int esr0(void){ float a=s->x-s->x0; if(a<0)a=-a; return s->cur<a*0.01f; }
/* C w uF albo L w uH; 0 = nie ma */
static float lc(void){ float x=s->x-s->x0; if(CAPM){ x=-x; if(s->mode==7)x*=0.125f; return (x>0.000005f&&x<1000.0f)?1000000.0f/(W*x):0; } return (x>0.000005f&&x<1000.0f)?x*(1000000.0f/W):0; }
/* ESR typowego elektrolitu: 0 maly, 1 sredni, 2 duzy (prog zalezy od pojemnosci) */
static u32 esr(float x,float c){ float g=(s->mode==7?300.0f:100.0f)/c; if(g<0.02f)g=0.02f; return x<=g?0:x<=g*2.5f?1:2; }
/* 0 dobre, 1 srednie, 2 zuzyte, 3 niskie U, 4 wysokie U */
static u32 judge(float r){
  volatile float*g=(volatile float*)(SYS+0xc+16*GRP); float v=VOLT; if(v<0)v=-v;
  if(v<g[1])return 3; if(v>g[0])return 4;
  float m=g[2]; return r<=m?0: r<=m*1.5f?1:2; }
static const char *const J[2][5]={{"DOBRE","ŚREDNIE","ZUŻYTE","NISKIE U","WYSOKIE U"},{"GOOD","FAIR","WORN","LOW U","HIGH U"}};
void render(void){
  char t[56],*p=t; u32 L=LANG?1:0, m=s->mode; float c=s->cur; int on=c<1000.0f&&!s->open;
  if(!m||SCR!=1)return;
  if(s->sav&&MS-s->tsav<1500u){ if(s->sav==1){ p=ps(p,L?"Saved no ":"Zapisano nr "); p=pu(p,s->nrow-1,1); } else p=ps(p,L?"Not saved":"Nie zapisano: brak miejsca"); }
  else if(MS-s->thint<3000u) p=ps(p,HINT[L][m]);
  else if(m==1){ p=ps(p,L?"SHORT":"ZWARCIE"); if(on&&s->stable&&s->min<1000.0f){ p=ps(p,"  "); p=pp(p,c,s->min); p=ps(p,L?" vs min":" od min"); } }
  else if(m==2){ if(!(s->ref>0)) p=ps(p,L?"COMPARE: no ref":"PORÓWNAJ: brak wzoru"); else { p=ps(p,L?"Ref ":"Wzór "); p=pr(p,s->ref); } }
  else if(m==3){ float q=RF(SYS+0x14+16*GRP)*1000.0f; *p++='M'; p=pu(p,GRP+1,1); p=ps(p,L?" max ":" do ");
    if(q>=1.0f&&q<1000.0f){ p=pu(p,(u32)(q+0.5f),1); p=ps(p,"mΩ"); } else p=pr(p,q*0.001f); p=ps(p,": ");
    p=ps(p,on&&s->stable?J[L][judge(c)]:"--"); }
  else if(m==4){ if(!s->n) p=ps(p,L?"MATCH: cell 1":"PARY: ogniwo 1");
    else { p=ps(p,L?"Cell ":"Ogniwo "); p=pu(p,s->n,1); p=ps(p,"  "); if(s->near_)p=pp(p,s->r[s->n-1],s->r[s->near_-1]); } }
  else { float v=VOLT; if(v<0)v=-v;
    if(CAPm&&v>3.0f&&v<200.0f){ p=ps(p,L?"CHARGED: ":"NAŁADOWANY: "); p=pdec(p,(u32)(v*10.0f+0.5f),10,1); *p++='V'; }
    else { float q=lc(),a=s->x-s->x0; if(a<0)a=-a; int k=on&&s->stable;
      if(k&&!(q>=0.005f&&q<100000.0f)) p=ps(p,CAPm?(L?"not a capacitor":"to nie kondensator"):(L?"not a coil":"to nie cewka"));
      else { p=ps(p,m==7?(L?"CAP 125 Hz":"KONDENS. 125 Hz"):m==5?(L?"CAPACITOR":"KONDENSATOR"):(L?"COIL":"CEWKA"));
        if(k&&CAPm&&esr0()&&!(s->xref>0)){ p=t; p=ps(p,L?"ESR too low to measure":"ESR za mały do pomiaru"); }
        else if(k){ if(a<c*0.02f) p=ps(p,L?" uncertain":" niepewne"); else if(s->xref>0){ p=ps(p,"  "); p=pp(p,q,s->xref); } } } } }
  *p=0;
  int d=s->dirty; for(int i=0;!d;i++){ if(t[i]!=s->txt[i])d=1; if(!t[i])break; }
  if(!d)return;
  s->dirty=0; for(int i=0;;i++){ s->txt[i]=t[i]; if(!t[i])break; }
  set_text(LABEL,s->txt); }
static const char *const TL[2][8]={{0,"Minimum","Różnica","Napięcie","Para nr","Pojemn.","Indukc.","Pojemn."},{0,"Minimum","Diff","Voltage","Match no","Capac.","Induct.","Capac."}};
/* gorne duze pole: q = 6 znakow cyfr rysowanych przez firmware */
void top(char*q){
  if(SCR!=1)return;
  u32 m=s->mode,L=LANG?1:0; const char*t=TL[L][m];
  if(!t){ if(s->top){ s->top=0; s->tunit=0; set_text(s->vlab,(const char*)RD(0x20000158+8*L)); show(VBOX,1); show(s->vunit,1); set_src(s->vunit,(const void*)0x803b3a4u); } return; }
  if(s->top!=(u32)t){ s->top=(u32)t; set_text(s->vlab,t); hide(VBOX,1); }
  if(m==3){ if(s->tunit!=2){ show(s->vunit,1); set_src(s->vunit,(const void*)0x803b3a4u); s->tunit=2; } return; }
  hide(VMINUS,1);
  char b[16],*p=b; const Img*u=0; int on=s->cur<1000.0f&&!s->open&&s->stable;
  if(m==1){ float x=s->min; if(x<1.0f){ p=pdec(p,(u32)(x*100000.0f+0.5f),100,2); u=&I_mR; }
    else if(x<1000.0f){ p= x<10.0f?pdec(p,(u32)(x*1000.0f+0.5f),1000,3): x<100.0f?pdec(p,(u32)(x*100.0f+0.5f),100,2):pdec(p,(u32)(x*10.0f+0.5f),10,1); u=&I_R; } }
  else if(m==2){ if(on&&s->ref>0){ p=pp(p,s->cur,s->ref)-1; u=&I_P; if(b[0]=='+')b[0]=' '; } }
  else if(m==4){ if(s->near_)p=pu(p,s->near_,1); }
  else if(on){ float v=lc(); if(v>=0.005f&&v<100000.0f){ if(m==6&&v>=1000.0f){ p=p3(p,v*0.001f); u=&I_mH; } else if(CAPm&&v<1.0f){ p=p3(p,v*1000.0f); u=&I_nF; } else { p=p3(p,v); u=CAPm?&I_uF:&I_uH; }
    if(CAPm&&esr0()){ for(int i=8;i<14;i++)q[i]=i<11?'-':' '; q[14]=0; } } }
  if(p==b)p=ps(p,"---");
  *p=0; { const char*c=b; if(*c==' ')c++; int i=0; for(;i<6&&*c;i++)q[i]=*c++; for(;i<6;i++)q[i]=' '; q[6]=0; }
  if(u){ if(s->tunit!=(u32)u){ set_src(s->vunit,u); if(s->tunit<2)show(s->vunit,1); s->tunit=(u32)u; } }
  else if(s->tunit!=1){ hide(s->vunit,1); s->tunit=1; } }
void capunit(u32 o,const void*i){ s->vunit=o; s->top=0; s->tunit=0; set_src(o,i); }
void caplab(u32 o,const char*t){ s->vlab=o; set_text(o,t); }
/* nowy pomiar R (po REL) */
void meas(void){
  if(SCR!=1||!s->mode||HOLD)return;
  float x=RF(SYS+0x984); s->cur=x;
  if(s->mode>=5){ float a=xcal(XRAW); if(s->open||s->cnt<2) s->x=a; else s->x+=(a-s->x)*0.25f; if(a<0)a=-a; if(x<0)x=0; x+=a; }
  if(!(x<1000.0f)){ s->open=1; s->cnt=0; s->stable=0; s->done=0; s->prev=0; return; }
  float d=x-s->prev; if(d<0)d=-d;
  if(s->cnt<100)s->cnt++;
  if(d>x*0.03f+0.00001f)s->cnt=1;
  s->prev=x;
  if(s->open){ if(s->cnt>=2)s->open=0; else return; }
  if(s->cnt<3)return;
  s->stable=1;
  if(!s->done&&s->cnt>=6&&s->mode>1){ s->done=1; s->fresh=1; }
  if(s->mode==1&&x>=0.00002f&&x<s->min*0.97f){ s->min=x; s->fresh=2; } }
static void nbeep(u32 n,u32 ms){ while(n--){ beep(ms); if(n){ u32 a=0; while(a++<40) ((void(*)(u32))0x80119cdu)(1); } } }
/* CSV pod polski Excel: srednik i przecinek dziesietny */
static char *cm(char*a,char*e){ for(;a<e;a++)if(*a=='.')*a=','; return e; }
static void save(float x){
  static const char *const TR[]={"","","POROWNAJ","OGNIWO","PARY","KONDENSATOR","CEWKA","KONDENSATOR 125Hz"};
  static const char *const JP[]={"DOBRE","SREDNIE","ZUZYTE","NISKIE U","WYSOKIE U"};
  char b[128],*p; int ok=0; u32 m=s->mode;
  s->tsav=MS; s->sav=2; s->dirty=1;
  if(!FSOK||f_open(FIL_,"pomiary.csv",0x13))return;
  u32 sz=RD(0x20013440u+0xc);
  if(!sz){ s->nrow=1; if(f_printf(FIL_,"%s","Nr;Tryb;Wynik;Jednostka;Opor_mOhm;Napiecie_V;Uwagi;Data;Godzina\n")<0)goto end; }
  else { if(!s->nrow){ u32 n=0; while(f_gets(b,128,FIL_))n++; s->nrow=n?n:1; } if(f_lseek(FIL_,sz))goto end; }
  p=pu(b,s->nrow,1); *p++=';'; p=ps(p,TR[m]); *p++=';';
  { char*a=p;
    if(m==2){ p=pp(p,x,s->ref)-1; p=ps(p,";%;"); }
    else if(m==3){ p=ps(p,JP[judge(x)]); p=ps(p,";;"); }
    else if(m==4){ if(s->near_)p=pu(p,s->near_,1); p=ps(p,";nr pary;"); }
    else { float v=lc(); if(m==6&&v>=1000.0f){ p=p3(p,v*0.001f); p=ps(p,";mH;"); } else if(CAPm&&v<1.0f){ p=p3(p,v*1000.0f); p=ps(p,";nF;"); } else { p=p3(p,v); p=ps(p,CAPm?";uF;":";uH;"); } }
    if(x<40000.0f&&!(CAPm&&esr0()))p=pdec(p,(u32)(x*100000.0f+0.5f),100,2); *p++=';';
    float v=VOLT; if(v<0){ v=-v; *p++='-'; } if(v<400.0f)p=pdec(p,(u32)(v*1000.0f+0.5f),1000,3); *p++=';';
    if(m==2){ p=ps(p,"wzor "); p=pdec(p,(u32)(s->ref*100000.0f+0.5f),100,2); p=ps(p," mOhm"); }
    else if(m==3){ *p++='M'; p=pu(p,GRP+1,1); }
    else if(m==4){ p=ps(p,"ogniwo "); p=pu(p,s->n,1); if(s->near_){ *p++=' '; p=pp(p,x,s->r[s->near_-1]); } }
    else { float q=s->x-s->x0; if(q<0)q=-q; if(CAPm){ static const char*const EC[]={"ESR maly ","ESR sredni ","ESR duzy "}; p=ps(p,EC[esr(x,lc())]); } if(q<x*0.02f)p=ps(p,"niepewne"); else if(s->xref>0)p=pp(p,lc(),s->xref); }
    p=cm(a,p); }
  *p++=';'; p=pu(p,TMV(5)+1900,4); *p++='-'; p=pu(p,TMV(4)+1,2); *p++='-'; p=pu(p,TMV(3),2);
  *p++=';'; p=pu(p,TMV(2),2); *p++=':'; p=pu(p,TMV(1),2); *p++=':'; p=pu(p,TMV(0),2); *p++='\n'; *p=0;
  ok=f_printf(FIL_,"%s",b)>=0;
end:
  if(f_sync(FIL_))ok=0;
  if(ok){ s->nrow++; s->sav=1; } }
/* ocena wyniku: 0 dobry, 1 sredni, 2 zly, 3 brak oceny */
static const unsigned short KOL[4]={0x9727,0xfca5,0xf986,0xfca5};
static int lcok(void){ float v=lc(); return v>=0.005f&&v<100000.0f; }
static u32 grade(void){
  float x=s->cur; if(!s->stable||s->open||!(x<1000.0f))return 3;
  if(CAPM)return lcok()?esr(x,lc()):3;
  if(s->mode==3){ u32 j=judge(x); return j>2?2:j; }
  if(s->mode==2&&s->ref>0){ float q=x/s->ref; return q<0.95f?2:q>1.05f?1:0; }
  return 3; }
static void paint(u32 g){ /* duze cyfry oporu + jednostka */
  if(g==s->gr)return; s->gr=g;
  for(int i=0;i<9;i++){ u32 o= i<7?RD(0x20001b94+4*i):RD(0x20000128+4*(i-7)); if(!o)continue;
    if(g<3)img_col(o,KOL[g],0); img_opa(o,g<3?255:0,0); } }
static const char T_REL[]="R: REL",T_ESR[]="ESR",T_CW[2][8]={"R cewki","R coil"};
/* tryb 7: DAC (TIM6) i ADC (TIM1) zwolnione rowno 8x -> 125 Hz; poza nim ustawienia fabryczne */
static void freq(void){
  if(SCR==1&&s->mode==7){ if(!s->lf){ s->lf=1; s->p1=PSC1; } PSC1=s->p1*8+7; PSC6=7; }
  else if(s->lf){ s->lf=0; PSC1=s->p1; PSC6=0; } }
void loop(void){
  usbpoll(); freq();
  if(SCR!=1){ s->dirty=1; s->fresh=0; s->lab=0; s->gr=3; return; }
  u32 rl=RELOFF; if(rl&&!s->rel)s->x0=s->x; if(!rl)s->x0=0; s->rel=rl;
  { u32 L=LANG?1:0; const char*t=rl?T_REL:CAPM?T_ESR:s->mode==6?T_CW[L]:s->mode==1?(L?"Now":"Teraz"):s->mode?(L?"Resist.":"Opór"):(const char*)RD(0x2000015c+8*L);
    u32 g=HOLD?s->gr:s->mode?grade():3; paint(g);
    if(CAPM&&g<3){ static const char E[2][3][12]={{"ESR mały","ESR średni","ESR duży"},{"ESR low","ESR mid","ESR high"}}; t=E[L][g]; }
    if((u32)t!=s->lab){ s->lab=(u32)t; set_text(RLABEL,t); set_col(RLABEL,KOL[g],0); } }
  if(!s->mode||HOLD)return;
  u32 f=s->fresh; s->fresh=0; float x=s->cur;
  if(s->mode==1){
    if(f==2) beep(120);
    else if(x<10.0f&&!s->open){
      u32 b=*(u32*)&s->cur>>18; i32 k=((i32)b-3637)*2+40; if(x<=0.0001f||k<40)k=40;
      if(MS-s->tbeep>=(u32)k){ s->tbeep=MS; beep(15); } } }
  else if(f){
    if(s->mode==2){ if(s->ref>0){ save(x); float q=x/s->ref; if(q<0.95f)nbeep(3,40); else if(q>1.05f)nbeep(2,40); else beep(200);} }
    else if(s->mode==3){ u32 j=judge(x); save(x); if(j==0)beep(200); else if(j==1)nbeep(2,60); else nbeep(3,60); }
    else if(s->mode>=5){ float v=lc(); if(v>=0.005f&&v<100000.0f){ save(x); u32 j=CAPM?esr(x,v):0; if(!j)beep(200); else nbeep(j+1,60); } else nbeep(4,30); }
    else if(x>=0.00002f&&s->n<NMAX){ u32 n=s->n,b=0; float bd=1e9f;
      for(u32 i=0;i<n;i++){ float e=s->r[i]-x; if(e<0)e=-e; if(e<bd){bd=e;b=i+1;} }
      s->r[n]=x; s->n=n+1; s->near_=b; save(x); if(b&&bd<=s->r[b-1]*0.05f)beep(200); else beep(50); } }
  render(); }
/* 16 = gora, 2 = dol (dlugie przytrzymanie) */
void key(u32 k){
  if(k==16){ u32 m=s->mode+1; if(m>7)m=0; s->mode=m; s->thint=MS; s->min=1e9f; s->stable=0; s->cnt=0; s->open=1; s->cur=1e9f; s->fresh=0; s->n=0; s->near_=0; s->done=0; s->sav=0; s->xref=0; s->x=0; s->dirty=1;
    beep(50); if(m)render(); else set_text(LABEL,HINT[LANG?1:0][0]); return; }
  u32 m=s->mode; if(!m)return;
  if(m==1)s->min=1e9f;
  else if(m==2){ if(s->cur<1000.0f&&s->cur>0&&!s->open&&s->cnt>=3)s->ref=s->cur; else { s->ref=0; } }
  else if(m==3){ u32 g=GRP+1; RD(SYS+8)=g>7?0:g; s->stable=0; s->cnt=0; s->done=0; }
  else if(m>=5) s->xref=(s->stable&&!s->open)?lc():0;
  else { s->n=0; s->near_=0; }
  s->thint=MS-3000u; s->dirty=1; beep(50); render(); }

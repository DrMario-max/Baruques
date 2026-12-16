// Recocido simulado para descifrar una sustitución palabra->símbolo.
// Entrada binaria (ver prep en experimento.py). Salida: asignación símbolo->palabra.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

static unsigned long long rs = 88172645463325252ULL;
static inline unsigned long long xr(void){ rs ^= rs<<13; rs ^= rs>>7; rs ^= rs<<17; return rs; }
static inline double ur(void){ return (xr()>>11) * (1.0/9007199254740992.0); }

int K;            // palabras candidatas; índice K = desconocida
float *LB, *LU;   // (K+1)^2 y K+1
int ns; int *cu; int *asig; int *usado;
int *oo,*oc,*on,*io,*ic,*in_;  // adyacencias CSR
#define M(a,b) LB[(size_t)(a)*(K+1)+(b)]

static double sc(int s, int ws, int o, int wo){
  double t = cu[s]*LU[ws];
  for(int k=on[s];k<on[s+1];k++){ int b=oo[k]; int wb = (b==s)?ws:(b==o?wo:asig[b]); t += oc[k]*M(ws,wb); }
  for(int k=in_[s];k<in_[s+1];k++){ int a=io[k]; if(a==s) continue; int wa=(a==o?wo:asig[a]); t += ic[k]*M(wa,ws); }
  return t;
}

int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); long iters=atol(argv[2]); rs ^= (unsigned long long)atol(argv[3])*2654435761ULL+1;
  int ne;
  fread(&K,4,1,f); fread(&ns,4,1,f); fread(&ne,4,1,f);
  LB=malloc(sizeof(float)*(size_t)(K+1)*(K+1)); fread(LB,4,(size_t)(K+1)*(K+1),f);
  LU=malloc(4*(K+1)); fread(LU,4,K+1,f);
  cu=malloc(4*ns); fread(cu,4,ns,f);
  int*ea=malloc(4*ne),*eb=malloc(4*ne),*ec=malloc(4*ne);
  fread(ea,4,ne,f); fread(eb,4,ne,f); fread(ec,4,ne,f); fclose(f);
  on=calloc(ns+1,4); in_=calloc(ns+1,4);
  for(int i=0;i<ne;i++){ on[ea[i]+1]++; in_[eb[i]+1]++; }
  for(int i=0;i<ns;i++){ on[i+1]+=on[i]; in_[i+1]+=in_[i]; }
  oo=malloc(4*ne);oc=malloc(4*ne);io=malloc(4*ne);ic=malloc(4*ne);
  int*po=malloc(4*ns),*pi=malloc(4*ns); memcpy(po,on,4*ns); memcpy(pi,in_,4*ns);
  for(int i=0;i<ne;i++){ oo[po[ea[i]]]=eb[i]; oc[po[ea[i]]++]=ec[i]; io[pi[eb[i]]]=ea[i]; ic[pi[eb[i]]++]=ec[i]; }
  // símbolos ya vienen ordenados por frecuencia: asignación inicial por rango
  asig=malloc(4*ns); usado=malloc(4*(K+1)); for(int i=0;i<=K;i++) usado[i]=-1;
  for(int s=0;s<ns;s++){ asig[s]= s<K? s : K; if(s<K) usado[s]=s; }
  int nact = ns<K? ns:K;
  double T0=3.0;
  for(long it=0; it<iters; it++){
    int s = (ur()<0.6)? (int)fmin(-log(1-ur())*80, nact-1) : (int)(ur()*nact);
    int lo = s/3-5; if(lo<0) lo=0; int hi = s*3+30; if(hi>K-1) hi=K-1;
    int wn = lo + (int)(ur()*(hi-lo+1)); int wo = asig[s]; if(wn==wo) continue;
    int o = usado[wn];
    double before = sc(s,wo,-1,0) + (o>=0? sc(o,wn,-1,0):0);
    double after  = sc(s,wn,o,wo) + (o>=0? sc(o,wo,s,wn):0);
    // corrección por bigramas s<->o contados dos veces se cancela en la diferencia
    double d=after-before, T=T0*(1.0-(double)it/iters)+1e-3;
    if(d>0 || ur()<exp(d/T)){
      asig[s]=wn; usado[wn]=s;
      if(o>=0){ asig[o]=wo; usado[wo]=o; } else { usado[wo]=-1; }
    }
  }
  fwrite(asig,4,ns,stdout);
  return 0;
}

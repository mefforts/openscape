// The cheapest way for a road from one cell to another over a square map of heights (A*, sixteen directions). Gentle ground is cheap, steep ground dear, water very dear; to follow a road that is already there is cheapest of all.
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define N 4096
static float *G;static int *F;static unsigned *S;static unsigned st=0;
typedef struct{float f;int c;}Q;static Q *H;static int hn,hc;
static const int DX[16]={1,1,0,-1,-1,-1,0,1,2,1,-1,-2,-2,-1,1,2},DZ[16]={0,1,1,1,0,-1,-1,-1,1,2,2,1,-1,-2,-2,-1};
static void push(float f,int c){if(hn==hc){hc=hc?hc*2:1<<16;H=realloc(H,hc*sizeof(Q));}int i=hn++;while(i&&H[(i-1)/2].f>f){H[i]=H[(i-1)/2];i=(i-1)/2;}H[i].f=f;H[i].c=c;}
static int pop(void){int r=H[0].c;Q q=H[--hn];int i=0;for(;;){int k=2*i+1;if(k>=hn)break;if(k+1<hn&&H[k+1].f<H[k].f)k++;if(H[k].f>=q.f)break;H[i]=H[k];i=k;}H[i]=q;return r;}
// used: per cell, which of its sixteen directions already carry a road. Returns how many cells were written to out, or 0
int route(const float*h,unsigned short*used,float cell,int a,int b,int*out,int max,float limit){
 if(!G){G=malloc(sizeof(float)*N*N);F=malloc(sizeof(int)*N*N);S=calloc(N*N,sizeof(unsigned));}st++;hn=0;int bx=b%N,bz=b/N;const float K=.40f;
 G[a]=0;F[a]=-1;S[a]=st;push(0,a);int ok=0;
 while(hn){int c=pop();if(c==b){ok=1;break;}if(S[c]==~st)continue;int x=c%N,z=c/N;float g=G[c];if(g>limit)break;
  for(int d=0;d<16;d++){int nx=x+DX[d],nz=z+DZ[d];if(nx<2||nz<2||nx>=N-2||nz>=N-2)continue;int n=nz*N+nx;float L=cell*sqrtf((float)(DX[d]*DX[d]+DZ[d]*DZ[d]));float k;
   if(used[c]>>d&1)k=K;else{float s=fabsf(h[n]-h[c])/L;k=1.f+(s/.055f)*(s/.055f);if(s>.20f)k+=(s-.20f)*400.f;if(k>90.f)k=90.f;if(h[n]<2.f||h[c]<2.f)k=k*.2f+(h[n]<-12.f?40.f:11.f);else if(h[n]<4.5f)k+=.8f;}
   float q=g+L*k;if(S[n]!=st||q<G[n]-1e-3f){G[n]=q;F[n]=c;S[n]=st;push(q+.85f*cell*sqrtf((float)((nx-bx)*(nx-bx)+(nz-bz)*(nz-bz))),n);}}}
 if(!ok)return 0;int m=0;for(int c=b;c>=0;c=F[c])m++;if(m>max)return 0;int i=m;for(int c=b;c>=0;c=F[c])out[--i]=c;
 for(i=0;i+1<m;i++){int c=out[i],n=out[i+1],dx=n%N-c%N,dz=n/N-c/N;for(int d=0;d<16;d++)if(DX[d]==dx&&DZ[d]==dz){used[c]|=1<<d;for(int e=0;e<16;e++)if(DX[e]==-dx&&DZ[e]==-dz)used[n]|=1<<e;}}
 return m;}

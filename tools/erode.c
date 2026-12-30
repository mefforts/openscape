// Droplet hydraulic erosion + thermal relaxation. Deterministic.
#include <math.h>
#include <stdlib.h>
#include <stdint.h>
static uint32_t s=1; static float rnd(){s^=s<<13;s^=s>>17;s^=s<<5;return (s&0xFFFFFF)/16777216.0f;}
void erode(float*h,const float*mask,float*flow,int n,int drops,float cell){
  for(int d=0;d<drops;d++){
    float x=rnd()*(n-4)+1,y=rnd()*(n-4)+1,dx=0,dy=0,v=1,w=1,sed=0;
    if(mask[(int)y*n+(int)x]<0.05f&&rnd()<0.8f)continue;
    for(int k=0;k<70;k++){
      int ix=x,iy=y;float fx=x-ix,fy=y-iy;float*p=h+iy*n+ix;
      float a=p[0],b=p[1],c=p[n],e=p[n+1];
      float gx=((b-a)*(1-fy)+(e-c)*fy)/cell,gy=((c-a)*(1-fx)+(e-b)*fx)/cell;
      float h0=a*(1-fx)*(1-fy)+b*fx*(1-fy)+c*(1-fx)*fy+e*fx*fy;
      dx=dx*0.25f-gx*0.75f;dy=dy*0.25f-gy*0.75f;float l=sqrtf(dx*dx+dy*dy);
      if(l<1e-5f)break;dx/=l;dy/=l;
      float nx=x+dx,ny=y+dy;if(nx<2||ny<2||nx>n-3||ny>n-3)break;
      int jx=nx,jy=ny;float gx2=nx-jx,gy2=ny-jy;float*q=h+jy*n+jx;
      float h1=q[0]*(1-gx2)*(1-gy2)+q[1]*gx2*(1-gy2)+q[n]*(1-gx2)*gy2+q[n+1]*gx2*gy2;
      float dh=h1-h0;float m=mask[iy*n+ix];
      float cap=fmaxf(-dh/cell,0.02f)*v*w*5.0f;
      flow[iy*n+ix]+=w*m;
      if(sed>cap||dh>0){float dep=dh>0?fminf(dh,sed):(sed-cap)*0.25f;sed-=dep;dep*=m;
        p[0]+=dep*(1-fx)*(1-fy);p[1]+=dep*fx*(1-fy);p[n]+=dep*(1-fx)*fy;p[n+1]+=dep*fx*fy;
      }else{float er=fminf((cap-sed)*0.3f,-dh)*m;sed+=er;
        for(int j=-1;j<=2;j++)for(int i=-1;i<=2;i++){float ddx=i-fx,ddy=j-fy;float ww=fmaxf(0,2.0f-sqrtf(ddx*ddx+ddy*ddy))/7.3f;p[j*n+i]-=er*ww;}
      }
      v=sqrtf(fmaxf(0,v*v-dh*0.6f/cell*2));if(v<0.1f)v=0.1f;if(v>6)v=6;w*=0.985f;x=nx;y=ny;
    }}
}
void thermal(float*h,const float*mask,int n,int it,float cell,float talus){
  for(int k=0;k<it;k++)for(int y=1;y<n-1;y++)for(int x=1;x<n-1;x++){
    float*p=h+y*n+x;float m=mask[y*n+x];if(m<0.02f)continue;int o[4]={1,-1,n,-n};
    for(int i=0;i<4;i++){float d=p[0]-p[o[i]]-talus*cell;if(d>0){p[0]-=d*0.2f*m;p[o[i]]+=d*0.2f*m;}}
  }}

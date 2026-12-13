#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include "gsf.h"
static gsfRecords rec;
#define VALUE(field) ((p->field) ? (float)p->field[i] : NAN)
int main(int argc,char **argv) {
 if(argc!=2)return 2;
 int h;gsfDataID id={0};
 if(gsfOpen(argv[1],GSF_READONLY,&h)<0){fprintf(stderr,"%s\n",gsfStringError());return 3;}
 int count=0, beams=0;
 while(gsfRead(h,GSF_NEXT_RECORD,&id,&rec,NULL,0)>=0) {
  if(id.recordID!=GSF_RECORD_SWATH_BATHYMETRY_PING)continue;
  gsfSwathBathyPing *p=&rec.mb_ping;
  if(!p->depth||!p->along_track||!p->across_track){fprintf(stderr,"bad arrays\n");return 4;}
  if(count==0){
   double fa=-1,at=-1;int rc=gsfGetSwathBathyBeamWidths(&rec,&fa,&at);
   fprintf(stderr,"sensor %d widths %d %.3f x %.3f degrees, calibrated %d relative %d BRB %d\n",p->sensor_id,rc,fa,at,p->mc_amplitude!=NULL,p->mr_amplitude!=NULL,p->brb_inten!=NULL);
  }
  for(int i=0;i<p->number_beams;i++){
   double hdr[]={p->ping_time.tv_sec+p->ping_time.tv_nsec*1e-9,p->longitude,p->latitude};
   float d[]={count,i,p->number_beams,p->heading,p->ping_flags,p->beam_flags?p->beam_flags[i]:0,VALUE(along_track),VALUE(across_track),VALUE(depth),VALUE(beam_angle),VALUE(mc_amplitude),VALUE(mr_amplitude),VALUE(vertical_error),VALUE(horizontal_error),VALUE(sonar_vert_uncert),VALUE(quality_factor),VALUE(travel_time),VALUE(sector_number),VALUE(detection_info),VALUE(beam_angle_forward)};
   if(fwrite(hdr,sizeof(hdr),1,stdout)!=1||fwrite(d,sizeof(d),1,stdout)!=1)return 5;
  }
  count++;beams+=p->number_beams;
 }
 int rc=gsfIntError();
 fprintf(stderr,"pings %d, beams %d, end %s\n",count,beams,gsfStringError());
 gsfClose(h);
 return rc==GSF_READ_TO_END_OF_FILE&&count>0?0:6;
}

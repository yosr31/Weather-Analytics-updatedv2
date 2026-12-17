#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
#include <limits.h>
typedef struct { long long count,temp_sum,temp_min,temp_max,humidity_sum,wind_sum,rain_sum,hot_count,rainy_count; } Stats;
static long long ms(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return (long long)t.tv_sec*1000000000LL+t.tv_nsec;}
static void add(Stats *s,char *line){char *save=NULL,*tok=strtok_r(line,",\r\n",&save);int col=0;long long v[4]={0};while(tok){if(col>=2&&col<=5)v[col-2]=llround(atof(tok)*1000.0);col++;tok=strtok_r(NULL,",\r\n",&save);}if(col<6)return;s->count++;s->temp_sum+=v[0];if(v[0]<s->temp_min)s->temp_min=v[0];if(v[0]>s->temp_max)s->temp_max=v[0];s->humidity_sum+=v[1];s->wind_sum+=v[2];s->rain_sum+=v[3];if(v[0]>=30000)s->hot_count++;if(v[3]>500)s->rainy_count++;}
int main(int argc,char**argv){if(argc!=2){fprintf(stderr,"Usage: weather_sequential <canonical.csv>\n");return 2;}long long start=ms();FILE*f=fopen(argv[1],"r");if(!f){perror("fopen");return 1;}Stats s={0,0,LLONG_MAX,LLONG_MIN,0,0,0,0,0};char*line=NULL;size_t cap=0;getline(&line,&cap,f);while(getline(&line,&cap,f)>0)add(&s,line);long long elapsed=ms()-start;free(line);fclose(f);if(!s.count)s.temp_min=s.temp_max=0;printf("count=%lld\ntemp_sum=%lld\ntemp_min=%lld\ntemp_max=%lld\nhumidity_sum=%lld\nwind_sum=%lld\nrain_sum=%lld\nhot_count=%lld\nrainy_count=%lld\ntime_ns=%lld\n",s.count,s.temp_sum,s.temp_min,s.temp_max,s.humidity_sum,s.wind_sum,s.rain_sum,s.hot_count,s.rainy_count,elapsed);return 0;}

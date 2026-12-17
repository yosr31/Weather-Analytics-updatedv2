#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <pthread.h>
#include <time.h>
#include <limits.h>
#include <math.h>
typedef struct { long long count,temp_sum,temp_min,temp_max,humidity_sum,wind_sum,rain_sum,hot_count,rainy_count; } Stats;
typedef struct { char **rows; size_t from,to; Stats result; } Task;
static long long now_ns(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return (long long)t.tv_sec*1000000000LL+t.tv_nsec;}
static void add(Stats*s,const char*src){char *line=strdup(src),*save=NULL,*tok=strtok_r(line,",\r\n",&save);int col=0;long long v[4]={0};while(tok){if(col>=2&&col<=5)v[col-2]=llround(atof(tok)*1000.0);col++;tok=strtok_r(NULL,",\r\n",&save);}free(line);if(col<6)return;s->count++;s->temp_sum+=v[0];if(v[0]<s->temp_min)s->temp_min=v[0];if(v[0]>s->temp_max)s->temp_max=v[0];s->humidity_sum+=v[1];s->wind_sum+=v[2];s->rain_sum+=v[3];if(v[0]>=30000)s->hot_count++;if(v[3]>500)s->rainy_count++;}
static void*worker(void*arg){Task*t=arg;t->result=(Stats){0,0,LLONG_MAX,LLONG_MIN,0,0,0,0,0};for(size_t i=t->from;i<t->to;i++)add(&t->result,t->rows[i]);if(!t->result.count)t->result.temp_min=t->result.temp_max=0;return NULL;}
int main(int argc,char**argv){if(argc!=3){fprintf(stderr,"Usage: weather_pthreads <canonical.csv> <threads>\n");return 2;}int n=atoi(argv[2]);if(n<1||n>256){fprintf(stderr,"threads must be 1..256\n");return 2;}long long start=now_ns();FILE*f=fopen(argv[1],"r");if(!f){perror("fopen");return 1;}char*line=NULL;size_t cap=0,used=0,alloc=1024;char**rows=malloc(alloc*sizeof(char*));getline(&line,&cap,f);while(getline(&line,&cap,f)>0){if(used==alloc){alloc*=2;rows=realloc(rows,alloc*sizeof(char*));}rows[used++]=strdup(line);}free(line);fclose(f);long long serial=now_ns()-start;
 pthread_t*th=calloc(n,sizeof(pthread_t));Task*t=calloc(n,sizeof(Task));size_t chunk=(used+(size_t)n-1)/(size_t)n;for(int i=0;i<n;i++){t[i].rows=rows;t[i].from=(size_t)i*chunk;t[i].to=t[i].from+chunk;if(t[i].to>used)t[i].to=used;if(pthread_create(&th[i],NULL,worker,&t[i])){fprintf(stderr,"pthread_create failed\n");return 1;}}Stats s={0,0,LLONG_MAX,LLONG_MIN,0,0,0,0,0};for(int i=0;i<n;i++){pthread_join(th[i],NULL);Stats*x=&t[i].result;s.count+=x->count;s.temp_sum+=x->temp_sum;if(x->count){if(x->temp_min<s.temp_min)s.temp_min=x->temp_min;if(x->temp_max>s.temp_max)s.temp_max=x->temp_max;}s.humidity_sum+=x->humidity_sum;s.wind_sum+=x->wind_sum;s.rain_sum+=x->rain_sum;s.hot_count+=x->hot_count;s.rainy_count+=x->rainy_count;}long long elapsed=now_ns()-start;printf("serial_ns=%lld\n",serial);if(!s.count)s.temp_min=s.temp_max=0;printf("count=%lld\ntemp_sum=%lld\ntemp_min=%lld\ntemp_max=%lld\nhumidity_sum=%lld\nwind_sum=%lld\nrain_sum=%lld\nhot_count=%lld\nrainy_count=%lld\ntime_ns=%lld\n",s.count,s.temp_sum,s.temp_min,s.temp_max,s.humidity_sum,s.wind_sum,s.rain_sum,s.hot_count,s.rainy_count,elapsed);for(size_t i=0;i<used;i++)free(rows[i]);free(rows);free(th);free(t);return 0;}

import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;

public class WeatherParallel {
  static class Part implements Callable<long[]> {
    final List<String> rows; final int from,to;
    Part(List<String> r,int f,int t){rows=r;from=f;to=t;}
    public long[] call() {
      long[] a=new long[9]; a[2]=Long.MAX_VALUE; a[3]=Long.MIN_VALUE;
      for(int i=from;i<to;i++) { String[] p=rows.get(i).split(",",-1);
        long t=Math.round(Double.parseDouble(p[2])*1000),h=Math.round(Double.parseDouble(p[3])*1000),w=Math.round(Double.parseDouble(p[4])*1000),r=Math.round(Double.parseDouble(p[5])*1000);
        a[0]++;a[1]+=t;a[2]=Math.min(a[2],t);a[3]=Math.max(a[3],t);a[4]+=h;a[5]+=w;a[6]+=r;if(t>=30000)a[7]++;if(r>500)a[8]++;
      } return a;
    }
  }
  public static void main(String[] args) throws Exception {
    if(args.length!=2){System.err.println("Usage: WeatherParallel <canonical.csv> <threads>");System.exit(2);}
    int n=Math.max(1,Integer.parseInt(args[1])); long start=System.nanoTime(); List<String> rows=Files.readAllLines(Path.of(args[0])); if(!rows.isEmpty())rows.remove(0); long serial=System.nanoTime()-start; ExecutorService pool=Executors.newFixedThreadPool(n); List<Future<long[]>> fs=new ArrayList<>();
    int chunk=(rows.size()+n-1)/n; for(int i=0;i<n;i++){int f=Math.min(i*chunk,rows.size()),t=Math.min(f+chunk,rows.size());fs.add(pool.submit(new Part(rows,f,t)));}
    long[] a=new long[9];a[2]=Long.MAX_VALUE;a[3]=Long.MIN_VALUE;
    for(Future<long[]> future:fs){long[] x=future.get();a[0]+=x[0];a[1]+=x[1];a[2]=Math.min(a[2],x[2]);a[3]=Math.max(a[3],x[3]);for(int j=4;j<9;j++)a[j]+=x[j];}
    pool.shutdown();if(a[0]==0)a[2]=a[3]=0;long ns=System.nanoTime()-start;
    System.out.println("serial_ns="+serial);
    System.out.printf("count=%d\ntemp_sum=%d\ntemp_min=%d\ntemp_max=%d\nhumidity_sum=%d\nwind_sum=%d\nrain_sum=%d\nhot_count=%d\nrainy_count=%d\ntime_ns=%d\n",a[0],a[1],a[2],a[3],a[4],a[5],a[6],a[7],a[8],ns);
  }
}

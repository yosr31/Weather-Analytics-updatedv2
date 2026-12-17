import java.io.*;
import java.nio.file.*;

public class WeatherSequential {
  static long[] process(String file) throws Exception {
    long[] a = new long[9]; // count,tempSum,tempMin,tempMax,humiditySum,windSum,rainSum,hotCount,rainyCount
    a[2] = Long.MAX_VALUE; a[3] = Long.MIN_VALUE;
    try (BufferedReader br = Files.newBufferedReader(Path.of(file))) {
      String line; br.readLine();
      while ((line = br.readLine()) != null) {
        if (line.isBlank()) continue;
        String[] p = line.split(",", -1);
        if (p.length < 6) throw new IOException("Invalid canonical row: " + line);
        long t = Math.round(Double.parseDouble(p[2]) * 1000);
        long h = Math.round(Double.parseDouble(p[3]) * 1000);
        long w = Math.round(Double.parseDouble(p[4]) * 1000);
        long r = Math.round(Double.parseDouble(p[5]) * 1000);
        a[0]++; a[1]+=t; a[2]=Math.min(a[2],t); a[3]=Math.max(a[3],t);
        a[4]+=h; a[5]+=w; a[6]+=r; if(t>=30000) a[7]++; if(r>500) a[8]++;
      }
    }
    if(a[0]==0) a[2]=a[3]=0;
    return a;
  }
  public static void main(String[] args) throws Exception {
    if(args.length!=1) { System.err.println("Usage: WeatherSequential <canonical.csv>"); System.exit(2); }
    long s=System.nanoTime(); long[] a=process(args[0]); long ns=System.nanoTime()-s;
    System.out.printf("count=%d\ntemp_sum=%d\ntemp_min=%d\ntemp_max=%d\nhumidity_sum=%d\nwind_sum=%d\nrain_sum=%d\nhot_count=%d\nrainy_count=%d\ntime_ns=%d\n",a[0],a[1],a[2],a[3],a[4],a[5],a[6],a[7],a[8],ns);
  }
}

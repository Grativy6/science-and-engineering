"""Change just the clocks. Keep separate scan and recovery timers as a control."""
import bench
from quarter import *
need(bench.HERE==HERE,"wrong bench folder")

if __name__=="__main__":
    bench.samples=[json.loads(Path(sys.argv.pop(1)).read_bytes()) for _ in range(3)]
    bench.shared=False
    def control(tmp,bits,rate):
        row=bench.sample(tmp,bits,rate)
        need(row["rate"]==rate and not row["shared"],"wrong clock control")
        return row
    run_all(control)

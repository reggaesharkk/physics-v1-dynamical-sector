"""Run a command, record wall time, peak child RSS and exit code.
Usage: python3 measure.py OUTPUT.log -- cmd args..."""
import resource, subprocess, sys, time, json
log = sys.argv[1]
cmd = sys.argv[sys.argv.index('--') + 1:]
t0 = time.time()
with open(log, 'w') as f:
    f.write('$ ' + ' '.join(cmd) + '\n')
    f.flush()
    rc = subprocess.call(cmd, stdout=f, stderr=subprocess.STDOUT)
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    f.write('\n' + json.dumps(dict(exit=rc, wall_s=round(time.time() - t0, 2),
                                   user_s=round(ru.ru_utime, 2), sys_s=round(ru.ru_stime, 2),
                                   max_rss_kb=ru.ru_maxrss)) + '\n')
sys.exit(rc)

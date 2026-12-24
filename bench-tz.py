import hashlib, random, statistics, subprocess, sys, time

random.seed(1)
zones = ["Asia/Tokyo", "America/New_York", "Asia/Istanbul", "America/Sao_Paulo", "Australia/Lord_Howe", "UTC"]
with open("/tmp/in.csv", "w") as f:
    f.write("t,s,z\n")
    for i in range(200000):
        f.write(f"{random.randrange(-2000000000, 4000000000)},2023-0{i % 9 + 1}-01 0{i % 10}:00:00,{zones[i % 6]}\n")
cases = {
    "cat": ["cat"],
    "sec2localtime($t,0,$z)": ["put", "$y=sec2localtime($t,0,$z)"],
    "sec2localdate($t,tz)": ["put", '$y=sec2localdate($t,"Asia/Tokyo")'],
    "strftime_local": ["put", '$y=strftime_local($t,"%Y-%m-%d %H:%M:%S %Z","Asia/Tokyo")'],
    "strptime_local": ["put", '$y=strptime_local($s,"%Y-%m-%d %H:%M:%S","Asia/Tokyo")'],
    "localtime2sec": ["put", '$y=localtime2sec($s,"Asia/Tokyo")'],
    "localtime2gmt --tz": ["--tz", "Asia/Tokyo", "put", "$y=localtime2gmt($s)"],
    "ENV TZ per record": ["put", 'ENV["TZ"]=$z; $y=sec2localtime($t)'],
}
for name, args in cases.items():
    times, sums = {}, {}
    for _ in range(5):
        for exe in sys.argv[1:]:
            start = time.perf_counter()
            out = subprocess.run([exe, "--icsv", "--ojson", *args, "/tmp/in.csv"], stdout=subprocess.PIPE, check=True).stdout
            times.setdefault(exe, []).append(time.perf_counter() - start)
            sums[exe] = hashlib.md5(out).hexdigest()
    a, b = (statistics.median(times[e]) for e in sys.argv[1:])
    print(f"{name:24s} {a:6.2f} s {b:6.2f} s {a / b:5.1f}x same={len(set(sums.values())) == 1}", flush=True)

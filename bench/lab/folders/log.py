"""log.py <file> <seed>: a server log of 1201 events with one error and some slow queries. The same seed gives the same file."""
import datetime
import random
import sys

path, seed = sys.argv[1], int(sys.argv[2])
random.seed(seed)
now = datetime.datetime(2025, 3, 4, 8, 0, 0)
with open(path, "w") as log:
    log.write(f"{now:%F %T} INFO  server listening on http://127.0.0.1:{8000 + seed}\n")
    for i in range(1200):
        now += datetime.timedelta(milliseconds=random.randint(20, 4000))
        kind = random.random()
        if i == 700 + seed:
            log.write(f"{now:%F %T} ERROR payment {4000 + seed} failed: connect ECONNREFUSED 127.0.0.1:5432\n")
            log.write(f"    at pay (src/pay.js:{40 + seed}:11)\n    at async handle (src/server.js:88:5)\n")
        elif kind < 0.03:
            log.write(f"{now:%F %T} WARN  slow query took {random.randint(900, 2500)} ms: select * from orders\n")
        elif kind < 0.5:
            log.write(f"{now:%F %T} INFO  GET /health 200 1ms\n")
        else:
            log.write(f"{now:%F %T} INFO  GET /orders/{random.randint(1, 999)} 200 {random.randint(2, 40)}ms\n")

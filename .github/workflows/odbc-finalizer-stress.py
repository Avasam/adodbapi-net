"""TEMPORARY CI diagnostic: do cursors and connections dropped without close() crash
an ODBC driver?

Dropped without close(), an ADO.NET command or connection is left to the garbage
collector, which frees its driver handle on the .NET finalizer thread, possibly
while the main thread is using the driver.

usage: odbc-finalizer-stress.py <folder holding the adodbapi package> <label> [rounds]

Run it once on a copy of the package with the old code (commit 1e44afd) and once on
the current code, to compare.  Connects to MySQL through ODBC with the same
ADODBAPI_MYSQL_* variables as the tests (or ADODBAPI_STRESS_CONNSTR, to try it
locally).  Each round:
  1. drops cursors without closing them, then starts a .NET garbage collection
     without waiting for it, while the main thread keeps using the connection;
  2. drops connections (each with a cursor that ran a statement with parameters)
     without closing them, starts a garbage collection, and at once opens another
     connection and runs statements with parameters on it.
A crash kills the process (exit code is not 0); success prints "survived".
"""

import gc
import os
import sys
import time

sys.path.insert(0, sys.argv[1])
label = sys.argv[2]
rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 300

import adodbapi  # noqa: E402
import clr  # noqa: E402,F401
from System import GC  # noqa: E402

env = os.environ.get
conn_str = env("ADODBAPI_STRESS_CONNSTR") or (
    "Driver={%s};Server=%s;Port=%s;Database=%s;user=%s;password=%s;Option=3;"
    % (
        env("ADODBAPI_MYSQL_DRIVER"),
        env("ADODBAPI_MYSQL_HOST", "localhost"),
        env("ADODBAPI_MYSQL_PORT", "3306"),
        env("ADODBAPI_MYSQL_DATABASE"),
        env("ADODBAPI_MYSQL_USER"),
        env("ADODBAPI_MYSQL_PASSWORD", ""),
    )
)
print("[%s] %s, %s" % (label, sys.version.split()[0], adodbapi.__file__), flush=True)


def collect():
    gc.collect()  # run Python finalizers (IronPython: these also run on the .NET finalizer thread)
    GC.Collect()  # queue the .NET finalizers, and do not wait for them


conn = adodbapi.connect(conn_str, autocommit=True)
keeper = conn.cursor()
start = time.time()
for r in range(rounds):
    # 1. dropped cursors, while this connection stays busy
    for i in range(20):
        c = conn.cursor()
        c.execute("SELECT %d AS n, '%s' AS s" % (i, "x" * 200))
        c.fetchall()
        del c
    collect()
    for i in range(10):
        keeper.execute("SELECT ? AS n, ? AS s", (i, "y" * 50))
        keeper.fetchall()

    # 2. dropped connections, while another one opens and runs statements
    for i in range(5):
        dropped = adodbapi.connect(conn_str, autocommit=True)
        dc = dropped.cursor()
        dc.execute("SELECT ? AS n, ? AS s", (i, "z" * 100))
        dc.fetchall()
        del dc, dropped
    collect()
    fresh = adodbapi.connect(conn_str, autocommit=True)
    fc = fresh.cursor()
    for i in range(10):
        fc.execute("SELECT ? AS n, ? AS d", (i, 1.5 * i))
        fc.fetchall()
        keeper.execute("SELECT ? AS n", (r,))
        keeper.fetchall()
    fc.close()
    fresh.close()

    if r % 50 == 0:
        print("[%s] round %d" % (label, r), flush=True)
keeper.close()
conn.close()
print("[%s] survived %d rounds in %.1fs" % (label, rounds, time.time() - start), flush=True)

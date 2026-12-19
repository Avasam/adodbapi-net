"""TEMPORARY CI diagnostic: do cursors dropped without close() crash an ODBC driver?

A cursor that is dropped without close() leaves its ADO.NET command undisposed.  The
command's driver statement is then freed by the .NET finalizer thread, possibly while
the main thread runs another statement on the same connection.

usage: odbc-finalizer-stress.py <folder holding the adodbapi package> <label> [rounds]

A label starting with "unfixed" puts back the __del__ methods of commit 1e44afd, which
dropped the command without disposing it, to compare with the current code.

Connects to MySQL through ODBC with the same ADODBAPI_MYSQL_* variables as the tests.
Each round drops cursors without closing them, then starts a .NET garbage collection
without waiting for it, so finalizers run while the main thread keeps executing.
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

if label.startswith("unfixed"):
    from adodbapi import adodbapi as _module

    def _cursor_del(self):
        self.cmd = None
        try:
            self.close()
        except Exception:
            pass

    def _connection_del(self):
        self.connector = None

    _module.Cursor.__del__ = _cursor_del
    _module.Connection.__del__ = _connection_del

env = os.environ.get
conn_str = env("ADODBAPI_STRESS_CONNSTR") or (  # override, for trying the script locally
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
conn = adodbapi.connect(conn_str, autocommit=True)
keeper = conn.cursor()
start = time.time()
for r in range(rounds):
    for i in range(20):
        c = conn.cursor()
        c.execute("SELECT %d AS n, '%s' AS s" % (i, 'x' * 200))
        c.fetchall()
        del c  # dropped without close()
    gc.collect()  # run Python finalizers (IronPython: these also run on the .NET finalizer thread)
    GC.Collect()  # queue the .NET finalizers, and do not wait for them...
    for i in range(10):  # ...so they run while this thread keeps using the connection
        keeper.execute("SELECT %d AS n" % i)
        keeper.fetchall()
    if r % 50 == 0:
        print("[%s] round %d" % (label, r), flush=True)
keeper.close()
conn.close()
print("[%s] survived %d rounds in %.1fs" % (label, rounds, time.time() - start), flush=True)

"""TEMPORARY diagnostic (pythonnet branch): where does a MariaDB ODBC driver lose DECIMAL digits?

On Linux, adodbapitest's testDataTypeMoney stored -922337203685477.5808 in a DECIMAL(20,4)
column through MariaDB Connector/ODBC and read back -922337203685477.6250: the value passed
through a 64-bit float somewhere. For each ODBC driver named on the command line, this
stores the value three ways and reads each row back two ways:

  stored as: SQL literal text / Decimal parameter (adodbapi binds ODBC NUMERIC) / str parameter
  read as:   the DECIMAL column (the driver's decimal path) / CAST(... AS CHAR) (the server's text)

A wrong CAST(... AS CHAR) value means the digits were lost on the way in; a right CAST but a
wrong column value means they were lost on the way out.

Usage: python mariadb-decimal-diagnostic.py "<ODBC driver name>" ...
Server settings come from the ADODBAPI_MYSQL_* environment variables, as in the tests.
"""

import decimal
import os
import sys

# The tests import the package from the folder above the repository (named adodbapi).
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
import adodbapi  # noqa: E402

VALUE = decimal.Decimal("-922337203685477.5808")


def env(name):
    return os.environ["ADODBAPI_MYSQL_" + name]


def diagnose(driver):
    cs = (
        "Driver={%s};Server=%s;Port=%s;Database=%s;user=%s;password=%s;Option=3;"
        % (driver, env("HOST"), env("PORT"), env("DATABASE"), env("USER"), env("PASSWORD"))
    )
    conn = adodbapi.connect(cs, autocommit=True)
    try:
        print("== driver %r: %s %s" % (driver, conn.connector.Driver, conn.connector.ServerVersion))
        cur = conn.cursor()
        cur.execute("DROP TABLE IF EXISTS diag_decimal")
        cur.execute("CREATE TABLE diag_decimal (id INT, how VARCHAR(40), d DECIMAL(20,4))")
        cur.execute("INSERT INTO diag_decimal VALUES (1, 'SQL literal', %s)" % VALUE)
        cur.execute("INSERT INTO diag_decimal VALUES (2, 'Decimal parameter', ?)", [VALUE])
        cur.execute("INSERT INTO diag_decimal VALUES (3, 'str parameter', ?)", [str(VALUE)])
        cur.execute("SELECT how, d, CAST(d AS CHAR) FROM diag_decimal ORDER BY id")
        bad = 0
        for how, column, text in cur.fetchall():
            ok_in = decimal.Decimal(text) == VALUE
            ok_out = column == decimal.Decimal(text)
            bad += not (ok_in and ok_out)
            print(
                "   %-18s stored %-24s %-5s  read %-24r %s"
                % (how, text, "OK" if ok_in else "LOST", column, "OK" if ok_out else "LOST")
            )
        cur.execute("SELECT ?", [VALUE])
        echoed = cur.fetchone()[0]
        print("   SELECT ? echoes  %r" % (echoed,))
        cur.execute("DROP TABLE diag_decimal")
        return bad
    finally:
        conn.close()


if __name__ == "__main__":
    print("expected", VALUE)
    for name in sys.argv[1:]:
        try:
            diagnose(name)
        except Exception as e:  # a diagnostic: report and go on to the next driver
            print("== driver %r failed: %s: %s" % (name, type(e).__name__, e))

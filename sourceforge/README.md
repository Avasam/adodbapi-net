# adodbapi

A Python DB-API 2.0 ([PEP 249](https://peps.python.org/pep-0249/)) module for Microsoft ADO,
for connecting to SQL Server, Access, MySQL, PostgreSQL and other ADO or ODBC data sources on Windows.

> **CPython users:** adodbapi is part of [pywin32](https://github.com/mhammond/pywin32).
> Install it with `pip install pywin32`. The downloads on this page are for IronPython only,
> and they stop with an error message on CPython.

## Which adodbapi?

| Package | Versions | For |
|---|---|---|
| `adodbapi` (this project, also on [PyPI](https://pypi.org/project/adodbapi/)) | 2.6.x | IronPython 3, using ADO through COM |
| [pywin32](https://github.com/mhammond/pywin32/tree/main/adodbapi) | 2.7 and later | CPython |
| [`adodbapi-net`](https://pypi.org/project/adodbapi-net/) (formerly [`adodbapi-ironpython`](https://pypi.org/project/adodbapi-ironpython/)) | 3.x | IronPython 3, and CPython with pythonnet, using ADO.NET with OLE DB or ODBC |

## Installing on IronPython 3.4 or later

From PyPI:

```
ipy -m pip install adodbapi
```

Or from a download on this page: unpack `adodbapi-2.6.4.tar.gz`, open a command window
in the unpacked folder, and run:

```
ipy setup.py install
```

## What's new in 2.6.4

Fixes for bugs reported on this project's old tracker:

- [#15](https://sourceforge.net/p/adodbapi/bugs/15/): dates before 1899-12-30 lost or gained part of a day.
- [#17](https://sourceforge.net/p/adodbapi/bugs/17/): datetime parameters with milliseconds raised an error; milliseconds are now kept.
- [#23](https://sourceforge.net/p/adodbapi/bugs/23/): `callproc` on a missing procedure now gives the server's own error.
- [#25](https://sourceforge.net/p/adodbapi/bugs/25/): `autocommit = False` now starts a transaction, so `commit()` works.
- [#27](https://sourceforge.net/p/adodbapi/bugs/27/): an empty string parameter is no longer stored as a single space.
- Tested by CI on 32-bit and 64-bit IronPython against Access, SQL Server, MariaDB and PostgreSQL.

[#21](https://sourceforge.net/p/adodbapi/bugs/21/) (datetime2 precision beyond milliseconds) needs ADO.NET:
it is fixed in [adodbapi-ironpython 3.0](https://pypi.org/project/adodbapi-ironpython/) (now adodbapi-net).

## 2.6.3

- An IronPython 3 maintenance release, based on 2.6.2, with fixes for IronPython 3.
- IronPython only: the CPython code and the Remote/Server (PyRO) modules have been removed.
- Integer parameters are sent to ADO as numbers, not as strings.
- Tested with IronPython 3.4.2 against Microsoft Access and SQL Server LocalDB.

The full release notes are in the readme inside the download.

## Source code and bug reports

- **IronPython:** source and issues at
  [github.com/vernondcole/adodbapi-net](https://github.com/vernondcole/adodbapi-net)
  ([report a bug](https://github.com/vernondcole/adodbapi-net/issues))
- **CPython:** [pywin32 issues](https://github.com/mhammond/pywin32/issues)

The SourceForge code repository and bug tracker are no longer updated; they are kept as an archive.
Older releases remain available on this page.

## License

LGPL. See `license.txt` in the download.

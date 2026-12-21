"""Installs the database drivers the adodbapi tests need for a 32- or 64-bit IronPython,
beyond those Chocolatey provides (MSOLEDBSQL and psqlODBC).

Usage: python install-adodbapi-drivers.py 32|64  (the bitness of the IronPython under test:
ipy32.exe or ipy.exe; the CPython running this script may differ). Adapted from pywin32's
.github/workflows/install-adodbapi-drivers.py.

64-bit Python: the Access Database Engine 2016 redistributable (the ACE OLE DB provider),
    downloaded directly because the Chocolatey package's link is dead. The registered provider
    name is exported to later workflow steps as ADODBAPI_ACCESS_PROVIDER.
32-bit Python: Access uses Microsoft.Jet.OLEDB.4.0, which ships with Windows.
Both: MariaDB Connector/ODBC of the same bitness, for the MariaDB server the tests use.
    (MySQL Connector/ODBC against MariaDB dropped connections now and then.)
    The 3.1 series: 3.2.11 returns REAL (DOUBLE) values rounded to 6 significant digits.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import winreg
from pathlib import Path
from urllib.request import urlretrieve

ACE_URL = "https://download.microsoft.com/download/3/5/C/35C84C36-661A-44E6-9324-8786B8DBE231/accessdatabaseengine_X64.exe"
ACE_SHA256 = "04e96c9f1a1f7d251a88aececf1dc10ff65950392787427c00814a43308003de"
ACE_PROVIDERS = ("Microsoft.ACE.OLEDB.16.0", "Microsoft.ACE.OLEDB.12.0")

MARIADB_ODBC = "https://dlm.mariadb.com/Connectors/odbc/connector-odbc-3.1.25"
MARIADB_ODBC_MSI = {  # bitness: (URL, SHA-256 from MariaDB's checksums/sha256sums.txt)
    "64": (
        MARIADB_ODBC + "/windows-amd64/mariadb-connector-odbc-3.1.25-winamd64.msi",
        "651425436d4eddff155b0cc2434ec1b1b6afd606d22cd9b210a090fa9811d3e1",
    ),
    "32": (
        MARIADB_ODBC + "/windows-x86/mariadb-connector-odbc-3.1.25-winx86.msi",
        "c2f5565fea29d37ca18818347196e6ebd94f032595d6b978d40ac414d4f8c3ed",
    ),
}


def download(url: str, sha256: str) -> Path:
    path = Path(os.environ.get("RUNNER_TEMP", ".")) / url.rpartition("/")[2]
    print("Downloading", url)
    urlretrieve(url, path)
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != sha256:
        raise RuntimeError(f"{path.name}: SHA-256 {actual}, expected {sha256}")
    return path


def registered_ace_provider() -> str | None:
    for provider in ACE_PROVIDERS:
        try:
            winreg.CloseKey(winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, provider))
        except OSError:
            continue
        return provider
    return None


def install_ace() -> None:
    subprocess.check_call((download(ACE_URL, ACE_SHA256), "/quiet", "/norestart"))
    provider = registered_ace_provider()
    if provider is None:
        raise RuntimeError("No Microsoft.ACE.OLEDB provider is registered")
    print("Using Access provider:", provider)
    github_env = os.environ.get("GITHUB_ENV")
    if github_env:
        with open(github_env, "a", encoding="utf-8") as file:
            file.write(f"ADODBAPI_ACCESS_PROVIDER={provider}\n")


def install_mariadb_odbc(bits: str) -> None:
    msi = download(*MARIADB_ODBC_MSI[bits])
    subprocess.check_call(("msiexec", "/i", msi, "/quiet", "/norestart"))


if __name__ == "__main__":
    if sys.argv[1:] not in (["32"], ["64"]):
        sys.exit("usage: install-adodbapi-drivers.py 32|64")
    if sys.argv[1] == "64":
        install_ace()
    install_mariadb_odbc(sys.argv[1])

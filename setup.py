"""adodbapi -- a pure Python PEP 249 DB-API package using Microsoft ADO

This package (adodbapi-net 3.x) runs only on IronPython 3. It uses ADO.NET,
with either OLE DB providers or ODBC drivers.
On CPython, adodbapi is included in pywin32 (version 2.7 and later).
"""

import sys

if getattr(getattr(sys, "implementation", None), "name", "") != "ironpython":
    sys.exit(
        "This package (adodbapi-net) runs only on IronPython 3.\n"
        "On CPython, adodbapi is included in pywin32:  pip install pywin32"
    )

CLASSIFIERS = """\
Development Status :: 5 - Production/Stable
Intended Audience :: Developers
License :: OSI Approved :: GNU Library or Lesser General Public License (LGPL)
Operating System :: Microsoft :: Windows
Programming Language :: Python
Programming Language :: Python :: 3
Programming Language :: Python :: Implementation :: IronPython
Programming Language :: SQL
Topic :: Software Development
Topic :: Software Development :: Libraries :: Python Modules
Topic :: Database
"""

NAME = "adodbapi-net"
MAINTAINER = "Vernon Cole"
MAINTAINER_EMAIL = "vernondcole@gmail.com"
DESCRIPTION = (
    """PEP 249 DB-API for IronPython 3 over ADO.NET, using OLE DB or ODBC (CPython: use pywin32)."""
)
URL = "https://github.com/vernondcole/adodbapi-net"
PROJECT_URLS = [  # written to PKG-INFO by sdist_pkg_info_21 below
    "Bug Tracker, https://github.com/vernondcole/adodbapi-net/issues",
    "adodbapi 2.6.x (ADO through COM), https://pypi.org/project/adodbapi/",
    "adodbapi in pywin32 (CPython), https://github.com/mhammond/pywin32/tree/main/adodbapi",
    "Bug Tracker (CPython), https://github.com/mhammond/pywin32/issues",
]
LICENSE = "LGPL"
CLASSIFIERS = filter(None, CLASSIFIERS.split("\n"))
AUTHOR = "Henrik Ekelund, Vernon Cole, et.al."
AUTHOR_EMAIL = "vernondcole@gmail.com"
PLATFORMS = ["Windows"]

VERSION = None  # in case searching for version fails
a = open("adodbapi.py")  # find the version string in the source code
for line in a:
    if "__version__" in line:
        VERSION = line.split("=", 1)[1].strip().strip("\"'")  # either quote style
        print('adodbapi version="%s"' % VERSION)
        break
a.close()


def setup_package():
    import os
    from distutils.command.build_py import build_py
    from distutils.command.sdist import sdist
    from distutils.core import setup

    class sdist_pkg_info_21(sdist):
        """Write PKG-INFO as metadata version 2.1, with the long description in its body.

        distutils writes metadata 1.1, with the long description as an indented header,
        and on Windows with CRLF line endings. PyPI's readers do not remove that
        indentation, so the description would not render.
        """

        def run(self):
            # PEP 625: the sdist is named <normalized name>-<version>.tar.gz
            self.distribution.get_fullname = lambda: "%s-%s" % (NAME.replace("-", "_"), VERSION)
            sdist.run(self)

        def make_release_tree(self, base_dir, files):
            sdist.make_release_tree(self, base_dir, files)
            pkg_info = os.path.join(base_dir, "PKG-INFO")
            with open(pkg_info, "rb") as f:
                lines = f.read().decode("utf-8").replace("\r\n", "\n").split("\n")
            headers, description = [], None
            for line in lines:
                if line.startswith("Description: "):
                    description = [line[len("Description: ") :]]
                elif description is not None and line.startswith(" " * 8):
                    description.append(line[8:])
                elif line:
                    headers.append(line)
            headers = [
                "Metadata-Version: 2.1" if h.startswith("Metadata-Version:") else h
                for h in headers
            ]
            headers += ["Project-URL: " + u for u in PROJECT_URLS]
            text = "\n".join(headers) + "\nDescription-Content-Type: text/markdown\n\n"
            text += "\n".join(description or []).rstrip() + "\n"
            with open(pkg_info, "wb") as f:
                f.write(text.encode("utf-8"))

    setup(
        cmdclass={"build_py": build_py, "sdist": sdist_pkg_info_21},
        name=NAME,
        maintainer=MAINTAINER,
        maintainer_email=MAINTAINER_EMAIL,
        description=DESCRIPTION,
        url=URL,
        keywords="database ado odbc dbapi db-api Microsoft SQL",
        ##        download_url=DOWNLOAD_URL,
        long_description=open("README.md").read().replace("\r\n", "\n"),  # IronPython keeps CRs
        license=LICENSE,
        classifiers=CLASSIFIERS,
        author=AUTHOR,
        author_email=AUTHOR_EMAIL,
        platforms=PLATFORMS,
        version=VERSION,
        package_dir={"adodbapi": ""},
        packages=["adodbapi"],
    )
    return


# This package is released as a source distribution only: a wheel (or other built
# distribution) would let pip install it on CPython without running the check above.
BUILT_DISTRIBUTIONS = {"bdist", "bdist_wheel", "bdist_egg", "bdist_dumb", "bdist_msi", "bdist_wininst", "bdist_rpm"}

if __name__ == "__main__":
    refused = BUILT_DISTRIBUTIONS.intersection(sys.argv[1:])
    if refused:
        sys.exit(
            "adodbapi-net is released as a source distribution only; %s is not supported.\n"
            "Install it from source:  ipy -m pip install adodbapi" % ", ".join(sorted(refused))
        )
    setup_package()

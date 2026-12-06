%pgdg_python3_setup

%global pypi_name zstandard

%{expand: %%global pybasever %(echo `%{__python3} -c "import sys; sys.stdout.write(sys.version[:4])"`)}
%global python3_sitearch %(%{__python3} -Esc "import sysconfig; print(sysconfig.get_path('platlib', vars={'platbase': '/usr', 'base': '%{_prefix}'}))")

Name:		python%{python3_pkgversion}-%{pypi_name}
Version:	0.26.0
Release:	1PGDG%{?dist}
Summary:	Zstandard bindings for Python
License:	(BSD-3-Clause OR GPL-2.0-only) AND MIT
URL:		https://github.com/indygreg/python-%{pypi_name}
Source0:	https://files.pythonhosted.org/packages/source/z/%{pypi_name}/%{pypi_name}-%{version}.tar.gz
# Only applied on RHEL, AL 2023 and SLES, where setuptools is older than 77 and
# does not know the SPDX license expression of pyproject.toml, and/or where an
# older trove-classifiers (2025.3.13 on AL 2023, also on SLES 16) rejects the
# free-threading classifier. It is listed on every distro, so that the SRPM
# always carries it.
Patch0:		zstandard-use-legacy-license-metadata.patch
BuildRequires:	gcc
BuildRequires:	libzstd-devel
BuildRequires:	python%{python3_pkgversion}-devel
BuildRequires:	python%{python3_pkgversion}-setuptools python%{python3_pkgversion}-packaging
BuildRequires:	python%{python3_pkgversion}-cffi

# https://github.com/indygreg/python-zstandard/issues/48
Provides:	bundled(zstd) = 1.6.0

%description
This project provides Python bindings for interfacing with the Zstandard\
compression library. A C extension and CFFI interface are provided.

%prep
%setup -q -n %{pypi_name}-%{version}
%if 0%{?rhel} || 0%{?amzn} || 0%{?suse_version}
%patch -P0 -p0
%endif
%{__rm} -rf %{pypi_name}.egg-info

%build
%{__python3} setup.py build

%install
%{__python3} setup.py install --no-compile --root %{buildroot}
%if 0%{?amzn} == 2023
# AL2023's brp-python-bytecompile doesn't auto-discover the python3.13
# alt-stack site-packages dir the way Fedora/RHEL's does, so __pycache__
# never gets populated. Bytecompile explicitly instead.
%py_byte_compile %{__python3} %{buildroot}%{python3_sitearch}/%{pypi_name}
%endif

%files
%license LICENSE zstd/COPYING
%doc README.rst
%{python3_sitearch}/%{pypi_name}-%{version}-py%{pybasever}.egg-info/
%{python3_sitearch}/%{pypi_name}/*.py*
%{python3_sitearch}/%{pypi_name}/py.typed
%{python3_sitearch}/%{pypi_name}/*.so
%if 0%{?rhel} || 0%{?fedora}
%{python3_sitearch}/%{pypi_name}/__pycache__/*.py*
%endif

%changelog
* Sun Dec 6 2026 Devrim Gunduz <devrim@gunduz.org> - 0.26.0-1PGDG
- Update to 0.26.0 per changes described at:
  https://github.com/indygreg/python-zstandard/releases/tag/0.26.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/820
- Update the legacy license metadata patch, and also drop the Python 3.15
  classifier with it.

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 0.25.0-4PGDG
- SLES 16: Apply the legacy license metadata patch too: its
  trove-classifiers rejects the free-threading classifier, so the build
  failed now that the package is built with python3.13 there. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 0.25.0-3PGDG
- Use %%pgdg_python3_setup from pgdg-srpm-macros 2.5.0 instead of the
  per-distro Python block and the __ospython macro. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Fri Sep 11 2026 Devrim Gunduz <devrim@gunduz.org> - 0.25.0-2PGDG
- Use the older license metadata form of pyproject.toml with a patch on RHEL,
  AL 2023 and SLES 15, as the setuptools there (68 on RHEL 8/9, 69 on RHEL 10
  and AL 2023) is older than 77, which 0.25.0 requires for the SPDX license
  expression. The same patch drops the "Programming Language :: Python ::
  Free Threading :: 1 - Unstable" classifier, which the older
  python3-trove-classifiers of AL 2023 (2025.3.13) does not know, and setuptools
  rejects the whole pyproject.toml when it is installed.
- Add AL 2023 support (the AL-2023 directory).
- Migrate %%python3_sitearch off the removed distutils.sysconfig module
  to sysconfig.get_path()
- Drop python-zstandard-deps.patch: it is no longer needed.
- Add missing BRs (python3-setuptools, python3-packaging, python3-cffi)
- Remove Fedora <= 42 support
- Add missing Fedora 44 pin (python3.14)

* Mon Aug 31 2026 Devrim Gunduz <devrim@gunduz.org> - 0.25.0-1PGDG.1
- Update to 0.25.0 per changes described at:
  https://pypi.org/project/zstandard/0.25.0/

* Fri Aug 28 2026 Devrim Gunduz <devrim@gunduz.org> - 0.23.0-46PGDG.1
- Package the .egg-info directory itself instead of globbing only its
  contents (egg-info/*), so RHEL/Fedora's pythondist.attr generator
  (which is anchored on the .egg-info directory entry) actually fires
  and emits the correct runtime Requires. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/226

* Tue Aug 25 2026 Devrim Gunduz <devrim@gunduz.org> - 0.23.0-45PGDG.1
- Explicitly bytecompile with %%py_byte_compile on Amazon Linux 2023.
  AL2023's brp-python-bytecompile doesn't auto-discover the python3.13
  alt-stack site-packages dir, so __pycache__ was never populated and
  the build failed with a missing-file error.

* Tue Aug 25 2026 Devrim Gunduz <devrim@gunduz.org> - 0.23.0-44PGDG.1
- Build against the python3.13 alt-stack on Amazon Linux 2023, to keep
  the Python stack consistent across all packages in the repo.

* Mon Sep 22 2025 Devrim Gunduz <devrim@gunduz.org> - 0.23.0-43PGDG.1
- Add Fedora 43 support

* Fri Jun 13 2025 Devrim Gunduz <devrim@gunduz.org> - 0.23.0-43PGDG
- Add SLES 15 support

* Tue May 27 2025 Devrim Gunduz <devrim@gunduz.org> - 0.23.0-42PGDG
- Initial packaging for the PostgreSQL RPM repository to support Barman
  on RHEL 9 and RHEL 8.

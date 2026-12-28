%pgdg_python3_setup

%global sname plac

%{expand: %%global py3ver %(echo `%{__python3} -c "import sys; sys.stdout.write(sys.version[:4])"`)}

%global python3_sitelib %(%{__python3} -Esc "import sysconfig; print(sysconfig.get_path('purelib', vars={'platbase': '/usr', 'base': '%{_prefix}'}))")

Name:		python3-plac
Version:	1.4.6
Release:	4PGDG%{?dist}
Summary:	The smartest command line arguments parser in the world
License:	BSD-2-Clause
URL:		https://github.com/ialbert/plac
Source0:	https://github.com/ialbert/plac/archive/v%{version}/plac-%{version}.tar.gz
# Man page written for Fedora in groff_man(7) format based on --help output
Source1:	plac_runner.py.1

BuildArch:	noarch

BuildRequires:	python%{python3_pkgversion}-devel python%{python3_pkgversion}-setuptools

Provides:	python3-%{sname}%{?_isa} = %{version}-%{release}
Provides:	python%{python3_pkgversion}dist(%{name}) = %{version}-%{release}

%description
plac is a Python package that can generate command line parameters from
function signatures.

plac works on Python 2.6 through all versions of Python 3.

plac has no dependencies beyond modules already present in the Python standard
library.

plac implements most of its functionality in a single file that may be included
in your source code.}

%prep
%setup -q -n plac-%{version}

%build
%{__python3} setup.py build

%install
%{__python3} setup.py install --no-compile --root %{buildroot}

# Install man file
%{__install} -t '%{buildroot}%{_mandir}/man1' -m 0644 -p -D '%{SOURCE1}'

# Create __pycache__ directories and their contents in SLES *too*:
%if 0%{?suse_version}
%py3_compile %{buildroot}%{python3_sitelib}
%endif
%if 0%{?amzn} == 2023
# AL2023's brp-python-bytecompile doesn't auto-discover the python3.13
# alt-stack site-packages dir the way Fedora/RHEL's does, so __pycache__
# never gets populated. Bytecompile explicitly instead.
%py_byte_compile %{__python3} %{buildroot}%{python3_sitelib}
%endif

%files
%doc CHANGES.md README.md RELEASE.md
%{_bindir}/plac_runner.py
%{_mandir}/man1/plac_runner.py.1*
%dir %{python3_sitelib}/%{sname}-%{version}-py%{py3ver}.egg-info
%{python3_sitelib}/%{sname}-%{version}-py%{py3ver}.egg-info/*
%{python3_sitelib}/%{sname}*py
%{python3_sitelib}/__pycache__/%{sname}*pyc

%changelog
* Mon Dec 28 2026 Devrim Gündüz <devrim@gunduz.org> - 1.4.6-4PGDG
- Remove the dependency on python3.X-python3-plac. There is no such
  package, so the package could not be installed. plac only needs the
  Python standard library.

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 1.4.6-3PGDG
- Use %%pgdg_python3_setup from pgdg-srpm-macros 2.5.0 instead of the
  per-distro Python block and the __ospython macro. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Fri Sep 11 2026 Devrim Gunduz <devrim@gunduz.org> - 1.4.6-2PGDG
- Migrate %%python3_sitelib off the removed distutils.sysconfig module
  to sysconfig.get_path()
- Add missing BR (python3-setuptools), needed by setup.py's own build
- Remove Fedora <= 42 support
- Add missing Fedora 44 pin (python3.14)

* Mon Aug 31 2026 Devrim Gündüz <devrim@gunduz.org> - 1.4.6-1PGDG
- Update to 1.4.6 per changes described at:
  https://github.com/ialbert/plac/releases/tag/v1.4.6

* Tue Aug 25 2026 Devrim Gündüz <devrim@gunduz.org> - 1.3.5-44PGDG
- Explicitly bytecompile with %%py_byte_compile on Amazon Linux 2023.
  AL2023's brp-python-bytecompile doesn't auto-discover the python3.13
  alt-stack site-packages dir, so __pycache__ was never populated and
  the build would have failed with a missing-file error (this file's
  __pycache__ entry in %%files, unlike its siblings', isn't gated to a
  specific distro set).

* Tue Aug 25 2026 Devrim Gündüz <devrim@gunduz.org> - 1.3.5-43PGDG
- Build against the python3.13 alt-stack on Amazon Linux 2023, to keep
  the Python stack consistent across all packages in the repo.

* Sat Oct 25 2025 Devrim Gündüz <devrim@gunduz.org> - 1.3.5-42PGDG
- Add SLES 16 support

* Wed Dec 18 2024 Devrim Gündüz <devrim@gunduz.org> - 1.3.5-2PGDG
- Add RHEL 10 support

* Tue Feb 20 2024 Devrim Gündüz <devrim@gunduz.org> - 1.3.5-1PGDG
- Initial packaging for the PostgreSQL RPM repository to support
  pg_statviz on RHEL 8 and SLES 15.

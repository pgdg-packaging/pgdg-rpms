%global sname python-systemd

%if 0%{?fedora} && 0%{?fedora} == 45
%global __python3 %{_bindir}/python3.15
%global python3_pkgversion 3.15
%endif
%if 0%{?fedora} && 0%{?fedora} == 44
%global __python3 %{_bindir}/python3.14
%global python3_pkgversion 3.14
%endif
%if 0%{?fedora} && 0%{?fedora} == 43
%global __python3 %{_bindir}/python3.14
%global python3_pkgversion 3.14
%endif
%if 0%{?rhel} && 0%{?rhel} <= 10
%global	__python3 %{_bindir}/python3.12
%global	python3_pkgversion 3.12
%endif
%if 0%{?amzn} == 2023
%global	__python3 %{_bindir}/python3.13
%global	python3_pkgversion 3.13
%endif
%if 0%{?suse_version} == 1500
%global	__python3 %{_bindir}/python3.11
%global	python3_pkgversion 311
# Build the python311 flavor with the SUSE pyproject macros, instead of
# the default python3 (3.6):
%global	pythons python311
%global	python3_sitearch %{_libdir}/python3.11/site-packages
%endif
%if 0%{?suse_version} >= 1600
%global	__python3 %{_bindir}/python3.13
%global	python3_pkgversion 313
%endif

Name:		python%{python3_pkgversion}-systemd
Version:	235
Release:	47PGDG%{?dist}
Summary:	Python module wrapping libsystemd functionality

License:	LGPL-2.1-or-later
URL:		https://github.com/systemd/%{sname}
Source0:	https://github.com/systemd/%{sname}/archive/v%{version}.tar.gz#/%{sname}-%{version}.tar.gz

Patch0:		https://github.com/systemd/%{sname}/pull/140.patch

BuildRequires:	make gcc systemd-devel
BuildRequires:	python%{python3_pkgversion}-devel
BuildRequires:	python%{python3_pkgversion}-pip
BuildRequires:	python%{python3_pkgversion}-setuptools
BuildRequires:	python%{python3_pkgversion}-wheel

Provides:	python3-%{sname}%{?_isa} = %{version}-%{release}
Provides:	python%{python3_pkgversion}dist(%{name}) = %{version}-%{release}

%if 0%{?suse_version} >= 1500
BuildRequires:	python-rpm-macros
%else
BuildRequires:	pyproject-rpm-macros
%endif

%description
Python module for native access to the libsystemd facilities. Functionality
includes sending of structured messages to the journal and reading journal
files, querying machine and boot identifiers and a lists of message identifiers
provided by systemd. Other functionality provided the library is also wrapped

%prep
%setup -q -n %{sname}-%{version}
%patch -P 0 -p1
sed -i 's/py\.test/pytest/' Makefile

%build
%pyproject_wheel

%install
%pyproject_install

%files
%license LICENSE.txt
%doc README.md NEWS
%{python3_sitearch}/systemd/
%{python3_sitearch}/systemd_python-%{version}.dist-info

%changelog
* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 235-47PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Oct 23 2026 Devrim Gunduz <devrim@gunduz.org> - 235-46PGDG
- Add the missing python%%{python3_pkgversion}-wheel BR: setuptools on RHEL 8
  (68) cannot build wheels without it. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Sun Oct 11 2026 Devrim Gunduz <devrim@gunduz.org> - 235-45PGDG
- Build the python311 flavor on SLES 15. The SUSE pyproject macros built
  for the default python3 (3.6), so the build failed there. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/226
- Set python3_sitearch to the python3.11 one on SLES 15, too: the SUSE macro
  points to the default python3 (3.6).

* Fri Sep 11 2026 Devrim Gunduz <devrim@gunduz.org> - 235-44PGDG
- Fix Fedora 44 mapped to python3.15 instead of python3.14
- Add Fedora 45 support (python3.15)
- Remove Fedora <= 42 support

* Thu Sep 10 2026 Devrim Gunduz <devrim@gunduz.org> - 235-44PGDG
- Add missing BR

* Tue Aug 25 2026 Devrim Gunduz <devrim@gunduz.org> - 235-43PGDG
- Build against the python3.13 alt-stack on Amazon Linux 2023, to keep
  the Python stack consistent across all packages in the repo.

* Thu Apr 23 2026 Devrim Gunduz <devrim@gunduz.org> - 235-42PGDG
- Initial packaging for the PostgreSQL RPM repository to support
  patroni.

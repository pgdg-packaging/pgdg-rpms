%pgdg_python3_setup

%global modname etcd
%global srcname python-%{modname}

%{expand: %%global py3ver %(echo `%{__python3} -c "import sys; sys.stdout.write(sys.version[:4])"`)}
%global python3_sitelib %(%{__python3} -Esc "import sysconfig; print(sysconfig.get_path('purelib', vars={'platbase': '/usr', 'base': '%{_prefix}'}))")

Name:		python%{python3_pkgversion}-%{modname}
Version:	0.4.5
Release:	54PGDG%{?dist}
Summary:	A python client library for etcd

License:	MIT
URL:		http://pypi.python.org/pypi/%{srcname}
# Using the github URL because the tarball file at pypi excludes
# the license file. But github tarball files are named awkwardly.
Source0:	https://github.com/jplana/%{srcname}/archive/%{version}.tar.gz

BuildArch:	noarch
BuildRequires:	python%{python3_pkgversion}-setuptools

# See https://bugzilla.redhat.com/1393497
# Also https://fedoraproject.org/wiki/Packaging:Guidelines#Noarch_with_Unported_Dependencies
ExclusiveArch:	noarch %{ix86} x86_64 %{arm} aarch64 ppc64le s390x powerpc64le

%if 0%{?fedora} && 0%{?fedora} >= 41
Requires:	python3-urllib3 >= 1.7.1
Requires:	python3-dns >= 1.13.0
%endif

%if 0%{?rhel} && 0%{?rhel} >= 10
Requires:	python3-urllib3 >= 1.7.1
Requires:	python3-dns >= 1.13.0
%endif

%if 0%{?rhel} && 0%{?rhel} <= 9
Requires:	python%{python3_pkgversion}-urllib3 >= 1.7.1
Requires:	python%{python3_pkgversion}-dns >= 1.13.0
%endif

%if 0%{?suse_version}
%if 0%{?suse_version} >= 1500
Requires:	python%{python3_pkgversion}-urllib3 >= 1.7.1
Requires:	python%{python3_pkgversion}-dnspython >= 1.13.0
%endif
%endif

%if 0%{?fedora} && 0%{?fedora} >= 45
# Fedora 45 dropped python3-etcd. Replace the Fedora 44 one on upgrades:
Provides:	python3-%{modname} = %{version}-%{release}
Obsoletes:	python3-%{modname} < 0.5.0
%endif

%description
Client library for interacting with an etcd service, providing Python
access to the full etcd REST API. Includes authentication, accessing
and manipulating shared content, managing cluster members, and leader
election.

%prep
%autosetup -p1 -n %{srcname}-%{version}

%build
%{__python3} setup.py build

%install
%{__rm} -rf %{buildroot}
%{__python3} setup.py install --root %{buildroot} -O1 --skip-build

%files
%doc README.rst
%license LICENSE.txt
%{python3_sitelib}/*

%changelog
* Tue Dec 15 2026 Devrim Gunduz <devrim@gunduz.org> - 0.4.5-54PGDG
- Add Fedora 45 support: Fedora 45 does not ship python3-etcd anymore, so
  patroni-etcd could not be installed there. Obsolete the python3-etcd of
  Fedora 44 on upgrades.
- Do not use distutils to find the site-packages directory, as it is not
  in Python 3.12 and later.

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 0.4.5-53PGDG
- Use %%pgdg_python3_setup from pgdg-srpm-macros 2.5.0 instead of the
  per-distro Python block and the __ospython macro. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Fri Sep 11 2026 Devrim Gunduz <devrim@gunduz.org> - 0.4.5-52PGDG
- Remove Fedora <= 42 support
- Add missing Fedora 44 pin (python3.14)
- Add missing BR (python3-setuptools)

* Tue Aug 25 2026 Devrim Gunduz <devrim@gunduz.org> - 0.4.5-51PGDG
- Build against the python3.13 alt-stack on Amazon Linux 2023, to keep
  the Python stack consistent across all packages in the repo.

* Sat Oct 25 2025 Devrim Gunduz <devrim@gunduz.org> - 0.4.5-50PGDG
- Add SLES 16 support

* Mon Sep 22 2025 Devrim Gunduz <devrim@gunduz.org> - 0.4.5-49PGDG.1
- Add Fedora 43 support

* Mon May 26 2025 Devrim Gündüz <devrim@gunduz.org> - 0.4.5-49PGDG
- Rebuild

* Wed May 21 2025 Devrim Gündüz <devrim@gunduz.org> - 0.4.5-48PGDG
- Fix conditionals around dependency definitions.

* Wed May 21 2025 Devrim Gündüz <devrim@gunduz.org> - 0.4.5-47PGDG
- Rebuild against Python 3.12 on RHEL 8 and 9 and Python 3.11 on SLES 15.

* Wed Jan 10 2024 Devrim Gündüz <devrim@gunduz.org> - 0.4.5-46PGDG
- Remove RHEL 7 support
- Add PGDG branding

* Wed Jan 10 2024 Devrim Gündüz <devrim@gunduz.org> - 0.4.5-45
- Add explicit dependencies for RHEL >= 8

* Fri Jun 2 2023 Devrim Gündüz <devrim@gunduz.org> - 0.4.5-44
- Add SLES 15 support.

* Thu Mar 23 2023 Devrim Gündüz <devrim@gunduz.org> - 0.4.5-43
- Fix a dependency name

* Wed Sep 21 2022 Devrim Gündüz <devrim@gunduz.org> - 0.4.5-42
- Fix dependencies. The previous one was for tests. Now we specify
  runtime dependencies.

* Wed Aug 5 2020 Devrim Gündüz <devrim@gunduz.org> - 0.4.5-20
- Initial packaging for PostgreSQL RPM repository to satisfy
  patroni dependency on RHEL 8

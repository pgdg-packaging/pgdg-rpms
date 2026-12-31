%pgdg_python3_setup

Name:		python%{python3_pkgversion}-dns
Version:	2.9.2
Release:	45PGDG%{?dist}
Summary:	DNS toolkit for Python

Group:		Development/Languages
License:	MIT
URL:		http://www.dnspython.org/

Source0:	https://github.com/rthalley/dnspython/releases/download/v%{version}/dnspython-%{version}.tar.gz
Patch0:		pgdg-python3-dns-removehatchling.patch

BuildArch:	noarch

BuildRequires:	python%{python3_pkgversion}-devel
BuildRequires:	python%{python3_pkgversion}-pip
BuildRequires:	python%{python3_pkgversion}-setuptools
BuildRequires:	python%{python3_pkgversion}-wheel
%if 0%{?suse_version} >= 1500
BuildRequires:	python-rpm-macros
%else
BuildRequires:	pyproject-rpm-macros
%endif

Provides:	python%{python3_pkgversion}dist(dnspython) = %{version}-%{release}

%if 0%{?suse_version} >= 1500
# SUSE ships the same files in python311-dnspython (SLES 15) and
# python313-dnspython (SLES 16). Replace that package:
Provides:	python%{python3_pkgversion}-dnspython = %{version}-%{release}
Obsoletes:	python%{python3_pkgversion}-dnspython < %{version}-%{release}
%endif

%description
dnspython is a DNS toolkit for Python. It supports almost all record
types. It can be used for queries, zone transfers, and dynamic
updates. It supports TSIG authenticated messages and EDNS0.

dnspython provides both high and low level access to DNS. The high
level classes perform queries for data of a given name, type, and
class, and return an answer set. The low level classes allow direct
manipulation of DNS zones, messages, names, and records.

%prep
%setup -q -n dnspython-%{version}
%patch -P 0 -p0
# The trove-classifiers module of SLES 16 does not know Python 3.15 yet, and
# setuptools rejects pyproject.toml when it is installed:
%{__sed} -i '/"Programming Language :: Python :: 3\.15",/d' pyproject.toml

# strip exec permissions so that we don't pick up dependencies from docs
find examples -type f | xargs chmod a-x

%build
%pyproject_wheel

%install
%pyproject_install

%files -n python%{python3_pkgversion}-dns
%defattr(-,root,root,-)
# Add README.* when it is included with the source (commit a906279)
%doc {ChangeLog,LICENSE,examples}
%{python3_sitelib}/dnspython-*.dist-info/
%{python3_sitelib}/dns

%changelog
* Thu Dec 31 2026 Devrim Gunduz <devrim@gunduz.org> - 2.9.2-45PGDG
- Escape the macro in changelog item, otherwise it expands and shows full
  macro.

* Mon Dec 28 2026 Devrim Gunduz <devrim@gunduz.org> - 2.9.2-44PGDG
- SLES 16: Obsolete and provide python313-dnspython, as SUSE ships the same
  files in that package, so the two packages conflicted.
- SLES 15: Do the same for python311-dnspython.

* Wed Nov 4 2026 Devrim Gunduz <devrim@gunduz.org> - 2.9.2-43PGDG
- Remove the Provides: python3-%%{sname} line: sname is not defined, so
  the package provided the literal "python3-%%{sname}" string.

* Wed Nov 4 2026 Devrim Gunduz <devrim@gunduz.org> - 2.9.2-42PGDG
- Update to 2.9.2 per changes described at:
  https://github.com/rthalley/dnspython/releases/tag/v2.9.2
  This release adds bounds checks to the WKS record parser. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/531

* Fri Oct 30 2026 Devrim Gunduz <devrim@gunduz.org> - 2.9.1-43PGDG
- Remove the Python 3.15 classifier from pyproject.toml: setuptools rejects
  it when an older trove-classifiers module is installed, as on SLES 16.

* Fri Oct 30 2026 Devrim Gunduz <devrim@gunduz.org> - 2.9.1-42PGDG
- Update to 2.9.1 per changes described at:
  https://github.com/rthalley/dnspython/releases/tag/v2.9.1
- Update Patch0: 2.9.1 builds with uv_build, which we do not package, so
  build with setuptools instead, and use the old license table: the PEP 639
  license string needs setuptools >= 77.
- Remove the version workaround: pyproject.toml sets it statically now.

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 2.8.0-53PGDG
- Use %%pgdg_python3_setup from pgdg-srpm-macros 2.5.0 instead of the
  per-distro Python block and the __ospython macro. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Sun Oct 11 2026 Devrim Gunduz <devrim@gunduz.org> - 2.8.0-52PGDG
- Build the python311 flavor on SLES 15. The SUSE pyproject macros built
  for the default python3 (3.6), so the build failed there. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/226
- Set python3_sitelib to the python3.11 one on SLES 15, too: the SUSE macro
  points to the default python3 (3.6).

* Thu Oct 08 2026 Devrim Gunduz <devrim@gunduz.org> - 2.8.0-51PGDG
- Set the version statically in pyproject.toml, so that the package does not
  install dnspython-0.0.0.dist-info, which made security scanners report
  CVEs that are already fixed in 2.8.0. Patch by Surabhi Bhat. Per
  https://github.com/pgdg-packaging/pgdg-rpms/pull/243
- Add missing python3-wheel BR
- Set __python3 on SLES 15, so that the build uses python3.11

* Fri Sep 11 2026 Devrim Gunduz <devrim@gunduz.org> - 2.8.0-50PGDG
- Remove Fedora <= 42 support

* Thu Sep 10 2026 Devrim Gunduz <devrim@gunduz.org> - 2.8.0-49PGDG
- Add missing BR

* Fri Aug 28 2026 Devrim Gunduz <devrim@gunduz.org> - 2.8.0-48PGDG
- Package the .dist-info directory itself instead of globbing only its
  contents (dist-info/*), so RHEL/Fedora's pythondist.attr generator
  (which is anchored on the .dist-info directory entry) actually fires
  and emits the correct runtime Requires. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/226

* Tue Aug 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.8.0-47PGDG
- Also set __python3 (not just __ospython) for Amazon Linux 2023, so
  %%pyproject_wheel/%%pyproject_install actually build against python3.13
  instead of silently falling back to the system default python3
  (__ospython only affects this repo's own macro computations, not
  RPM's own pyproject/site-packages macros).

* Tue Aug 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.8.0-46PGDG
- Build against the python3.13 alt-stack on Amazon Linux 2023, to keep
  the Python stack consistent across all packages in the repo.

* Wed May 6 2026 Devrim Gunduz <devrim@gunduz.org> - 2.8.0-45PGDG
- Fix Provides so that it provides the correct package name. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/190

* Mon May 4 2026 Devrim Gunduz <devrim@gunduz.org> - 2.8.0-44PGDG
- Use Python 3.14 on Fedora 44. Many BRs and Requires are not ready for 3.15.
  Per #167.
- Fix https://github.com/pgdg-packaging/pgdg-rpms/issues/180

* Thu Apr 9 2026 Devrim Gunduz <devrim@gunduz.org> - 2.8.0-43PGDG
- Fix a dependency issue

* Thu Apr 9 2026 Devrim Gunduz <devrim@gunduz.org> - 2.8.0-42PGDG
- Update to 2.8.0, per:
  https://github.com/pgdg-packaging/pgdg-rpms/issues/180
- Add Fedora 44 support

* Mon Sep 22 2025 Devrim Gunduz <devrim@gunduz.org> - 1.15.0-42PGDG.1
- Add Fedora 43 support

* Wed May 21 2025 Devrim Gunduz <devrim@gunduz.org> - 1.15.0-42PGDG
- Initial packaging for the PostgreSQL RPM repository to support
  patroni-etcd package on RHEL 9.

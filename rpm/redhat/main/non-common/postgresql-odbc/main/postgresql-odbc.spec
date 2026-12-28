%{!?runselftest:%global runselftest 0}

%global pgodbcmajver 18
%global pgodbcmidver 00
%global pgodbcminver 0011

Name:		postgresql%{pgmajorversion}-odbc
Summary:	PostgreSQL ODBC driver
Version:	%{pgodbcmajver}.%{pgodbcmidver}.%{pgodbcminver}
Release:	1PGDG%{?dist}
%if 0%{?pgminorversion:1}
# pgminorversion is the PostgreSQL minor release that the build servers
# build against (global/Makefile.global): require at least that one, at
# build time and at runtime.
# The other postgresqlNN-* dependencies need no version here: the PostgreSQL
# subpackages require each other's exact version-release (all of them pin
# the client package, which pins -libs), so the server, contrib etc. follow
# -devel at build time and -libs at runtime.
BuildRequires:	postgresql%{pgmajorversion}-devel >= %{pgminorversion}
Requires:	postgresql%{pgmajorversion}-libs%{?_isa} >= %{pgminorversion}
%endif
License:	LGPLv2
URL:		https://odbc.postgresql.org/

Source0:	https://github.com/postgresql-interfaces/psqlodbc/archive/refs/tags/REL-%{pgodbcmajver}_%{pgodbcmidver}_%{pgodbcminver}.tar.gz
Source1:	acinclude.m4

BuildRequires:	autoconf krb5-devel make pam-devel automake libtool
BuildRequires:	pam-devel postgresql%{pgmajorversion}-devel
BuildRequires:	unixODBC-devel
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

Requires:	postgresql%{pgmajorversion}-libs
%if 0%{?suse_version} >= 1500
Requires:	krb5
%else
Requires:	krb5-libs
%endif

%if 0%{?fedora} >= 42
BuildRequires:	zlib-ng-compat-devel
Requires:	zlib-ng-compat
%endif
%if 0%{?rhel} >= 8
BuildRequires:	zlib-devel
Requires:	zlib
%endif
%if 0%{?suse_version} >= 1500
BuildRequires:	zlib-devel
Requires:	libz1
%endif
%if 0%{?suse_version} >= 1500
Requires:	libopenssl3
BuildRequires:	libopenssl-3-devel
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8 || 0%{?amzn}
Requires:	openssl-libs >= 1.1.1k
BuildRequires:	openssl-devel
%endif

Provides:	postgresql-odbc%{?_isa} >= 08.00.0100

%description
This package includes the driver needed for applications to access a
PostgreSQL system via ODBC (Open Database Connectivity).

%prep
%setup -q -n psqlodbc-REL-%{pgodbcmajver}_%{pgodbcmidver}_%{pgodbcminver}

%ifarch ppc64le
sed -i "s:elf64ppc:elf64lppc:g" configure.ac
%endif

# Some missing macros. Courtesy Owen Taylor <otaylor@redhat.com>.
%{__cp} -p %{SOURCE1} .
# Use build system's libtool.m4, not the one in the package.
%{__rm} -f libtool.m4

autoreconf -i

%build
./configure --with-unixodbc --with-libpq=%{pginstdir} \
	-disable-dependency-tracking --libdir=%{_libdir}
%{__make} %{?_smp_mflags}

%install
%{__rm} -rf %{buildroot}
%makeinstall

# Provide the old library name "psqlodbc.so" as a symlink,
# and remove the rather useless .la file

%{__install} -d -m 755 %{buildroot}%{pginstdir}/lib
pushd %{buildroot}%{pginstdir}/lib
	%{__ln_s} psqlodbcw.so psqlodbc.so
	%{__mv} %{buildroot}%{_libdir}/psqlodbc*.so %{buildroot}%{pginstdir}/lib
	%{__rm} %{buildroot}%{_libdir}/psqlodbcw.la
	%{__rm} %{buildroot}%{_libdir}/psqlodbca.la
popd

%check
%if %runselftest
# The regression tests in test/ use the drivers in .libs, through the
# odbc.ini and odbcinst.ini that they create there. Their DSNs leave the
# server and port empty, so libpq takes them from PGHOST and PGPORT, which
# point to the test server. server_version makes the suite compare with the
# expected outputs of that PostgreSQL major version in expected/vNN first,
# where it has them (e.g. v19, where standard_conforming_strings can no
# longer be turned off). CFLAGS_ADD is for the threads tests: the test
# Makefile does not link with libpthread, which RHEL 8's glibc needs.
export LC_ALL=C.UTF-8
%pgdg_check_init
pgdg_check_start main
cd test
pgdg_installcheck server_version=%{pgmajorversion} CFLAGS_ADD=-pthread
%endif

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files
%defattr(-,root,root)
%attr(755,root,root) %{pginstdir}/lib/psqlodbcw.so
%{pginstdir}/lib/psqlodbc.so
%{pginstdir}/lib/psqlodbca.so
%doc readme.txt
%license license.txt

%changelog
* Mon Dec 28 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0011-1PGDG
- Update to 18.00.0011 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/blob/REL-18_00_0011/Changelog.md
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/993

* Thu Dec 24 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0010-1PGDG
- Update to 18.00.0010 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/blob/REL-18_00_0010/Changelog.md
  This release fixes CVE-2026-159032 to CVE-2026-159039.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/977

* Thu Dec 10 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0009-1PGDG
- Update to 18.00.0009 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/blob/REL-18_00_0009/Changelog.md
  This release fixes CVE-2026-149018, CVE-2026-149019 and CVE-2026-149020.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/860

* Sun Nov 29 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0008-1PGDG
- Update to 18.00.0008 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/blob/REL-18_00_0008/Changelog.md
  This release fixes CVE-2026-138404, CVE-2026-138405 and CVE-2026-138406.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/764
- Build the regression tests with -pthread in %%check, needed on RHEL 8.

* Thu Nov 26 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0007-2PGDG
- Add %%check, running the upstream regression tests with the %%check
  helpers from pgdg-srpm-macros 2.0.0. It is disabled by default; enable
  it with --define 'runselftest 1'.

* Thu Nov 26 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0007-1PGDG
- Update to 18.00.0007 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/blob/REL-18_00_0007/Changelog.md
  This release fixes CVE-2026-136499 to CVE-2026-136515.

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0006-2PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Mon Nov 2 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0006-1PGDG
- Update to 18.00.0006 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/releases/tag/REL-18_00_0006
  This release fixes CVE-2026-120057 to CVE-2026-120067.
- Add missing make BR

* Mon Oct 12 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0005-1PGDG
- Update to 18.00.0005 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/releases/tag/REL-18_00_0005

* Mon Sep 14 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0004-1PGDG
- Update to 18.00.0004 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/releases/tag/REL-18_00_0004

* Thu Sep 10 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0003-1PGDG
- Update to 18.00.0003 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/releases/tag/REL-18_00_0003

* Mon Aug 24 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0002-2PGDG
- Fix OpenSSL dependency for Amazon Linux 2023

* Fri Jul 3 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0002-1PGDG
- Update to 18.00.0002 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/releases/tag/REL-18_00_0002

* Mon Mar 23 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0001-1PGDG
- Update to 18.00.0001

* Thu Mar 19 2026 Devrim Gündüz <devrim@gunduz.org> - 18.00.0000-1PGDG
- Update to 18.00.0000

* Tue Mar 10 2026 Devrim Gündüz <devrim@gunduz.org> - 17.00.0008-1PGDG
- Update to 17.00.0008

* Tue Nov 25 2025 Devrim Gündüz <devrim@gunduz.org> - 17.00.0007-1PGDG
- Update to 17.00.0007

* Wed Nov 5 2025 Devrim Gündüz <devrim@gunduz.org> - 17.00.0006-4PGDG
- Rebuild against OpenSSL 3 on SLES 15

* Thu Oct 30 2025 Devrim Gündüz <devrim@gunduz.org> - 17.00.0006-3PGDG
- Rebuild because of a package signing issue on Fedora 43

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 17.00.0006-2PGDG
- Add/improve SLES 16 support

* Thu Jun 12 2025 Devrim Gündüz <devrim@gunduz.org> - 17.00.0006-1PGDG
- Update to 17.00.0006 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/releases/tag/REL-17_00_0006

* Wed May 28 2025 Devrim Gündüz <devrim@gunduz.org> - 17.00.0005-1PGDG
- Update to 17.00.0005 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/releases/tag/REL-17_00_0005

* Wed Feb 26 2025  Devrim Gündüz <devrim@gunduz.org> - 17.00.0004-4PGDG
- Add missing BR and remove redundant BR

* Sun Dec 29 2024 Devrim Gündüz <devrim@gunduz.org> - 17.00.0004-3PGDG
- Fix SLES 15 dependency and add proper Fedora 41 support

* Mon Dec 16 2024 Devrim Gündüz <devrim@gunduz.org> - 17.00.0004-2PGDG
- Fix version number in spec file and really update to 17.00.0004 :(
- Fix ppc64le builds.

* Wed Dec 11 2024 Devrim Gündüz <devrim@gunduz.org> - 17.00.0004-1PGDG
- Update to 17.00.0004 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/releases/tag/REL-17_00_0004

* Mon Nov 25 2024 Devrim Gündüz <devrim@gunduz.org> - 17.00.0003-1PGDG
- Update to 17.00.0003 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/releases/tag/REL-17_00_0003

* Wed Oct 2 2024 Devrim Gündüz <devrim@gunduz.org> - 17.00.0002-1PGDG
- Update to 17.00.0002 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/releases/tag/REL-17_00_0002

* Sun Sep 29 2024 Devrim Gündüz <devrim@gunduz.org> - 17.00.0001-1PGDG
- Update to 17.00.0001 per changes described at:
  https://github.com/postgresql-interfaces/psqlodbc/releases/tag/REL-17_00_0001

* Fri Sep 27 2024 Devrim Gündüz <devrim@gunduz.org> - 17.00.0000-1PGDG
- Update to 17.00.0000

* Wed May 29 2024 Devrim Gündüz <devrim@gunduz.org> - 16.00.0005-1PGDG
- Update to 16.00.0005
- Update download URL

* Sun Sep 17 2023 Devrim Gündüz <devrim@gunduz.org> - 16.00.0000-1PGDG
- Update to 16.00.0000

* Mon Aug 21 2023 Devrim Gündüz <devrim@gunduz.org> - 15.00.0000-2PGDG
- Remove RHEL 6 bits
- Fix rpmlint warnings

* Fri Jun 23 2023 Devrim Gündüz <devrim@gunduz.org> - 15.00.0000-1PGDG
- Update to 15.00.0000

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 13.02.0000-2PGDG
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Mon Oct 25 2021 Devrim Gündüz <devrim@gunduz.org> - 13.02.0000-1PGDG
- Update to 13.02.0000

* Wed May 12 2021 Devrim Gündüz <devrim@gunduz.org> - 13.01.0000-1PGDG
- Update to 13.01.0000

* Wed Dec 23 2020 Devrim Gündüz <devrim@gunduz.org> - 13.00.0000-1PGDG
- Update to 13.00.0000

* Thu May 28 2020 Devrim Gündüz <devrim@gunduz.org> - 12.02.0000-1PGDG
- Update to 12.02.0000

* Thu May 21 2020 Devrim Gündüz <devrim@gunduz.org> - 12.01.0000-2PGDG
- Add debuginfo packages, per Aqeel.

* Mon Jan 27 2020 Devrim Gündüz <devrim@gunduz.org> - 12.01.0000-1PGDG
- Update to 12.01.0000

* Mon Oct 28 2019 Devrim Gündüz <devrim@gunduz.org> - 12.00.0000-1PGDG
- Update to 12.00.0000

* Thu Sep 26 2019 Devrim Gündüz <devrim@gunduz.org> - 11.01.0000-1PGDG.1
- Rebuild for PostgreSQL 12

* Tue May 28 2019 Devrim Gündüz <devrim@gunduz.org> - 11.01.0000-1PGDG
- Update to 11.01.0000

* Tue Dec 11 2018 Devrim Gündüz <devrim@gunduz.org> - 11.00.0000-1PGDG
- Update to 11.00.0000

* Mon Oct 15 2018 Devrim Gündüz <devrim@gunduz.org> - 10.03.0000-1PGDG.1
- Rebuild against PostgreSQL 11.0

* Sun May 27 2018 - Devrim Gündüz <devrim@gunduz.org> - 10.03.0000-1
- Update to 10.03.0000

* Fri Mar 30 2018 - Devrim Gündüz <devrim@gunduz.org> - 10.02.0000-1
- Update to 10.02.0000

* Tue Jan 2 2018 - Devrim Gündüz <devrim@gunduz.org> - 10.01.0000-1
- Update to 10.01.0000

* Sun Oct 15 2017 - Devrim Gündüz <devrim@gunduz.org> - 10.00.0000-1
- Update to 10.00.0000

* Fri Sep 22 2017 - Devrim Gündüz <devrim@gunduz.org> - 09.06.0500-1
- Update to 09.06.0500

* Wed Aug 2 2017 - Devrim Gündüz <devrim@gunduz.org> - 09.06.0410-1
- Update to 09.06.0410

* Sun May 28 2017 - Devrim Gündüz <devrim@gunduz.org> - 09.06.0310-1
- Update to 09.06.0310

* Wed May 10 2017 - Devrim Gündüz <devrim@gunduz.org> - 09.06.0300-1
- Update to 09.06.0300

* Thu Apr 6 2017 - Devrim Gündüz <devrim@gunduz.org> - 09.06.0200-1
- Update to 09.06.0200

* Wed Feb 8 2017 - Devrim Gündüz <devrim@gunduz.org> - 09.06.0100-1
- Update to 09.06.0100

* Fri Aug 26 2016 - Devrim Gündüz <devrim@gunduz.org> - 09.05.0400-1
- Update to 09.05.0400
- Remove ancient comments from the header of the spec file.

* Mon Apr 18 2016 - Devrim Gündüz <devrim@gunduz.org> - 09.05.0200-1
- Update to 09.05.0200

* Mon Jan 18 2016 - Devrim Gündüz <devrim@gunduz.org> - 09.05.0100-1
- Update to 09.05.0100
- Update download URL
- Use a few more macros in spec file.

* Sun Apr 5 2015 - Devrim Gündüz <devrim@gunduz.org> - 09.03.0400-1
- Update to 09.03.0400
- Provide postgresql-odbc package (versionless)
- Update URL

* Mon May 19 2014 - Devrim Gündüz <devrim@gunduz.org> - 09.03.0300-1
- Update to 09.03.0300

* Fri Dec 20 2013 - Devrim Gündüz <devrim@gunduz.org> - 09.03.0100-1
- Update to 09.03.0100

* Sat Nov 9 2013 - Devrim Gündüz <devrim@gunduz.org> - 09.02.0100-1
- Update to 09.02.0100

* Sat Nov 9 2013 - Devrim Gündüz <devrim@gunduz.org> - 09.02.0200
- Update to 09.02.0200

* Mon Sep 10 2012 - Devrim Gündüz <devrim@gunduz.org> - 09.01.0200
- Update to 09.01.0200

* Tue Nov 8 2011 - Devrim Gündüz <devrim@gunduz.org> - 09.00.0310
- Update to 09.00.0310.

* Tue Nov 9 2010 - Devrim Gündüz <devrim@gunduz.org> - 09.00.0200
- Update to 09.00.0200, and also apply changes for new RPM layout.

* Tue Mar 9 2010 Devrim Gündüz <devrim@gunduz.org> 08.04.0200-1PGDG
- Update to 08.04.0200
- Use new parameter --with-libpq in order to support multiple version
  installation of PostgreSQL.
- Remove --with-odbcinst parameter.
- Add new global variable to support multiple version installation
  of PostgreSQL.
- Update URL.
- Update license
- Add new BRs, per Fedora spec.
- Use build system's libtool.m4, not the one in the package.
- Since it looks like upstream has decided to stick with psqlodbcw.so
  permanently, allow the library to have that name.  But continue to
  provide psqlodbc.so as a symlink.
- Add -disable-dependency-tracking, per Fedora spec.
- Trim changelog (see svn repo for history)

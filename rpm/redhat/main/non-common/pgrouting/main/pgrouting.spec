%global _vpath_builddir .
# SLES 15 stays on 4.0.3: pgRouting 4.1 needs Boost >= 1.74, which SLES 15.7
# does not have.
%if 0%{?suse_version} == 1500
%global pgroutingmajorversion 4.0
%global pgroutingminorversion 3
%else
%global pgroutingmajorversion 4.1
%global pgroutingminorversion 0
%endif
%global sname	pgrouting

Summary:	Routing functionality for PostGIS
Name:		%{sname}_%{pgmajorversion}
Version:	%{pgroutingmajorversion}.%{pgroutingminorversion}
Release:	2PGDG%{?dist}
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
License:	GPLv2+
Source0:	https://github.com/pgRouting/%{sname}/archive/v%{version}.tar.gz
URL:		https://pgrouting.org/
%if 0%{?suse_version} == 1500
BuildRequires:	cmake >= 3.12 boost-devel >= 1.56
%else
BuildRequires:	cmake >= 3.22
# pgRouting needs Boost >= 1.74, which is not the default on RHEL 8:
%if 0%{?rhel} == 8
BuildRequires:	boost1.78-devel
%else
BuildRequires:	boost-devel >= 1.74
%endif
%endif
BuildRequires:	gcc-c++ gmp-devel
# The default compiler of RHEL 8 cannot build pgRouting 4.1:
%if 0%{?rhel} == 8
BuildRequires:	gcc-toolset-14-gcc-c++ gcc-toolset-14-gcc-plugin-annobin
%endif
%if 0%{?fedora} >= 43 || 0%{?rhel} >= 8 || 0%{?suse_version} <= 1500
BuildRequires:	perl-version
%endif
BuildRequires:	postgresql%{pgmajorversion}-devel
Requires:	postgresql%{pgmajorversion} postgis

%description
pgRouting extends the PostGIS / PostgreSQL geospatial database to
provide geospatial routing functionality.

Advantages of the database routing approach are:

- Data and attributes can be modified by many clients, like QGIS and
uDig through JDBC, ODBC, or directly using Pl/pgSQL. The clients can
either be PCs or mobile devices)
- Data changes can be reflected instantaneously through the routing
engine. There is no need for precalculation.
- The “cost” parameter can be dynamically calculated through SQL and its
value can come from multiple fields or tables.

%prep
%setup -q -n %{sname}-%{version}

%build
%if 0%{?rhel} == 8
export PATH=/opt/rh/gcc-toolset-14/root/usr/bin:$PATH
%endif
%{__install} -d build
pushd build
%if 0%{?suse_version}
cmake .. \
%else
%cmake .. \
%endif
	-DCMAKE_INSTALL_PREFIX=%{_prefix} \
	-DPOSTGRESQL_BIN=%{pginstdir}/bin \
	-DCMAKE_BUILD_TYPE=Release \
%if 0%{?rhel} == 8
	-DBOOST_INCLUDEDIR=%{_includedir}/boost1.78 \
	-DBOOST_LIBRARYDIR=%{_libdir}/boost1.78 \
%endif
	-DBUILD_HTML=OFF -DBUILD_DOXY=OFF \
	-DLIB_SUFFIX=64

%cmake_build
popd

%install
%{__rm} -rf %{buildroot}
pushd build
%if 0%{?suse_version}
%{__make} install DESTDIR=%{buildroot}
%else
%cmake_install
%endif
popd

%post	-p /sbin/ldconfig
%postun	-p /sbin/ldconfig

%files
%defattr(644,root,root,755)
%license LICENSE
%doc README.md BOOST_LICENSE_1_0.txt
%attr(755,root,root) %{pginstdir}/lib/libpgrouting-%{pgroutingmajorversion}.so
%{pginstdir}/share/extension/%{sname}*

%changelog
* Thu Dec 24 2026 Devrim Gunduz <devrim@gunduz.org> - 4.1.0-2PGDG
- Keep SLES 15 on 4.0.3, as it does not have Boost >= 1.74.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/970

* Thu Dec 24 2026 Devrim Gunduz <devrim@gunduz.org> - 4.1.0-1PGDG
- Update to 4.1.0 per changes described at:
  https://github.com/pgRouting/pgrouting/releases/tag/v4.1.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/970
- Use a newer Boost on RHEL 8 and SLES 15, as Boost 1.74 is now required.
- Build with gcc-toolset-14 on RHEL 8 and with gcc13 on SLES 15.

* Wed Nov 25 2026 Devrim Gündüz <devrim@gunduz.org> - 4.0.3-1PGDG
- Update to 4.0.3 per changes described at:
  https://github.com/pgRouting/pgrouting/releases/tag/v4.0.3

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 4.0.2-3PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Sat Sep 5 2026 Devrim Gündüz <devrim@gunduz.org> - 4.0.2-2PGDG
- Fix SLES build failure: %%cmake resolves the source directory
  relative to the pushd'd build/ directory on SUSE, so use plain
  cmake .. there instead, matching h3.spec / h3-pg.spec
- Fix SLES %%install failure: %%cmake_install also assumes it's
  invoked from the source root, so combined with our manual
  pushd build it looked for build/build. Use plain make install
  on SUSE instead, same fix pattern as %%build.

* Sat Sep 5 2026 Devrim Gündüz <devrim@gunduz.org> - 4.0.2-1PGDG
- Update to 4.0.2 per changes described at:
  https://github.com/pgRouting/pgrouting/releases/tag/v4.0.2

* Mon Apr 13 2026 Devrim Gündüz <devrim@gunduz.org> - 4.0.1-3PGDG
- More CMake 4 fixes

* Wed Feb 25 2026 Devrim Gündüz <devrim@gunduz.org> - 4.0.1-2PGDG
- Switch to using %%cmake macro instead of %%cmake3. This fixes
  Fedora 44 build and also works on other RHEL/Fedora distros.

* Mon Feb 2 2026 Devrim Gündüz <devrim@gunduz.org> - 4.0.1-1PGDG
- Update to 4.0.1 per changes described at:
  https://github.com/pgRouting/pgrouting/releases/tag/v4.0.1
- Add SLES 16 support

* Sat Nov 8 2025 Devrim Gündüz <devrim@gunduz.org> - 4.0.0-1PGDG
- Update to 4.0.0 per changes described at:
  https://github.com/pgRouting/pgrouting/releases/tag/v4.0.0

* Mon May 5 2025 Devrim Gündüz <devrim@gunduz.org> - 3.8.0-1PGDG
- Update to 3.8.0 per changes described at:
  https://github.com/pgRouting/pgrouting/releases/tag/v3.8.0

* Tue Feb 25 2025 Devrim Gündüz <devrim@gunduz.org> - 3.7.3-2PGDG
- Add missing BR

* Tue Feb 11 2025 Devrim Gündüz <devrim@gunduz.org> - 3.7.3-1PGDG
- Update to 3.7.3 per changes described at:
  https://github.com/pgRouting/pgrouting/releases/tag/v3.7.3

* Mon Jan 20 2025 Devrim Gündüz <devrim@gunduz.org> - 3.7.2-1PGDG
- Update to 3.7.2 per changes described at:
  https://github.com/pgRouting/pgrouting/releases/tag/v3.7.2

* Tue Dec 24 2024 Devrim Gündüz <devrim@gunduz.org> - 3.7.1-1PGDG
- Update to 3.7.1 per changes described at:
  https://github.com/pgRouting/pgrouting/releases/tag/v3.7.1

* Fri Nov 15 2024 Devrim Gündüz <devrim@gunduz.org> - 3.7.0-1PGDG
- Update to 3.7.0 per changes described at:
  https://github.com/pgRouting/pgrouting/releases/tag/v3.7.0

* Sat Oct 19 2024 Devrim Gündüz <devrim@gunduz.org> - 3.6.3-1PGDG
- Update to 3.6.3 per changes described at:
  https://github.com/pgRouting/pgrouting/releases/tag/v3.6.3

* Mon Sep 23 2024 Devrim Gündüz <devrim@gunduz.org> - 3.6.2-2PGDG
- Fix bogus changelog date

* Tue Apr 9 2024 Devrim Gündüz <devrim@gunduz.org> - 3.6.2-1PGDG
- Update to 3.6.2

* Mon Dec 18 2023 Devrim Gündüz <devrim@gunduz.org> - 3.6.1-1PGDG
- Update to 3.6.1

* Fri Nov 24 2023 Devrim Gündüz <devrim@gunduz.org> - 3.6.0-1PGDG
- pgRouting 3.6.0

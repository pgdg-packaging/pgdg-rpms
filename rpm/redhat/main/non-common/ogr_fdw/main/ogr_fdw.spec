%global _build_id_links none
%global sname ogr_fdw

%{!?llvm:%global llvm 1}
%{!?runselftest:%global runselftest 0}

# Propagate %%llvm into the actual build: PGXS decides whether to invoke
# clang/llvm-config based on with_llvm from the installed postgresql*-devel's
# Makefile.global, not from this spec's %%llvm. Without passing with_llvm=no
# through to make, setting %%llvm 0 here only drops the llvm BuildRequires/
# subpackage/files, while the build still tries to run clang regardless.
%if %llvm
%global with_llvm_arg %{nil}
%else
%global with_llvm_arg with_llvm=no
%endif

%pgdg_set_gis_variables

%if 0%{?rhel} && 0%{?rhel} == 8
%global gdalfullversion %gdal38fullversion
%global gdalmajorversion %gdal38majorversion
%global gdalinstdir %gdal38instdir
%else
%global gdalfullversion %gdal313fullversion
%global gdalmajorversion %gdal313majorversion
%global gdalinstdir %gdal313instdir
%endif

Summary:	PostgreSQL foreign data wrapper for OGR
Name:		%{sname}_%{pgmajorversion}
Version:	1.1.9
Release:	9PGDG%{?dist}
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
License:	MIT
Source0:	https://github.com/pramsey/pgsql-ogr-fdw/archive/v%{version}.tar.gz
URL:		https://github.com/pramsey/pgsql-ogr-fdw
BuildRequires:	postgresql%{pgmajorversion}-devel gdal%{gdalmajorversion}-devel
BuildRequires:	pgdg-srpm-macros >= 1.0.54
Requires:	postgresql%{pgmajorversion}-server gdal%{gdalmajorversion}-libs
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

%description
This library contains a PostgreSQL extension, a Foreign Data Wrapper (FDW)
handler of PostgreSQL which provides easy way for interacting with OGR.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for ogr_fdw
Requires:	%{name}%{?_isa} = %{version}-%{release}
%if 0%{?suse_version} == 1500
BuildRequires:	llvm17-devel clang17-devel
Requires:	llvm17
%endif
%if 0%{?suse_version} == 1600
BuildRequires:	llvm19-devel clang19-devel
Requires:	llvm19
%endif
%if 0%{?suse_version} >= 1610
BuildRequires:	llvm21-devel clang21-devel
Requires:	llvm21
%endif
%if 0%{?amzn}
BuildRequires:	llvm-devel >= 15.0 clang-devel >= 15.0
Requires:	llvm >= 15.0
%endif
%if ( 0%{?fedora} || 0%{?rhel} >= 8 ) && !0%{?amzn}
BuildRequires:	llvm-devel >= 19.0 clang-devel >= 19.0
Requires:	llvm >= 19.0
%endif

%description llvmjit
This package provides JIT support for ogr_fdw
%endif

%prep
%setup -q -n pgsql-ogr-fdw-%{version}

%build
# Link ogr_fdw.so and ogr_fdw_info with an RPATH to our GDAL, instead of
# relying on its ld.so.conf.d file. GDAL_LIBS is used for both links:
PATH=%{pginstdir}/bin:%{gdalinstdir}/bin:$PATH %{__make} USE_PGXS=1 %{?_smp_mflags} %{with_llvm_arg} \
	GDAL_LIBS="$(%{gdalinstdir}/bin/gdal-config --libs) -Wl,-rpath,%{gdalinstdir}/lib"

%install
%{__rm} -rf %{buildroot}

%{__install} -d %{buildroot}%{pginstdir}/
%{__install} -d %{buildroot}%{pginstdir}/bin/
%{__install} -d %{buildroot}%{pginstdir}/share/extension
PATH=%{pginstdir}/bin:%{gdalinstdir}/bin:$PATH %{__make} USE_PGXS=1 %{?_smp_mflags} install DESTDIR=%{buildroot} %{with_llvm_arg} \
	GDAL_LIBS="$(%{gdalinstdir}/bin/gdal-config --libs) -Wl,-rpath,%{gdalinstdir}/lib"

# Install README file under PostgreSQL installation directory:
%{__install} -m 755 README.md %{buildroot}%{pginstdir}/share/extension/README-%{sname}.md
%{__rm} -f %{buildroot}%{_docdir}/pgsql/extension/README.md

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%check
%if %runselftest
# The tests connect to the server over TCP, on localhost and $PGPORT
%pgdg_check_init
pgdg_check_start main "listen_addresses = 'localhost'"
pgdg_installcheck %{with_llvm_arg}
%endif

%files
%defattr(644,root,root,755)
%doc %{pginstdir}/share/extension/README-%{sname}.md
%attr (755,root,root) %{pginstdir}/bin/ogr_fdw_info
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%files llvmjit
    %{pginstdir}/lib/bitcode/%{sname}*.bc
    %{pginstdir}/lib/bitcode/%{sname}/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.9-9PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.9-8PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.1.9-7PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Mon Oct 12 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.9-6PGDG
- Link ogr_fdw.so and ogr_fdw_info with an RPATH to GDAL, instead of
  relying on the ld.so.conf.d file of GDAL. Rebuild against GDAL built
  with GEOS 3.15. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/359

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.9-5PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.9-4PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Wed Aug 19 2026 Devrim Gündüz <devrim@gunduz.org> - 1.1.9-3PGDG
- Rebuild against GDAL 3.13

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.9-2PGDG
- Add Amazon Linux 2023 support.

* Thu Jul 9 2026 Devrim Gündüz <devrim@gunduz.org> 1.1.9-1PGDG
- Update to 1.1.9 per changes described at:
  https://github.com/pramsey/pgsql-ogr-fdw/releases/tag/v1.1.9

* Tue Jun 16 2026 Devrim Gündüz <devrim@gunduz.org> 1.1.8-1PGDG
- Update to 1.1.8 per changes described at:
  https://github.com/pramsey/pgsql-ogr-fdw/releases/tag/v1.1.8

* Mon Apr 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.7-6PGDG
- Update GDAL dependency for SLES 15.

* Mon Apr 13 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.7-5PGDG
- Update GDAL dependencies

* Sat Oct 25 2025 Devrim Gunduz <devrim@gunduz.org> - 1.1.7-4PGDG
- Fix SLES 16 support

* Mon Oct 6 2025 Devrim Gunduz <devrim@gunduz.org> - 1.1.7-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 1.1.7-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Sun Jun 1 2025 Devrim Gündüz <devrim@gunduz.org> 1.1.7-1PGDG
- Update to 1.1.7 per changes described at:
  https://github.com/pramsey/pgsql-ogr-fdw/releases/tag/v1.1.7

* Wed Mar 12 2025 Devrim Gündüz <devrim@gunduz.org> 1.1.6-1PGDG
- Update to 1.1.6 per changes described at:
  https://github.com/pramsey/pgsql-ogr-fdw/releases/tag/v1.1.6

* Mon Dec 30 2024 Devrim Gündüz <devrim@gunduz.org> - 1.1.5-4PGDG
- Rebuild against GDAL 3.10

* Fri Nov 22 2024 Devrim Gündüz <devrim@gunduz.org> - 1.1.5-4PGDG
- Use GDAL 3.8 on RHEL 8

* Sat Sep 21 2024 Devrim Gündüz <devrim@gunduz.org> - 1.1.5-3PGDG
- Rebuild against GDAL 3.9

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 1.1.5-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Mon Jul 1 2024 Devrim Gündüz <devrim@gunduz.org> 1.1.5-1PGDG
- Update to 1.1.5 per changes described at:
  https://github.com/pramsey/pgsql-ogr-fdw/releases/tag/v1.1.5

* Thu Feb 22 2024 Devrim Gündüz <devrim@gunduz.org> 1.1.4-3PGDG
- Rebuild against GDAL 3.8

* Thu Sep 14 2023 Devrim Gündüz <devrim@gunduz.org> 1.1.4-2PGDG
- Rebuild against GDAL 3.6
- Cleanup rpmlint warnings

* Wed Jul 19 2023 Devrim Gündüz <devrim@gunduz.org> 1.1.4-1
- Update to 1.1.4
- Add PGDG branding

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 1.1.3-5.1
- Rebuild against LLVM 15 on SLES 15

* Sat Apr 22 2023 Devrim Gündüz <devrim@gunduz.org> - 1.1.3-5
- Explicity specify GDAL versions, and use GDAL 3.6 on Fedora 38+

* Thu Mar 16 2023 John Harvey <john.harvey@crunchydata.com> - 1.1.3-4
- Add _build_id_links macro to stop mult. install conflicts

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 1.1.3-3
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Sat Oct 22 2022 Devrim Gündüz <devrim@gunduz.org> 1.1.3-2
- Oops, really build against GDAL 3.5.

* Wed Oct 19 2022 Devrim Gündüz <devrim@gunduz.org> 1.1.3-1
- Update to 1.1.3
- Simplify llvm part.

* Fri Sep 9 2022 Devrim Gündüz <devrim@gunduz.org> 1.1.2-2
- Rebuild against GDAL 3.5.X
- Update LLVM requirements for SLES 15

* Mon Aug 8 2022 Devrim Gündüz <devrim@gunduz.org> 1.1.2-1
- Update to 1.1.2

* Mon Sep 20 2021 Devrim Gündüz <devrim@gunduz.org> 1.1.1-1
- Update to 1.1.1

* Fri Feb 26 2021 Devrim Gündüz <devrim@gunduz.org> 1.1.0-2
- Rebuilt to fix some repo related issues

* Fri Feb 5 2021 Devrim Gündüz <devrim@gunduz.org> 1.1.0-1
- Update to 1.1.0
- Remove patches, and export PATH instead of them.
- Split llvmjit into its own subpackage.

* Tue Oct 27 2020 Devrim Gündüz <devrim@gunduz.org> 1.0.12-3
- Use underscore before PostgreSQL version number for consistency, per:
  https://www.postgresql.org/message-id/CAD%2BGXYMfbMnq3c-eYBRULC3nZ-W69uQ1ww8_0RQtJzoZZzp6ug%40mail.gmail.com

* Thu Aug 20 2020 Devrim Gündüz <devrim@gunduz.org> - 1.0.12-2
- Rebuild against GDAL 3.1.2

* Wed Aug 12 2020 Devrim Gündüz <devrim@gunduz.org> - 1.0.12-1
- Update to 1.0.12

* Mon Nov 4 2019 Devrim Gündüz <devrim@gunduz.org> - 1.0.9-1
- Update to 1.0.9

* Thu Sep 26 2019 Devrim Gündüz <devrim@gunduz.org> - 1.0.8-2.1
- Rebuild for PostgreSQL 12

* Thu Sep 26 2019 Devrim Gündüz <devrim@gunduz.org> - 1.0.8-2
- Use our gdal30 package

* Wed Aug 7 2019 Devrim Gündüz <devrim@gunduz.org> - 1.0.8-1
- Update to 1.0.8
- Use our gdal23 packages

* Tue Oct 16 2018 Devrim Gündüz <devrim@gunduz.org> - 1.0.7-1
- Update to 1.0.7
- Install bitcode files.

* Mon Oct 15 2018 Devrim Gündüz <devrim@gunduz.org> - 1.0.5-1.1
- Rebuild against PostgreSQL 11.0

* Sun Jul 1 2018 Devrim Gündüz <devrim@gunduz.org> 1.0.5-1
- Update to 1.0.5

* Sat Oct 14 2017 Devrim Gündüz <devrim@gunduz.org> 1.0.4-1
- Update to 1.0.4

* Sat Aug 13 2016 Devrim Gündüz <devrim@gunduz.org> 1.0.2-1
- Update to 1.0.2

* Wed Jan 06 2016 Devrim Gündüz <devrim@gunduz.org> 1.0.1-1
- Update to 1.0.1

* Mon Sep 21 2015 - Devrim Gündüz <devrim@gunduz.org> 1.0-1
- Initial RPM packaging for PostgreSQL RPM Repository

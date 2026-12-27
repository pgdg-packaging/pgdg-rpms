%global sname pointcloud
%global pointcloudmajorversion 1.2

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

Summary:	A PostgreSQL extension for storing point cloud (LIDAR) data
Name:		%{sname}_%{pgmajorversion}
Version:	%{pointcloudmajorversion}.5
Release:	13PGDG%{?dist}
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
URL:		https://github.com/pgpointcloud/%{sname}
Source0:	https://github.com/pgpointcloud/%{sname}/archive/v%{version}.tar.gz
Patch0:		%{sname}-zlib-ng-memsize-tests.patch
# Fix build against PostgreSQL 19, from upstream PR #383 (merged after 1.2.5):
Patch1:		%{sname}-pg19.patch
License:	BSD
BuildRequires:	postgresql%{pgmajorversion}-devel libxml2-devel
BuildRequires:	automake autoconf
Requires:	postgresql%{pgmajorversion}-server postgis3_%{pgmajorversion}
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
# The C unit tests; only needed to run the tests:
%if 0%{?suse_version} >= 1500
BuildRequires:	cunit-devel
%else
BuildRequires:	CUnit-devel
%endif
%endif

%description
LIDAR point cloud are becoming more and more available. Devices are easy to
get, not too expensive, and provide very accurate 3D points. pgPointCLoud is
an open source PostgreSQL extension for storing point cloud data and use it
with PostGIS. It is very easy to use, robust and efficient.

By storing LIDAR points in a PostgreSQL database, pgPointcloud eases many
problems and allows a good integration with other geo-spatial data (vector,
raster) into one common framework : PostGIS.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pointcloud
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
This package provides JIT support for pointcloud
%endif

%prep
%setup -q -n %{sname}-%{version}
%patch -P0 -p1
%patch -P1 -p1

%build
autoupdate
autoconf
%configure --with-pgconfig=%{pginstdir}/bin/pg_config

PATH=%{pginstdir}/bin:$PATH %{__make} USE_PGXS=1 %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH %{__make} USE_PGXS=1 %{?_smp_mflags} %{with_llvm_arg} DESTDIR=%{buildroot} install

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%check
%if %runselftest
# The regression tests are in pgsql/
%pgdg_check_init
pgdg_check_start main
cd pgsql
pgdg_installcheck %{with_llvm_arg}
%endif

%files
%defattr(-,root,root)
%{pginstdir}/lib/%{sname}-%{pointcloudmajorversion}*.so
%{pginstdir}/share/extension/%{sname}-*.sql
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}_postgis-*.sql
%{pginstdir}/share/extension/%{sname}_postgis.control

%if %llvm
%files llvmjit
   %{pginstdir}/lib/bitcode/%{sname}*.bc
   %{pginstdir}/lib/bitcode/%{sname}-%{pointcloudmajorversion}/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.2.5-13PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.2.5-12PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Wed Dec 2 2026 Devrim Gunduz <devrim@gunduz.org> - 1.2.5-11PGDG
- Add PostgreSQL 19 support, by adding the upstream patch from
  https://github.com/pgpointcloud/pointcloud/pull/383

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.2.5-10PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Wed Oct 21 2026 Devrim Gunduz <devrim@gunduz.org> - 1.2.5-9PGDG
- Do not Require CUnit-devel at runtime; it is only needed to run the
  tests, so BuildRequire it with runselftest instead. On RHEL it comes from
  CRB. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - 1.2.5-8PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.
- Add a patch to fix regression tests against zlib-ng.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.2.5-7PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.2.5-5PGDG
- Add Amazon Linux 2023 support.

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 1.2.5-4PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Thu Jan 9 2025 Devrim Gündüz <devrim@gunduz.org> - 1.2.5-3PGDG
- Update LLVM dependencies and add missing BR

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 1.2.5-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Fri May 10 2024 Devrim Gunduz <devrim@gunduz.org> - 1.2.5-1PGDG
- Initial packaging for the PostgreSQL RPM repository:
  https://github.com/pgpointcloud/pointcloud/blob/v1.2.5/NEWS


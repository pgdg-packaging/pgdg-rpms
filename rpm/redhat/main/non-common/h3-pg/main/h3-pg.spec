%global _vpath_builddir .
%global sname	h3-pg

%{!?runselftest:%global runselftest 0}

%{!?llvm:%global llvm 1}

Summary:	Uber's H3 Hexagonal Hierarchical Geospatial Indexing System in PostgreSQL
Name:		%{sname}_%{pgmajorversion}
Version:	4.5.0
Release:	7PGDG%{dist}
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
License:	Apache
URL:		https://github.com/postgis/%{sname}
Source0:	https://github.com/postgis/%{sname}/archive/refs/tags/v%{version}.tar.gz
Patch0:		%{sname}-useosh3.patch
BuildRequires:	cmake >= 3.20 h3-devel >= 4.5.0-2
BuildRequires:	postgresql%{pgmajorversion}-devel

Requires:	postgresql%{pgmajorversion} h3 >= 4.5.0-2
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

%description
This library provides PostgreSQL bindings for the H3 Core Library.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for h3-pg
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
This package provides JIT support for h3-pg
%endif

%prep
%setup -q -n %{sname}-%{version}
%patch -P 0 -p0

%build
%{__install} -d build
pushd build
# h3-pg cannot find the header file on Fedora, so export CFLAGS:
%if 0%{?fedora}
CFLAGS="$CFLAGS -I%{_includedir}/h3"; export CFLAGS
%endif
%if 0%{?suse_version} >= 1500
cmake -DCMAKE_BUILD_TYPE=Release .. \
%else
%cmake .. -DCMAKE_BUILD_TYPE=Release .. \
%endif
	-DPostgreSQL_CONFIG=%{pginstdir}/bin/pg_config
%cmake_build
popd

%install
%{__rm} -rf %{buildroot}
# SUSE's %%cmake_install already runs make in the build directory (-C build)
%if 0%{?suse_version} >= 1500
%cmake_install
%else
pushd build
%cmake_install
popd
%endif

%check
%if %runselftest
%pgdg_check_init
# h3-pg runs its tests with ctest, in a temporary instance of its own. Build
# them against the copy of the PostgreSQL installation, which has this
# package's files, so that they also work before PostgreSQL 18, which has no
# extension_control_path. Like upstream's installcheck, skip the h3_postgis
# tests, which need PostGIS.
%if 0%{?fedora}
CFLAGS="$CFLAGS -I%{_includedir}/h3"; export CFLAGS
%endif
cmake -S . -B build-check -DCMAKE_BUILD_TYPE=Release \
	-DPostgreSQL_CONFIG=$PGDG_CHECK_BINDIR/pg_config
cmake --build build-check %{?_smp_mflags}
ctest --test-dir build-check --output-on-failure --exclude-regex '^h3_postgis_regress$'
%endif

%post	-p /sbin/ldconfig
%postun	-p /sbin/ldconfig

%files
%defattr(644,root,root,755)
%license LICENSE
%doc README.md
%{pginstdir}/lib/h3.so
%{pginstdir}/lib/h3_postgis.so
%{pginstdir}/share/extension/h3*.sql
%{pginstdir}/share/extension/h3.control
%{pginstdir}/share/extension/h3_postgis.control

%if %llvm
%files llvmjit
    %{pginstdir}/lib/bitcode/h3*.bc
    %{pginstdir}/lib/bitcode/h3/src/*.bc
    %{pginstdir}/lib/bitcode/h3/src/binding/*.bc
    %{pginstdir}/lib/bitcode/h3_postgis/src/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 4.5.0-7PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 4.5.0-6PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Tue Nov 10 2026 Devrim Gündüz <devrim@gunduz.org> - 4.5.0-5PGDG
- Fix %%install on SLES: SUSE's %%cmake_install already runs make with
  -C build, so do not cd into the build directory first. Rebuilt on SLES
  only.

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 4.5.0-4PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - 4.5.0-3PGDG
- Add %%check, running the regression tests with ctest against the copy
  of the PostgreSQL installation from the %%check helpers of
  pgdg-srpm-macros 2.0.0. It is disabled by default; enable it with
  --define 'runselftest 1'.

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 4.5.0-2PGDG
- Add Amazon Linux 2023 support.

* Sun Jun 7 2026 Devrim Gündüz <devrim@gunduz.org> - 4.5.0-1PGDG
- Update to 4.5.0 per changes described at:
  https://github.com/postgis/h3-pg/releases/tag/v4.5.0
- Add llvmjit subpackage

* Thu Mar 19 2026 Devrim Gündüz <devrim@gunduz.org> - 4.2.3-4PGDG
- Fix builds against CMake 4

* Wed Feb 25 2026 Devrim Gündüz <devrim@gunduz.org> - 4.2.3-3PGDG
- Switch to using %%cmake macro instead of %%cmake3. This fixes
  Fedora 44 build and also works on other RHEL/Fedora distros.

* Mon Jan 19 2026 Devrim Gündüz <devrim@gunduz.org> - 4.2.3-2PGDG
- Use new URL

* Tue Jun 24 2025 Devrim Gündüz <devrim@gunduz.org> - 4.2.3-1PGDG
- Update to 4.2.3 per changes described at:
  https://github.com/zachasme/h3-pg/releases/tag/v4.2.3

* Tue Feb 11 2025 Devrim Gündüz <devrim@gunduz.org> - 4.2.2-1PGDG
- Update to 4.2.2 per changes described at:
  https://github.com/zachasme/h3-pg/releases/tag/v4.2.2

* Wed Feb 5 2025 Devrim Gündüz <devrim@gunduz.org> - 4.2.1-1PGDG
- Update to 4.2.1 per changes described at:
  https://github.com/zachasme/h3-pg/releases/tag/v4.2.1

* Mon Jan 20 2025 Devrim Gündüz <devrim@gunduz.org> - 4.2.0-1PGDG
- Update to 4.2.0 per changes described at:
  https://github.com/zachasme/h3-pg/releases/tag/v4.2.0

* Wed Nov 6 2024 Devrim Gündüz <devrim@gunduz.org> - 4.1.4-1PGDG
- Update to 4.1.4 per changes described at:
  https://github.com/zachasme/h3-pg/releases/tag/v4.1.4

* Thu Sep 19 2024 Devrim Gündüz <devrim@gunduz.org> - 4.1.3-3PGDG
- Fix builds on Fedora

* Thu May 23 2024 Devrim Gündüz <devrim@gunduz.org> - 4.1.3-2PGDG
- Fix changelog date.

* Sun Nov 5 2023 Devrim Gündüz <devrim@gunduz.org> - 4.1.3-1PGDG
- Initial packaging of h3-pg.

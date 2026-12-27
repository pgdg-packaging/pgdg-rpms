%global sname pg_textsearch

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

Summary:	Modern ranked text search for Postgres
Name:		%{sname}_%{pgmajorversion}
Version:	1.7.0
Release:	3PGDG%{?dist}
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
URL:		https://github.com/timescale/%{sname}
Source0:	https://github.com/timescale/%{sname}/archive/refs/tags/v%{version}.tar.gz
License:	PostgreSQL
BuildRequires:	postgresql%{pgmajorversion}-devel
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

%description
* Simple syntax: ORDER BY content <@> 'search terms'
* BM25 ranking with configurable parameters (k1, b)
* Works with Postgres text search configurations (english, french, german, etc.)
* Expression indexes for JSONB fields, multi-column search, and text transformations
* Partial indexes for scoped search and multilingual tables
* Fast top-k queries via Block-Max WAND optimization
* Parallel index builds for large tables
* Supports partitioned tables
* Best in class performance and scalability
* Display formatted contents of a PostgreSQL heap/index/control file.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pg_textsearch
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
This package provides JIT support for pg_textsearch
%endif

%prep
%setup -q -n %{sname}-%{version}

%build
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}

USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} DESTDIR=%{buildroot} install

%check
%if %runselftest
# The tests need pg_textsearch in shared_preload_libraries, and a UTF8
# database: without a locale the cluster would be SQL_ASCII.
export LC_ALL=C.UTF-8
%pgdg_check_init
pgdg_check_start main "shared_preload_libraries = 'pg_textsearch'"
%if 0%{?rhel} && 0%{?rhel} <= 8
# Two tests of the benchmark scripts need bash 5.1 or later ("wait -p") and
# Python 3.7 or later, so skip them. They do not test the extension.
pgdg_installcheck %{with_llvm_arg} -o test-mixed-update-query-benchmark \
	-o test-build-memory-benchmark
%else
pgdg_installcheck %{with_llvm_arg}
%endif
%endif

%files
%defattr(-,root,root)
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%files llvmjit
    %{pginstdir}/lib/bitcode/%{sname}.index.bc
    %{pginstdir}/lib/bitcode/%{sname}/src/*.bc
    %{pginstdir}/lib/bitcode/%{sname}/src/*/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.0-3PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.0-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Thu Dec 24 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.0-1PGDG
- Update to 1.7.0 per changes described at:
  https://github.com/timescale/pg_textsearch/releases/tag/v1.7.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/974

* Sun Dec 6 2026 Devrim Gunduz <devrim@gunduz.org> - 1.6.1-1PGDG
- Update to 1.6.1 per changes described at:
  https://github.com/timescale/pg_textsearch/releases/tag/v1.6.1
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/827

* Mon Nov 23 2026 Devrim Gündüz <devrim@gunduz.org> - 1.6.0-1PGDG
- Update to 1.6.0 per changes described at:
  https://github.com/timescale/pg_textsearch/releases/tag/v1.6.0
- Remove the limits.h patch, now upstream.

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.5.1-2PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Fri Oct 2 2026 Devrim Gunduz <devrim@gunduz.org> - 1.5.1-1PGDG
- Update to 1.5.1 per changes described at:
  https://github.com/timescale/pg_textsearch/releases/tag/v1.5.1

* Thu Oct 1 2026 Devrim Gunduz <devrim@gunduz.org> - 1.5.0-1PGDG
- Update to 1.5.0 per changes described at:
  https://github.com/timescale/pg_textsearch/releases/tag/v1.5.0
- Add a patch to include limits.h for INT_MAX, to fix the build against
  PostgreSQL 19.

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - 1.4.0-3PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.4.0-2PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Tue Aug 18 2026 Devrim Gunduz <devrim@gunduz.org> - 1.4.0-1PGDG
- Update to 1.4.0 per changes described at:
  https://github.com/timescale/pg_textsearch/releases/tag/v1.4.0

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.3.1-2PGDG
- Add Amazon Linux 2023 support.

* Thu Jul 23 2026 Devrim Gündüz <devrim@gunduz.org> - 1.3.1-1PGDG
- Initial packaging for the PostgreSQL RPM Repository

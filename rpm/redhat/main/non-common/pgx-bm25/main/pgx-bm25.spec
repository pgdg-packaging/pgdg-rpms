%global sname	pgx-bm25
%global extname	bm25_native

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

Summary:	Native BM25 ranked full-text index access method for PostgreSQL
Name:		%{sname}_%{pgmajorversion}
Version:	1.1.0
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
License:	PostgreSQL
URL:		https://github.com/pgexperts/%{sname}
Source0:	https://github.com/pgexperts/%{sname}/archive/refs/tags/v%{version}.tar.gz
BuildRequires:	postgresql%{pgmajorversion}-devel
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

%description
pgx-bm25 provides the bm25_native extension: a native BM25 ranked full-text
index access method for PostgreSQL, with phrase search, snippets, wildcard and
boolean queries, field weights (BM25F) and Block-Max WAND top-k queries.

It needs PostgreSQL 17 or later. Create it in a database with:

  CREATE EXTENSION bm25_native;

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for %{sname}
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
This package provides JIT support for %{sname}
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
# Only the SQL regression tests: the TAP tests (crash and replica suites)
# need more of the PostgreSQL test framework than is installed.
# Some tests need a UTF-8 database, but the build environment may run with
# LANG=C (EL), which would make the test cluster SQL_ASCII.
export LC_ALL=C.UTF-8
%pgdg_check_init
pgdg_check_start main
pgdg_installcheck %{with_llvm_arg} TAP_TESTS=
%endif

%files
%defattr(-,root,root)
%license LICENSE
%doc README.md ARCHITECTURE.md ROADMAP.md THEORY.md
%{pginstdir}/lib/%{extname}.so
%{pginstdir}/share/extension/%{extname}*.sql
%{pginstdir}/share/extension/%{extname}.control

%if %llvm
%files llvmjit
    %{pginstdir}/lib/bitcode/%{extname}.index.bc
    %{pginstdir}/lib/bitcode/%{extname}/src/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.0-3PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.0-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Wed Dec 23 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.0-1PGDG
- Update to 1.1.0 per changes described at:
  https://github.com/pgexperts/pgx-bm25/releases/tag/v1.1.0
  All bm25_native indexes must be rebuilt with REINDEX after upgrading.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/965

* Tue Nov 17 2026 Devrim Gunduz <devrim@gunduz.org> - 1.0.1-1PGDG
- Update to 1.0.1 per changes described at:
  https://github.com/pgexperts/pgx-bm25/releases/tag/v1.0.1
- %%check: Set LC_ALL=C.UTF-8, so that the test cluster is UTF-8 on EL,
  where the build environment runs with LANG=C. Five tests failed there
  with a SQL_ASCII database.

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.0.0-2PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Wed Oct 07 2026 Devrim Gunduz <devrim@gunduz.org> - 1.0.0-1PGDG
- Initial packaging for the PostgreSQL RPM Repository:
  https://github.com/pgexperts/pgx-bm25/releases/tag/v1.0.0

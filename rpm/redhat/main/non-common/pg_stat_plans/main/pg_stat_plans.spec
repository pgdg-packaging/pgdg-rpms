%global sname pg_stat_plans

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

Summary:	Track per-plan call counts, execution times and EXPLAIN texts in Postgres
Name:		%{sname}_%{pgmajorversion}
Version:	2.1.1
Release:	7PGDG%{?dist}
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
URL:		https://github.com/pganalyze/%{sname}
Source0:	https://github.com/pganalyze/%{sname}/archive/refs/tags/v%{version}.tar.gz
# Not in upstream yet: no "unrecognized node type" warnings for row marks
# and (on PostgreSQL 16 and 17) for partition pruning. Per
# https://github.com/pganalyze/pg_stat_plans/issues/38
Patch0:		%{sname}-%{version}-rowmarks.patch

%if 0%{?suse_version} >= 1500
BuildRequires:	libopenssl-3-devel
%endif
%if 0%{?fedora} >= 43 || 0%{?rhel} >= 9 || 0%{?amzn}
BuildRequires:	openssl-devel
%endif
%if 0%{?fedora} && 0%{?fedora} <= 44 && !0%{?amzn}
BuildRequires:	openssl-devel-engine
%endif
BuildRequires:	krb5-devel
BuildRequires:	postgresql%{pgmajorversion}-devel
Requires:	postgresql%{pgmajorversion}-server
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

%description
pg_stat_plans is designed for low overhead tracking of aggregate plan
statistics in Postgres, by relying on hashing the plan tree with a plan ID
calculation. It aims to help identify plan regressions, and get an example
plan for each Postgres query run, slow and fast. Additionally, it allows
showing the plan for a currently running query.

Plan texts are stored in shared memory for efficiency reasons (instead of a
local file), with support for zstd compression to compress large plan texts.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pg_stat_plans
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
This packages provides JIT support for pg_stat_plans
%endif

%prep
%setup -q -n %{sname}-%{version}
%patch -P 0 -p1

%build
PATH=%{pginstdir}/bin:$PATH %{__make} USE_PGXS=1 %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}

PATH=%{pginstdir}/bin:$PATH %{__make} USE_PGXS=1 %{?_smp_mflags} %{with_llvm_arg} install DESTDIR=%{buildroot}

# Install README
%{__install} -d %{buildroot}%{pginstdir}/doc/extension/
%{__install} README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%check
%if %runselftest
# The tests need pg_stat_plans in shared_preload_libraries, and on
# PostgreSQL 19+ also pg_plan_advice, for the plan_advice test
%pgdg_check_init
%if %{pgmajorversion} >= 19
pgdg_check_start main "shared_preload_libraries = 'pg_stat_plans,pg_plan_advice'"
%else
pgdg_check_start main "shared_preload_libraries = 'pg_stat_plans'"
%endif
pgdg_installcheck %{with_llvm_arg}
%endif

%files
%defattr(644,root,root,755)
%license LICENSE
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}--*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%files llvmjit
 %{pginstdir}/lib/bitcode/%{sname}*.bc
 %{pginstdir}/lib/bitcode/%{sname}/*.bc
  %if %{pgmajorversion} <= 17
     %{pginstdir}/lib/bitcode/%{sname}/compat_16_17/*.bc
  %endif
%endif

%changelog
* Fri Jan 1 2027 Devrim Gunduz <devrim@gunduz.org> - 2.1.1-7PGDG
- Add a patch to fix "unrecognized node type" warnings, which flooded the
  log on servers that run SELECT ... FOR UPDATE, UPDATE ... FROM,
  DELETE ... USING or MERGE. Per
  https://github.com/pganalyze/pg_stat_plans/issues/38
- Preload pg_plan_advice in %%check on PostgreSQL 19+, as the plan_advice
  test needs it.

* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 2.1.1-6PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.1.1-5PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Tue Nov 10 2026 Devrim Gündüz <devrim@gunduz.org> - 2.1.1-4PGDG
- Fix OpenSSL dependency on SLES and AL2023

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 2.1.1-3PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Tue Sep 29 2026 - Devrim Gündüz <devrim@gunduz.org> - 2.1.1-2PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Thu Sep 24 2026 - Devrim Gündüz <devrim@gunduz.org> - 2.1.1-1PGDG
- Update to 2.1.1 per changes described at:
  https://github.com/pganalyze/pg_stat_plans/releases/tag/v2.1.1

* Thu Sep 10 2026 Devrim Gündüz <devrim@gunduz.org> - 2.1.0-4PGDG
- Add missing BR

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 2.1.0-3PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 2.1.0-2PGDG
- Add Amazon Linux 2023 support.

* Sun Jun 7 2026 - Devrim Gündüz <devrim@gunduz.org> - 2.1.0-1PGDG
- Initial RPM packaging for PostgreSQL RPM Repository

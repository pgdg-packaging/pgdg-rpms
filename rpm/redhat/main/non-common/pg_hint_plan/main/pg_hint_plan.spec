%global sname	pg_hint_plan

%if %{pgmajorversion} == 19
%global pghintplanversion 1.9.0
%global git_tag	1_9_0
%endif
%if %{pgmajorversion} == 18
%global pghintplanversion 1.8.1
%global git_tag	1_8_1
%endif
%if %{pgmajorversion} == 17
%global pghintplanversion 1.7.2
%global git_tag	1_7_2
%endif
%if %{pgmajorversion} == 16
%global pghintplanversion 1.6.3
%global git_tag	1_6_3
%endif
%if %{pgmajorversion} == 15
%global pghintplanversion 1.5.4
%global git_tag	1_5_4
%endif
%if %{pgmajorversion} == 14
%global pghintplanversion 1.4.5
%global git_tag	1_4_5
%endif
%if %{pgmajorversion} == 13
%global pghintplanversion 1.3.11
%global git_tag	1_3_11
%endif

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


Summary:	Tweak PostgreSQL execution plans using so-called "hints" in SQL comments
Name:		%{sname}_%{pgmajorversion}
Version:	%{pghintplanversion}
Release:	4PGDG%{?dist}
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
License:	BSD
Source0:	https://github.com/ossc-db/pg_hint_plan/archive/refs/tags/REL%{pgmajorversion}_%{git_tag}.tar.gz
# Upstream fix for a backend crash with deeply-nested Leading hints. Upstream
# backpatched it through PostgreSQL 15. Remove at the next upstream releases.
%if %{pgmajorversion} >= 18
Patch0:		%{sname}-pg18-leading-stack-depth.patch
%endif
%if %{pgmajorversion} >= 15 && %{pgmajorversion} <= 17
Patch0:		%{sname}-pg15-leading-stack-depth.patch
%endif
# Upstream fixes for join hint regressions in 1.9.0 (PostgreSQL 19 only).
# Patch2 needs Patch1. Remove at the next upstream release.
%if %{pgmajorversion} == 19
Patch1:		%{sname}-pg19-join-hints-enable-gucs.patch
Patch2:		%{sname}-pg19-memoize-hint.patch
%endif
URL:		https://github.com/ossc-db/%{sname}/
BuildRequires:	postgresql%{pgmajorversion}-devel flex
Requires:	postgresql%{pgmajorversion}-server
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
# The tests use btree_gist and btree_gin from contrib
BuildRequires:	postgresql%{pgmajorversion}-contrib
%endif

%description
pg_hint_plan makes it possible to tweak PostgreSQL execution plans using
so-called "hints" in SQL comments, like /*+ SeqScan(a) */.

PostgreSQL uses a cost-based optimizer, which utilizes data statistics,
not static rules. The planner (optimizer) esitimates costs of each possible
execution plans for a SQL statement then the execution plan with the lowest
cost finally be executed. The planner does its best to select the best best
execution plan, but is not always perfect, since it doesn't count some
properties of the data, for example, correlation between columns.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pg_hint_plan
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
This package provides JIT support for pg_hint_plan
%endif

%prep
%setup -q -n %{sname}-REL%{pgmajorversion}_%{git_tag}
%if %{pgmajorversion} >= 15
%patch -P 0 -p1
%endif
%if %{pgmajorversion} == 19
%patch -P 1 -p1
%patch -P 2 -p1
%endif

%build
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} DESTDIR=%{buildroot} install
%if %{pgmajorversion} >= 14
# Install README and howto file under PostgreSQL installation directory:
%{__install} -d %{buildroot}%{pginstdir}/doc/extension
%{__install} -m 644 README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md
%{__rm} -f %{buildroot}%{pginstdir}/doc/extension/README.md
%endif

%check
%if %runselftest
%pgdg_check_init
# The tests run egrep, and newer GNU grep prints an obsolescence warning to
# the test output, so use a wrapper.
mkdir -p $PGDG_CHECK_DIR/bin
printf '#!/bin/sh\nexec grep -E "$@"\n' > $PGDG_CHECK_DIR/bin/egrep
chmod +x $PGDG_CHECK_DIR/bin/egrep
export PATH=$PGDG_CHECK_DIR/bin:$PATH
# Up to PostgreSQL 16, the tests need pg_stat_statements in
# shared_preload_libraries. Preloading it changes the output of the later
# versions.
%if %{pgmajorversion} <= 16
pgdg_check_start main "shared_preload_libraries = 'pg_stat_statements'"
%else
pgdg_check_start main
%endif
pgdg_installcheck %{with_llvm_arg}
%endif

%files
%defattr(-,root,root,-)
%if %{pgmajorversion} >= 14
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%endif
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%files llvmjit
   %{pginstdir}/lib/bitcode/%{sname}*.bc
   %{pginstdir}/lib/bitcode/%{sname}/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - %{pghintplanversion}-4PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - %{pghintplanversion}-3PGDG
- Add upstream patches to guard against a stack overflow (backend crash)
  from deeply-nested Leading hints, for PostgreSQL 15 and above:
  https://github.com/ossc-db/pg_hint_plan/commit/5b6abb5d11255320c3c0be221969826d4e78b664
  https://github.com/ossc-db/pg_hint_plan/commit/bab5ea41247b16b467144f981399f958e775aa33
  https://github.com/ossc-db/pg_hint_plan/commit/ebb5540bcc1825fd51d6c88d02e04839d19ba271
- Add upstream patches to fix join hints overriding enable_material and
  enable_memoize, and the Memoize hint forcing a memoized nested loop, for
  PostgreSQL 19:
  https://github.com/ossc-db/pg_hint_plan/commit/77dae53a1d74d190e0f40521cb816654705e8e76
  https://github.com/ossc-db/pg_hint_plan/commit/b31488d4a08cb8fc57ceb5ef5afb87f73ea14fdd

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.8.1-2PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Thu Oct 15 2026 Devrim Gunduz <devrim@gunduz.org> - %{pghintplanversion}-1PGDG
- Add PostgreSQL 19 support (1.9.0), per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL19_1_9_0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/385
- Update to 1.8.1 for PostgreSQL 18 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL18_1_8_1
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/386
- Update to 1.7.2 for PostgreSQL 17 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL17_1_7_2
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/387
- Update to 1.6.3 for PostgreSQL 16 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL16_1_6_3
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/388
- Update to 1.5.4 for PostgreSQL 15 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL15_1_5_4
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/389
- Update to 1.4.5 for PostgreSQL 14 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL14_1_4_5
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/390

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - %{pghintplanversion}-8PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - %{pghintplanversion}-7PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - %{pghintplanversion}-6PGDG
- Add Amazon Linux 2023 support.

* Wed Mar 11 2026 John K. Harvey <john.harvey@snowflake.com> - %{pghintplanversion}-5PGDG
- Adjust license type to match source code

* Thu Oct 30 2025 Devrim Gunduz <devrim@gunduz.org> - %{pghintplanversion}-4PGDG
- Rebuild because of a package signing issue on Fedora 43

* Tue Oct 7 2025 Devrim Gündüz <devrim@gunduz.org> - %{pghintplanversion}-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - %{pghintplanversion}-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Mon Aug 18 2025 Devrim Gündüz <devrim@gunduz.org> - %{pghintplanversion}-1PGDG
- Update to 1.8.0 for PostgreSQL 18 per changes described at.:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL18_1_8_0
- Update to 1.7.1 for PostgreSQL 17 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL17_1_7_1
- Update to 1.6.2 for PostgreSQL 16 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL16_1_6_2
- Update to 1.5.3 for PostgreSQL 15 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL15_1_5_3
- Update to 1.4.4 for PostgreSQL 14 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL14_1_4_4
- Update to 1.3.11 for PostgreSQL 13 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL13_1_3_11

* Tue Feb 25 2025 Devrim Gündüz <devrim@gunduz.org> - %{pghintplanversion}-3PGDG
- Add missing BR

* Fri Feb 21 2025 Devrim Gündüz <devrim@gunduz.org> - %{pghintplanversion}-2PGDG
- Update LLVM dependencies
- Remove redundant BR and Requires

* Thu Aug 29 2024 Devrim Gündüz <devrim@gunduz.org> - %{pghintplanversion}-1PGDG
- Update to 1.7.0 for PostgreSQL 17 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL17_1_7_0
- Update to 1.6.1 for PostgreSQL 16 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL16_1_6_1
- Update to 1.5.2 for PostgreSQL 15 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL15_1_5_2
- Update to 1.4.3 for PostgreSQL 14 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL14_1_4_3
- Update to 1.3.10 for PostgreSQL 13 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL13_1_3_10
- Update to 1.3.10 for PostgreSQL 12 per changes described at:
  https://github.com/ossc-db/pg_hint_plan/releases/tag/REL12_1_3_10

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - %{pghintplanversion}-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Tue Sep 12 2023 Devrim Gunduz <devrim@gunduz.org> - %{pghintplanversion}-1PGDG
- Initial packaging for the PostgreSQL RPM Repository

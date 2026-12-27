%global sname pg_stat_monitor

%{!?llvm:%global llvm 1}
%{!?runselftest:%global runselftest 0}
# The TAP tests need Text::Trim, which is not available on RHEL (nor in EPEL),
# so the tests cannot run there:
%if 0%{?rhel}
%global runselftest 0
%endif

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

Summary:	PostgreSQL Query Performance Monitoring Tool
Name:		%{sname}_%{pgmajorversion}
Version:	2.4.1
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
URL:		https://github.com/percona/%{sname}
Source0:	https://github.com/percona/%{sname}/archive/refs/tags/%{version}.tar.gz
%if 0%{?suse_version} >= 1500
BuildRequires:	libopenssl-3-devel
%endif
%if 0%{?fedora} >= 43 || 0%{?rhel} >= 8 || 0%{?amzn}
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
# The TAP tests use pg_stat_statements and pgbench
BuildRequires:	postgresql%{pgmajorversion}-contrib
# prove and the Perl modules that the TAP tests use
BuildRequires:	perl(Test::Harness) perl(IPC::Run) perl(Text::Trim)
BuildRequires:	perl(Test::More) perl(lib) perl(File::Basename) perl(File::Compare)
%endif

Obsoletes:	%{sname}%{pgmajorversion} < 2.1.3-2

%description
The pg_stat_monitor is a Query Performance Monitoring tool for PostgreSQL.
It attempts to provide a more holistic picture by providing much-needed query
performance insights in a single view.

pg_stat_monitor provides improved insights that allow database users to
understand query origins, execution, planning statistics and details, query
information, and metadata. This significantly improves observability, enabling
users to debug and tune query performance. pg_stat_monitor is developed on the
basis of pg_stat_statements as its more advanced replacement.

While pg_stat_statements provides ever-increasing metrics, pg_stat_monitor
aggregates the collected data, saving user efforts for doing it themselves.
pg_stat_monitor stores statistics in configurable time-based units – buckets.
This allows focusing on statistics generated for shorter time periods and
makes query timing information such as max/min/mean time more accurate.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pg_stat_monitor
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
This packages provides JIT support for pg_stat_monitor
%endif

%prep
%setup -q -n %{sname}-%{version}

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
# The tests need pg_stat_monitor in shared_preload_libraries
%pgdg_check_init
# This test depends on timing: it expects three pg_sleep(3) calls to fall
# into three different 3-second buckets, and fails randomly.
%{__rm} -f t/029_bucket_done.pl
pgdg_check_start main "shared_preload_libraries = 'pg_stat_monitor'" \
	"max_prepared_transactions = 5"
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
 %{pginstdir}/lib/bitcode/%{sname}/src/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 2.4.1-3PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.4.1-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Tue Nov 17 2026 Devrim Gündüz <devrim@gunduz.org> - 2.4.1-1PGDG
- Update to 2.4.1 per changes described at:
  https://github.com/percona/pg_stat_monitor/releases/tag/2.4.1
- Remove the PostgreSQL 19 patch, now in upstream.
- Add the openssl-devel BuildRequires back on RHEL 8.

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 2.4.0-4PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).
- Fix OpenSSL dependency for SLES

* Tue Sep 29 2026 Devrim Gündüz <devrim@gunduz.org> - 2.4.0-3PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'. The tests cannot run on RHEL, where
  Text::Trim is not available.
- Add a patch from upstream to fix builds against PostgreSQL 19 beta 4.

* Thu Sep 10 2026 Devrim Gündüz <devrim@gunduz.org> - 2.4.0-2PGDG
- Add missing BR

* Sat Sep 5 2026 - Devrim Gündüz <devrim@gunduz.org> - 2.4.0-1PGDG
- Update to 2.4.0 per changes described at:
  https://github.com/percona/pg_stat_monitor/releases/tag/2.4.0

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 2.3.2-3PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 2.3.2-2PGDG
- Add Amazon Linux 2023 support.

* Wed Feb 18 2026 - Devrim Gündüz <devrim@gunduz.org> - 2.3.2-1PGDG
- Update to 2.3.2 per changes described at:
  https://github.com/percona/pg_stat_monitor/releases/tag/2.3.2

* Tue Dec 2 2025 - Devrim Gündüz <devrim@gunduz.org> - 2.3.1-1PGDG
- Update to 2.3.1 per changes described at:
  https://github.com/percona/pg_stat_monitor/releases/tag/2.3.1

* Mon Nov 10 2025 - Devrim Gündüz <devrim@gunduz.org> - 2.3.0-1PGDG
- Update to 2.3.0

* Sat Nov 8 2025 Devrim Gündüz <devrim@gunduz.org> - 2.2.0-4PGDG
- Update SLES 16 support

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 2.2.0-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 2.2.0-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Thu Jul 10 2025 - Devrim Gündüz <devrim@gunduz.org> - 2.2.0-1PGDG
- Update to 2.2.0 per changes described at:
  https://github.com/percona/pg_stat_monitor/releases/tag/2.2.0

* Mon Feb 24 2025 - Devrim Gündüz <devrim@gunduz.org> - 2.1.1-1PGDG
- Update to 2.1.1 per changes described at:
  https://github.com/percona/pg_stat_monitor/releases/tag/2.1.1

* Thu Jan 16 2025 Devrim Gündüz <devrim@gunduz.org> - 2.1.0-2PGDG
- Update LLVM dependencies
- Update package description and install license file.

* Thu Aug 8 2024 - Devrim Gündüz <devrim@gunduz.org> - 2.1.0-1PGDG
- Update to 2.1.0 per changes described at:
  https://github.com/percona/pg_stat_monitor/releases/tag/2.1.0

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 2.0.4-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Sun Feb 25 2024 - Devrim Gündüz <devrim@gunduz.org> - 2.0.4-1PGDG
- Update to 2.0.4 per changes described at:
  https://github.com/percona/pg_stat_monitor/releases/tag/2.0.4

* Mon Dec 4 2023 - Devrim Gündüz <devrim@gunduz.org> - 2.0.3-1PGDG
- Update to 2.0.3

* Wed Sep 13 2023 - Devrim Gündüz <devrim@gunduz.org> - 2.0.2-1PGDG
- Update to 2.0.2
- Cleanup rpmlint warning

* Tue Jun 20 2023 - Devrim Gündüz <devrim@gunduz.org> - 2.0.1-1PGDG
- Update to 2.0.1
- Add PGDG suffix to the package.

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 1.1.0-2.1
- Rebuild against LLVM 15 on SLES 15

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Mon Sep 19 2022 - Devrim Gündüz <devrim@gunduz.org> - 1.1.0-1
- Update to 1.1.0

* Tue May 31 2022 - Devrim Gündüz <devrim@gunduz.org> - 1.0.1-1
- Update to 1.0.1

* Fri May 6 2022 - Devrim Gündüz <devrim@gunduz.org> - 1.0.0-1
- Update to 1.0.0

* Tue Jan 4 2022 - Devrim Gündüz <devrim@gunduz.org> 1.0.0-rc.1
- Update to 1.0.0-rc.1

* Fri Sep 24 2021 - Devrim Gündüz <devrim@gunduz.org> 0.9.2-beta1
- Update to 0.9.2 beta1

* Thu Apr 15 2021 - Devrim Gündüz <devrim@gunduz.org> 0.9.1-1
- Update to 0.9.1

* Thu Jan 28 2021 - Devrim Gündüz <devrim@gunduz.org> 0.7.2-2
- Fix distro part in RPM names.

* Thu Jan 21 2021 - Devrim Gündüz <devrim@gunduz.org> 0.7.2-1
- Initial RPM packaging for PostgreSQL RPM Repository

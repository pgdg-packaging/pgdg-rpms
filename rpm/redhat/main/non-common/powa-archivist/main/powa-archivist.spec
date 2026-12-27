%global sname powa

# Powa archivist version
%global powamajorversion 5
%global powamidversion 3
%global powaminorversion 0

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

Summary:	PostgreSQL Workload Analyzer Archivist
Name:		%{sname}-archivist_%{pgmajorversion}
Version:	%{powamajorversion}.%{powamidversion}.%{powaminorversion}
Release:	6PGDG%{?dist}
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
Source0:	https://github.com/powa-team/powa-archivist/archive/REL_%{powamajorversion}_%{powamidversion}_%{powaminorversion}.tar.gz
URL:		https://powa.readthedocs.io/
BuildRequires:	postgresql%{pgmajorversion}-devel
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
# pg_stat_statements and btree_gist
BuildRequires:	postgresql%{pgmajorversion}-contrib
%endif

%description
PoWA is PostgreSQL Workload Analyzer that gathers performance stats and
provides real-time charts and graphs to help monitor and tune your PostgreSQL
servers.

It is similar to Oracle AWR or SQL Server MDW.

This is the core extension of the PoWA project, a PostgreSQL Workload Analyzer
that gathers performance stats and provides real-time charts and graphs to help
monitor and tune your PostgreSQL servers.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for powa-archivist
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
This package provides JIT support for powa-archivist
%endif

%prep
%setup -q -n %{sname}-archivist-REL_%{powamajorversion}_%{powamidversion}_%{powaminorversion}

%build
PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} install DESTDIR=%{buildroot}
# Move powa docs into their own subdirectory:
%{__mkdir} -p %{buildroot}%{pginstdir}/doc/extension/%{sname}
%{__install} INSTALL.md LICENSE.md PL_funcs.md README.md %{buildroot}%{pginstdir}/doc/extension/%{sname}

%check
%if %runselftest
# The Makefile expects the tests in test/, but the release tarball has them
# at the top level. They need pg_stat_statements and powa preloaded.
%pgdg_check_init
pgdg_check_start main "shared_preload_libraries = 'pg_stat_statements,powa'"
pgdg_installcheck REGRESS_OPTS=--inputdir=. %{with_llvm_arg}
%endif

%files
%defattr(-,root,root,-)
%dir %{pginstdir}/doc/extension/%{sname}
%doc %{pginstdir}/doc/extension/%{sname}/INSTALL.md
%doc %{pginstdir}/doc/extension/%{sname}/PL_funcs.md
%doc %{pginstdir}/doc/extension/%{sname}/README.md
%license %{pginstdir}/doc/extension/%{sname}/LICENSE.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%files llvmjit
   %{pginstdir}/lib/bitcode/%{sname}*.bc
   %{pginstdir}/lib/bitcode/%{sname}/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 5.3.0-6PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 5.3.0-5PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 5.3.0-4PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - 5.3.0-3PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 5.3.0-2PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Mon Aug 17 2026 Devrim Gündüz <devrim@gunduz.org> - 5.3.0-1PGDG
- Update 5.3.0 per changes described at:
  https://github.com/powa-team/powa-archivist/releases/tag/REL_5_3_0

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 5.2.0-2PGDG
- Add Amazon Linux 2023 support.

* Mon Jul 13 2026 Devrim Gündüz <devrim@gunduz.org> - 5.2.0-1PGDG
- Update 5.2.0 per changes described at:
  https://github.com/powa-team/powa-archivist/releases/tag/REL_5_2_0

* Tue Jun 16 2026 Devrim Gündüz <devrim@gunduz.org> - 5.1.2-1PGDG
- Update 5.1.2 per changes described at:
  https://github.com/powa-team/powa-archivist/releases/tag/REL_5_1_2

* Sun Dec 7 2025 Devrim Gündüz <devrim@gunduz.org> - 5.1.1-1PGDG
- Update 5.1.1 per changes described at:
  https://github.com/powa-team/powa-archivist/releases/tag/REL_5_1_1

* Mon Nov 24 2025 Devrim Gündüz <devrim@gunduz.org> - 5.1.0-1PGDG
- Update 5.1.0 per changes described at:
  https://github.com/powa-team/powa-archivist/releases/tag/REL_5_1_0

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 5.0.3-4PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 5.0.3-3PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Thu Sep 25 2025 Devrim Gündüz <devrim@gunduz.org> - 5.0.3-2PGDG
- Rebuild

* Sat Jun 7 2025 Devrim Gündüz <devrim@gunduz.org> - 5.0.3-1PGDG
- Update 5.0.3 per changes described at:
  https://github.com/powa-team/powa-archivist/releases/tag/REL_5_0_3

* Sun Apr 13 2025 Devrim Gündüz <devrim@gunduz.org> - 5.0.2-1PGDG
- Update 5.0.2 per changes described at:
  https://github.com/powa-team/powa-archivist/releases/tag/REL_5_0_2

* Sun Jan 5 2025 Devrim Gündüz <devrim@gunduz.org> - 5.0.1-1PGDG
- Update 5.0.1 per changes described at:
  https://github.com/powa-team/powa-archivist/releases/tag/REL_5_0_1

* Mon Dec 9 2024 Devrim Gündüz <devrim@gunduz.org> - 5.0.0-1PGDG
- Update 5.0.0 per changes described at:
  https://github.com/powa-team/powa-archivist/releases/tag/REL_5_0_0

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 4.2.2-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Tue Nov 28 2023 Devrim Gunduz <devrim@gunduz.org> - 4.2.2-1PGDG
- Update to 4.2.2 per changes described at:
  https://github.com/powa-team/powa-archivist/releases/tag/REL_4_2_2

* Mon Oct 30 2023 Devrim Gunduz <devrim@gunduz.org> - 4.2.1-1PGDG
- Update to 4.2.1

* Thu Sep 21 2023 Devrim Gunduz <devrim@gunduz.org> - 4.2.0-1PGDG
- Initial packaging for the PostgreSQL RPM repository


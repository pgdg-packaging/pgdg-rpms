%global sname	pg_ivm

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


Summary:	Incremental View Maintenance (IVM) feature for PostgreSQL.
Name:		%{sname}_%{pgmajorversion}
Version:	1.17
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
License:	PostgreSQL
URL:		https://github.com/sraoss/%{sname}/
Source0:	https://github.com/sraoss/%{sname}/archive/refs/tags/v%{version}.tar.gz
BuildRequires:	postgresql%{pgmajorversion}-devel
Requires:	postgresql%{pgmajorversion}-server
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

%description
Incremental View Maintenance (IVM) is a way to make materialized views
up-to-date in which only incremental changes are computed and applied on
views rather than recomputing the contents from scratch as REFRESH
MATERIALIZED VIEW does. IVM can update materialized views more efficiently
than recomputation when only small parts of the view are changed.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pg_ivm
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
This package provides JIT support for pg_ivm
%endif

%prep
%setup -q -n %{sname}-%{version}

%build
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} INSTALL_PREFIX=%{buildroot} DESTDIR=%{buildroot} install

%check
%if %runselftest
# The tests need pg_ivm in shared_preload_libraries
%pgdg_check_init
pgdg_check_start main "shared_preload_libraries = 'pg_ivm'"
pgdg_installcheck %{with_llvm_arg}
%endif

%files
%defattr(-,root,root,-)
%{pginstdir}/bin/%{sname}_dump_metadata
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}*.sql
%{pginstdir}/share/extension/%{sname}.control
%if %llvm
%files llvmjit
    %{pginstdir}/lib/bitcode/%{sname}*.bc
    %{pginstdir}/lib/bitcode/%{sname}/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.17-4PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.17-3PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.17-2PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Sat Oct 17 2026 Devrim Gündüz <devrim@gunduz.org> - 1.17-1PGDG
- Update to 1.17 per changes described at:
  https://github.com/sraoss/pg_ivm/releases/tag/v1.17
  Fixes https://github.com/pgdg-packaging/pgdg-rpms/issues/397

* Wed Sep 30 2026 Devrim Gündüz <devrim@gunduz.org> - 1.16-1PGDG
- Update to 1.16 per changes described at:
  https://github.com/sraoss/pg_ivm/releases/tag/v1.16
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.15-3PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.15-2PGDG
- Add Amazon Linux 2023 support.

* Tue Jun 30 2026 Devrim Gündüz <devrim@gunduz.org> - 1.15-1PGDG
- Update to 1.15 per changes described at:
  https://github.com/sraoss/pg_ivm/releases/tag/v1.15

* Tue Mar 31 2026 Devrim Gündüz <devrim@gunduz.org> - 1.14-1PGDG
- Update to 1.14 per changes described at:
  https://github.com/sraoss/pg_ivm/releases/tag/v1.14

* Mon Oct 20 2025 Devrim Gündüz <devrim@gunduz.org> - 1.13-1PGDG
- Update to 1.13 per changes described at:
  https://github.com/sraoss/pg_ivm/releases/tag/v1.13

* Tue Oct 7 2025 Devrim Gündüz <devrim@gunduz.org> - 1.12-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 1.12-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Thu Sep 4 2025 Devrim Gündüz <devrim@gunduz.org> - 1.12-1PGDG
- Update to 1.12 per changes described at:
  https://github.com/sraoss/pg_ivm/releases/tag/v1.12

* Mon May 26 2025 Devrim Gündüz <devrim@gunduz.org> - 1.11-1PGDG
- Update to 1.11 per changes described at:
  https://github.com/sraoss/pg_ivm/releases/tag/v1.11

* Wed Mar 12 2025 Devrim Gündüz <devrim@gunduz.org> - 1.10-1PGDG
- Update to 1.10 per changes described at:
  https://github.com/sraoss/pg_ivm/releases/tag/v1.10

* Thu Jan 9 2025 Devrim Gündüz <devrim@gunduz.org> - 1.9-2PGDG
- Update LLVM dependencies

* Tue Aug 6 2024 Devrim Gündüz <devrim@gunduz.org> - 1.9-1PGDG
- Update to 1.9 per changes described at:
  https://github.com/sraoss/pg_ivm/releases/tag/v1.9

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 1.8-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Sun Mar 3 2024 Devrim Gündüz <devrim@gunduz.org> - 1.8-1PGDG
- Update to 1.8 per changes described at:
  https://github.com/sraoss/pg_ivm/releases/tag/v1.8

* Fri Feb 23 2024 Devrim Gündüz <devrim@gunduz.org> - 1.7-2PGDG
- Add missing BR and Requires
- Enable -debug* subpackages

* Wed Sep 13 2023 Devrim Gündüz <devrim@gunduz.org> - 1.7-1PGDG
- Update to 1.7

* Mon Sep 4 2023 Devrim Gündüz <devrim@gunduz.org> - 1.6-1PGDG
- Update to 1.6
- Add PGDG branding

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 1.5.1-1.1
- Rebuild against LLVM 15 on SLES 15

* Thu Mar 2 2023 Devrim Gündüz <devrim@gunduz.org> - 1.5.1-1
- Update to 1.5.1

* Tue Feb 7 2023 Devrim Gündüz <devrim@gunduz.org> - 1.5-1
- Update to 1.5

* Tue Dec 20 2022 Devrim Gündüz <devrim@gunduz.org> - 1.4-1
- Update to 1.4

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 1.3-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Mon Oct 3 2022 Devrim Gündüz <devrim@gunduz.org> - 1.3-1
- Update to 1.3

* Mon Aug 8 2022 Devrim Gündüz <devrim@gunduz.org> - 1.2-1
- Update to 1.2

* Fri Jun 24 2022 Devrim Gündüz <devrim@gunduz.org> - 1.1-1
- Update to 1.1

* Wed May 11 2022 Devrim Gündüz <devrim@gunduz.org> - 1.0-1
- Update to 1.0

* Fri May 6 2022 Devrim Gündüz <devrim@gunduz.org> - 1.0-alpha-1
- Initial RPM packaging for the PostgreSQL RPM Repository.

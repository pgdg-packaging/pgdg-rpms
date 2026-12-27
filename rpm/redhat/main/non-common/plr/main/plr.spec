%global sname	plr

%global plrmajver 8
%global plrmidver 4
%global plrminver 8
%global plrfinver 12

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

Summary:	Procedural language interface between PostgreSQL and R
Name:		%{sname}_%{pgmajorversion}
Version:	%{plrmajver}.%{plrmidver}.%{plrminver}.%{plrfinver}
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
License:	GPLv2
Source0:	https://github.com/postgres-%{sname}/%{sname}/archive/REL%{plrmajver}_%{plrmidver}_%{plrminver}_%{plrfinver}.tar.gz
URL:		https://github.com/postgres-%{sname}/%{sname}
BuildRequires:	postgresql%{pgmajorversion}-devel R-devel
Requires:	postgresql%{pgmajorversion}-server
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

%description
Procedural Language Handler for the "R software environment for
statistical computing and graphics".

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for plr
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
This package provides JIT support for plr
%endif

%prep
%setup -q -n %{sname}-REL%{plrmajver}_%{plrmidver}_%{plrminver}_%{plrfinver}

%build
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{with_llvm_arg} DESTDIR=%{buildroot}/ install

# Install documentation with a better name:
%{__mkdir} -p %{buildroot}%{pginstdir}/doc/extension
%{__mv} README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%check
%if %runselftest
%pgdg_check_installcheck %{with_llvm_arg}
%endif

%files
%defattr(644,root,root,755)
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%doc changelog.md compilingplr.md userguide.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}*

%if %llvm
%files llvmjit
   %{pginstdir}/lib/bitcode/%{sname}*.bc
   %{pginstdir}/lib/bitcode/%{sname}/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 8.4.8.12-3PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 8.4.8.12-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Sun Nov 22 2026 Devrim Gunduz <devrim@gunduz.org> - 8.4.8.12-1PGDG
- Update to 8.4.8.12 per changes described at:
  https://github.com/postgres-plr/plr/releases/tag/REL8_4_8_11
  https://github.com/postgres-plr/plr/releases/tag/REL8_4_8_12

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 8.4.8.10-2PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Tue Oct 13 2026 Devrim Gunduz <devrim@gunduz.org> - 8.4.8.10-1PGDG
- Update to 8.4.8.10 per changes described at:
  https://github.com/postgres-plr/plr/releases/tag/REL8_4_8_10

* Wed Oct 07 2026 Devrim Gunduz <devrim@gunduz.org> - 8.4.8.9-1PGDG
- Update to 8.4.8.9 per changes described at:
  https://github.com/postgres-plr/plr/releases/tag/REL8_4_8_9
  and https://github.com/postgres-plr/plr/releases/tag/REL8_4_8_8

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - 8.4.8.7-3PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 8.4.8.7-2PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Sat Aug 15 2026 Devrim Gündüz <devrim@gunduz.org> - 8.4.8.7-1PGDG
- Update to 8.4.8.7 per changes described at:
  https://github.com/postgres-plr/plr/releases/tag/REL8_4_8_7

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 8.4.8.6-2PGDG
- Add Amazon Linux 2023 support.

* Mon Apr 27 2026 Devrim Gündüz <devrim@gunduz.org> - 8.4.8.6-1PGDG
- Update to 8.4.8.6 per changes described at:
  https://github.com/postgres-plr/plr/releases/tag/REL8_4_8_6

* Mon Apr 13 2026 Devrim Gündüz <devrim@gunduz.org> - 8.4.8.4-1PGDG
- Update to 8.4.8.4 per changes described at:
  https://github.com/postgres-plr/plr/releases/tag/REL8_4_8_4

* Mon Mar 16 2026 Devrim Gündüz <devrim@gunduz.org> - 8.4.8.3-1PGDG
- Update to 8.4.8.3

* Tue Nov 18 2025 Devrim Gündüz <devrim@gunduz.org> - 8.4.8.2-1PGDG
- Update to 8.4.8.2

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 8.4.8-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 8.4.8-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Sun May 18 2025 Devrim Gunduz <devrim@gunduz.org> - 8.4.8-1PGDG
- Update to 8.4.8

* Mon Jan 27 2025 Devrim Gündüz <devrim@gunduz.org> - 8.4.7-2PGDG
- Update LLVM dependencies

* Mon Aug 12 2024 Devrim Gunduz <devrim@gunduz.org> - 8.4.7-1PGDG
- Update to 8.4.7

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 8.4.6-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Thu Aug 3 2023 Devrim Gunduz <devrim@gunduz.org> - 8.4.6-1PGDG
- Update to 8.4.6
- Add PGDG branding
- Use macros for version numbers

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 8.4.5-2.1
- Rebuild against LLVM 15 on SLES 15

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 8.4.5-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Thu May 19 2022 Devrim Gündüz <devrim@gunduz.org> - 8.4.5-1
- Update to 8.4.5

* Tue Sep 21 2021 Devrim Gündüz <devrim@gunduz.org> - 8.4.3-1
- Update to 8.4.3

* Sat May 29 2021 Devrim Gündüz <devrim@gunduz.org> - 8.4.2-1
- Update to 8.4.2, per changes described at:
  https://github.com/postgres-plr/plr/blob/REL8_4_2/changelog.md
- Remove pgxs patches, and export PATH instead.

* Tue Oct 27 2020 Devrim Gündüz <devrim@gunduz.org> - 8.4.1-2
- Use underscore before PostgreSQL version number for consistency, per:
  https://www.postgresql.org/message-id/CAD%2BGXYMfbMnq3c-eYBRULC3nZ-W69uQ1ww8_0RQtJzoZZzp6ug%40mail.gmail.com

* Mon Sep 14 2020 Devrim Gündüz <devrim@gunduz.org> - 8.4.1-1
- Update to 8.4.1

* Thu Sep 26 2019 Devrim Gündüz <devrim@gunduz.org> - 8.4-2.1
- Rebuild for PostgreSQL 12

* Fri Jul 12 2019 Devrim Gündüz <devrim@gunduz.org> - 8.4-2
- Rebuilt, per a potential packaging issue reported by Dave Cramer.

* Tue Jun 4 2019 Devrim Gündüz <devrim@gunduz.org> - 8.4-1
- Update to 8.4
- Rename README file, so that it is consistent with many other packages.

* Mon Oct 15 2018 Devrim Gündüz <devrim@gunduz.org>
- Rebuild against PostgreSQL 11.0

* Mon Oct 1 2018 - John K. Harvey <john.harvey@crunchydata.com> 8.3.0-18-1
- Update to 8.3.0.18
- PG11 LLVM support

* Wed Sep 28 2016 - Devrim Gündüz <devrim@gunduz.org> 8.3.0-17-1
- Update to 8.3.0.17

* Mon Feb 23 2015 - Devrim Gündüz <devrim@gunduz.org> 8.3.0-16-1
- Update to 8.3.0.16

* Sat Dec 28 2013 - Devrim Gündüz <devrim@gunduz.org> 8.3.0-15-1
- Update to 8.3.0.15

* Mon Mar 25 2013 - Devrim Gündüz <devrim@gunduz.org> 8.3.0-14-1
- Update to 8.3.0.14
- Remove patch that I added in 8.3.0.13-2, now it is upstream.

* Tue Oct 09 2012 Devrim GÜNDÜZ <devrim@gunduz.org> - 8.3.0.13-2
- Add a patch for plr extension to be installed on PostgreSQL 9.2. Per report
  from Jose Pedro Oliveira

* Tue Sep 11 2012 - Devrim Gündüz <devrim@gunduz.org> 8.3.0-13-1
- Update to 8.3.0.13

* Fri Oct 8 2010 - Devrim Gündüz <devrim@gunduz.org> 8.3.0-11-1
- Initial packaging for 9.0, which also suits new PostgreSQL RPM layout.

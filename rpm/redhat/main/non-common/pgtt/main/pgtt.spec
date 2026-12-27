%global sname pgtt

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

Summary:	PostgreSQL Global Temporary Tables Extension
Name:		%{sname}_%{pgmajorversion}
Version:	4.6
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
License:	GPLv2
Source0:	https://github.com/darold/%{sname}/archive/v%{version}.tar.gz
URL:		https://github.com/darold/%{sname}

BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros
Requires:	postgresql%{pgmajorversion}-server
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

%description
pgtt is a PostgreSQL extension to create, manage and use Oracle-style Global
Temporary Tables and the others RDBMS.

The objective of this extension it to propose an extension to provide the
Global Temporary Table feature waiting for an in core implementation. The
main interest of this extension is to mimic the Oracle behavior with GTT when
you can not or don't want to rewrite the application code when migrating to
PostgreSQL. In all other case best is to rewrite the code to use standard
PostgreSQL temporary tables.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pgtt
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
This package provides JIT support for pgtt
%endif

%prep
%setup -q -n %{sname}-%{version}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} USE_PGXS=1 %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH USE_PGXS=1 %make_install %{with_llvm_arg} install DESTDIR=%{buildroot}
# Install README and howto file under PostgreSQL installation directory with a better name:
%{__install} -d %{buildroot}%{pginstdir}/doc/extension
%{__install} -m 644 README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md
%{__rm} -f %{buildroot}/%{pginstdir}/doc/extension/README.md

%check
%if %runselftest
%pgdg_check_installcheck %{with_llvm_arg}
%endif

%files
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%doc %{pginstdir}/doc/extension/%{sname}.md
%license COPYING
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}*.sql

%if %llvm
%files llvmjit
   %{pginstdir}/lib/bitcode/%{sname}*.bc
   %{pginstdir}/lib/bitcode/%{sname}/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 4.6-7PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 4.6-6PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 4.6-5PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - 4.6-4PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 4.6-3PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 4.6-2PGDG
- Add Amazon Linux 2023 support.

* Mon Jul 20 2026 Devrim Gündüz <devrim@gunduz.org> - 4.6-1PGDG
- Update to 4.6 per changes described at:
  https://github.com/darold/pgtt/releases/tag/v4.6

* Tue Jun 30 2026 Devrim Gündüz <devrim@gunduz.org> - 4.5-2PGDG
- Rebuild because of package signing issue on some platforms

* Fri Jun 19 2026 Devrim Gündüz <devrim@gunduz.org> - 4.5-1PGDG
- Update to 4.5 per changes described at:
  https://github.com/darold/pgtt/releases/tag/v4.5

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 4.4-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 4.4-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Sun Aug 3 2025 Devrim Gündüz <devrim@gunduz.org> - 4.4-1PGDG
- Update to 4.4 per changes described at:
  https://github.com/darold/pgtt/releases/tag/v4.4

* Wed Jun 11 2025 Devrim Gündüz <devrim@gunduz.org> - 4.3-1PGDG
- Update to 4.3 per changes described at:
  https://github.com/darold/pgtt/releases/tag/v4.3
  https://github.com/darold/pgtt/releases/tag/v4.2

* Sat Mar 22 2025 Devrim Gündüz <devrim@gunduz.org> - 4.1-1PGDG
- Update to 4.1 per changes described at:
  https://github.com/darold/pgtt/releases/tag/v4.1

* Fri Feb 21 2025 Devrim Gündüz <devrim@gunduz.org> - 4.0-3PGDG
- Update LLVM dependencies

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 4.0-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Tue Jun 4 2024 Devrim Gündüz <devrim@gunduz.org> - 4.0-1PGDG
- Update to 4.0 per changes described at:
  https://github.com/darold/pgtt/releases/tag/v4.0

* Fri Apr 12 2024 Devrim Gündüz <devrim@gunduz.org> - 3.2-1PGDG
- Update to 3.2 per changes described at:
  https://github.com/darold/pgtt/releases/tag/v3.2

* Tue Dec 26 2023 Devrim Gündüz <devrim@gunduz.org> - 3.1-1PGDG
- Update to 3.1

* Mon Sep 18 2023 Devrim Gündüz <devrim@gunduz.org> - 3.0-1PGDG
- Update to 3.0
- Add PGDG branding

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 2.10-1.1
- Rebuild against LLVM 15 on SLES 15

* Mon Feb 27 2023 Devrim Gündüz <devrim@gunduz.org> - 2.10-1
- Update to 2.10

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 2.9-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Fri Sep 16 2022 Devrim Gündüz <devrim@gunduz.org> - 2.9-1
- Update to 2.9

* Sat Jun 4 2022 Devrim Gündüz <devrim@gunduz.org> - 2.8-1
- Update to 2.8

* Fri Sep 24 2021 Devrim Gündüz <devrim@gunduz.org> - 2.6-1
- Update to 2.6

* Wed Sep 22 2021 Devrim Gündüz <devrim@gunduz.org> - 2.5-1
- Update to 2.5
- Fix RHEL 8 / ppc64le support.

* Fri Jun 4 2021 Devrim Gündüz <devrim@gunduz.org> 2.4-1
- Update to 2.4

* Fri Apr 2 2021 Devrim Gündüz <devrim@gunduz.org> 2.3-1
- Update to 2.3
- Export PATH, and remove pgxs patches.

* Tue Nov 17 2020 Devrim Gündüz <devrim@gunduz.org> 2.2-1
- Initial packaging for PostgreSQL RPM repository

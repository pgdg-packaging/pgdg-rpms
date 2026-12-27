%global sname	pg_background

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


Summary:	PostgreSQL Background Worker
Name:		%{sname}_%{pgmajorversion}
Version:	2.0.5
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
Source0:	https://github.com/vibhorkum/%{sname}/archive/refs/tags/v%{version}.tar.gz
URL:		https://github.com/vibhorkum/%{sname}
BuildRequires:	postgresql%{pgmajorversion}-devel
BuildRequires:	krb5-devel
%if 0%{?suse_version} >= 1500
Requires:	libopenssl3
BuildRequires:	libopenssl-3-devel
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8 || 0%{?amzn}
Requires:	openssl-libs >= 1.1.1k
BuildRequires:	openssl-devel
%endif
Requires:	postgresql%{pgmajorversion}-server postgresql%{pgmajorversion}-libs
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

%description
This extension allows you to execute arbitrary SQL commands in background
worker processes within PostgreSQL. It provides a convenient way to offload
long-running tasks, perform operations asynchronously, and implement
autonomous transactions.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pg_background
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
This package provides JIT support for pg_background
%endif

%prep
%setup -q -n %{sname}-%{version}

%build
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} DESTDIR=%{buildroot} install
# Install README and howto file under PostgreSQL installation directory:
%{__install} -d %{buildroot}%{pginstdir}/doc/extension
%{__install} -m 644 README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md
%{__rm} -f %{buildroot}%{pginstdir}/doc/extension/README.md

%check
%if %runselftest
%pgdg_check_installcheck %{with_llvm_arg}
%endif

%files
%defattr(-,root,root,-)
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%files llvmjit
    %{pginstdir}/lib/bitcode/%{sname}*.bc
    %{pginstdir}/lib/bitcode/%{sname}/src/%{sname}*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0.5-3PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0.5-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Tue Nov 10 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0.5-1PGDG
- Update to 2.0.5 per changes described at:
  https://github.com/vibhorkum/pg_background/releases/tag/v2.0.5
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/586

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0.4-3PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Tue Sep 29 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0.4-2PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Tue Sep 29 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0.4-1PGDG
- Update to 2.0.4 per changes described at:
  https://github.com/vibhorkum/pg_background/releases/tag/v2.0.4

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0.3-2PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Sun Aug 30 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0.3-1PGDG
- Update to 2.0.3 per changes described at:
  https://github.com/vibhorkum/pg_background/releases/tag/v2.0.3

* Mon Aug 24 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0.2-3PGDG
- Fix OpenSSL dependency for Amazon Linux 2023

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0.2-2PGDG
- Add Amazon Linux 2023 support.

* Fri Jun 12 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0.2-1PGDG
- Update to 2.0.2 per changes described at:
  https://github.com/vibhorkum/pg_background/releases/tag/v2.0.2
  https://github.com/vibhorkum/pg_background/releases/tag/v2.0.1

* Fri Jun 5 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0-1PGDG
- Update to 2.0 per changes described at:
  https://github.com/vibhorkum/pg_background/releases/tag/v2.0

* Mon Apr 27 2026 Devrim Gündüz <devrim@gunduz.org> - 1.9.3-1PGDG
- Update to 1.9.3 per changes described at:
  https://github.com/vibhorkum/pg_background/releases/tag/v1.9.3

* Fri Apr 24 2026 Devrim Gündüz <devrim@gunduz.org> - 1.9.2-1PGDG
- Update to 1.9.2 per changes described at:
  https://github.com/vibhorkum/pg_background/releases/tag/v1.9.2

* Wed Apr 1 2026 Devrim Gündüz <devrim@gunduz.org> - 1.9.1-1PGDG
- Update to 1.9.1 per changes described at:
  https://github.com/vibhorkum/pg_background/releases/tag/v1.9.1
  https://github.com/vibhorkum/pg_background/releases/tag/v1.9

* Sat Feb 14 2026 Devrim Gündüz <devrim@gunduz.org> - 1.8-1PGDG
- Update to 1.8 per changes described at:
  https://github.com/vibhorkum/pg_background/releases/tag/v1.8

* Tue Feb 10 2026 Devrim Gündüz <devrim@gunduz.org> - 1.6-1PGDG
- Update to 1.6 per changes described at:
  https://github.com/vibhorkum/pg_background/releases/tag/v1.6

* Thu Nov 20 2025 Devrim Gündüz <devrim@gunduz.org> - 1.5-4PGDG
- Modernise OpenSSL dependencies.

* Tue Oct 7 2025 Devrim Gündüz <devrim@gunduz.org> - 1.5-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 1.5-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Thu Sep 4 2025 Devrim Gündüz <devrim@gunduz.org> - 1.5-1PGDG
- Update to 1.5 per changes described at:
  https://github.com/vibhorkum/pg_background/releases/tag/v1.4
  https://github.com/vibhorkum/pg_background/releases/tag/v1.5

* Tue Feb 25 2025 Devrim Gündüz <devrim@gunduz.org> - 1.3-3PGDG
- Add missing BRs

* Mon Jan 6 2025 Devrim Gündüz <devrim@gunduz.org> - 1.3-2PGDG
- Update description

* Tue Oct 29 2024 Devrim Gündüz <devrim@gunduz.org> - 1.3-1PGDG
- Update to 1.3 per changes described at:
  https://github.com/vibhorkum/pg_background/releases/tag/v1.3

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 1.2-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Thu Sep 7 2023 Devrim Gündüz <devrim@gunduz.org> - 1.2-1PGDG
- Update to 1.2
- Add PGDG branding

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 1.1-1.1
- Rebuild against LLVM 15 on SLES 15

* Sun Apr 23 2023 Devrim Gündüz <devrim@gunduz.org> - 1.1-1
- Update to 1.1

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 1.0-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Thu May 20 2021 Devrim Gündüz <devrim@gunduz.org> - 1.0-1
- Initial packaging for PostgreSQL RPM Repository

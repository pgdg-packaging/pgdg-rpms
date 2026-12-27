%global sname	pg_tle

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

Summary:	Trusted Language Extensions for PostgreSQL
Name:		%{sname}_%{pgmajorversion}
Version:	1.5.3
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
Source0:	https://github.com/aws/%{sname}/archive/refs/tags/v%{version}.tar.gz
URL:		https://github.com/aws/%{sname}/
# Do not read the schema argument of install_extension() when pg_tle's SQL
# objects are older than 1.5.0, as it is not passed then. Sent upstream as
# https://github.com/aws/pg_tle/pull/325
Patch0:		%{sname}-install-extension-nargs.patch
BuildRequires:	postgresql%{pgmajorversion}-devel flex krb5-devel
Requires:	postgresql%{pgmajorversion}-server
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
# prove and IPC::Run, for the TAP tests
BuildRequires:	perl(Test::Harness) perl(IPC::Run)
%endif

%if 0%{?suse_version} >= 1500
Requires:	libopenssl3
BuildRequires:	libopenssl-3-devel
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8 || 0%{?amzn}
Requires:	openssl-libs >= 1.1.1k
BuildRequires:	openssl-devel
%endif

%description
Trusted Language Extensions (TLE) for PostgreSQL (pg_tle) is an open source
project that lets developers extend and deploy new PostgreSQL functionality
with lower administrative and technical overhead. Developers can use Trusted
Language Extensions for PostgreSQL to create and install extensions on
restricted filesystems and work with PostgreSQL internals through a SQL API.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pg_tle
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
This package provides JIT support for pg_tle
%endif

%prep
%setup -q -n %{sname}-%{version}
%patch -P 0 -p0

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
# The tests need pg_tle in shared_preload_libraries
%pgdg_check_init
pgdg_check_start main "shared_preload_libraries = 'pg_tle'"
pgdg_installcheck %{with_llvm_arg}
%endif

%files
%defattr(-,root,root,-)
%license LICENSE
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%files llvmjit
   %{pginstdir}/lib/bitcode/%{sname}*.bc
   %{pginstdir}/lib/bitcode/%{sname}/src/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.5.3-4PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.5.3-3PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.5.3-2PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Fri Oct 9 2026 Devrim Gunduz <devrim@gunduz.org> - 1.5.3-1PGDG
- Update to 1.5.3 per changes described at:
  https://github.com/aws/pg_tle/releases/tag/v1.5.3
- Add PostgreSQL 19 support.
- Add a patch to fix a backend crash in pgtle.install_extension() when
  pg_tle's SQL objects are older than 1.5.0.
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.5.2-6PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Mon Aug 24 2026 Devrim Gunduz <devrim@gunduz.org> - 1.5.2-5PGDG
- Fix OpenSSL dependency for Amazon Linux 2023

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.5.2-4PGDG
- Add Amazon Linux 2023 support.

* Wed Nov 5 2025 Devrim Gündüz <devrim@gunduz.org> - 1.5.2-3PGDG
- Rebuild against OpenSSL 3 on SLES 15

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 1.5.2-2PGDG
- Add SLES 16 support

* Wed Oct 1 2025 Devrim Gündüz <devrim@gunduz.org> - 1.5.2-1PGDG
- Update to 1.5.2 per changes described at:
  https://github.com/aws/pg_tle/releases/tag/v1.5.2

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 1.5.1-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Thu May 8 2025 Devrim Gündüz <devrim@gunduz.org> - 1.5.1-1PGDG
- Update to 1.5.1 per changes described at:
  https://github.com/aws/pg_tle/releases/tag/v1.5.1

* Sat Mar 22 2025 Devrim Gündüz <devrim@gunduz.org> - 1.5.0-1PGDG
- Update to 1.5.0 per changes described at:
  https://github.com/aws/pg_tle/releases/tag/v1.5.0
  https://github.com/aws/pg_tle/releases/tag/v1.4.0
  https://github.com/aws/pg_tle/releases/tag/v1.3.4
  https://github.com/aws/pg_tle/releases/tag/v1.3.3
  https://github.com/aws/pg_tle/releases/tag/v1.3.2
  https://github.com/aws/pg_tle/releases/tag/v1.3.1
  https://github.com/aws/pg_tle/releases/tag/v1.3.0

* Wed Feb 26 2025 Devrim Gündüz <devrim@gunduz.org> - 1.2.0-4PGDG
- Add missing BRs

* Fri Jan 17 2025 Devrim Gündüz <devrim@gunduz.org> - 1.2.0-3PGDG
- Update LLVM dependencies

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 1.2.0-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Thu Apr 4 2024 Devrim Gündüz <devrim@gunduz.org> - 1.2.0-1PGDG
- Initial packaging for the PostgreSQL RPM Repository

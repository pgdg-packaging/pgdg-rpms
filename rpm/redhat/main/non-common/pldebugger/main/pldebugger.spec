%global sname pldebugger

%{!?llvm:%global llvm 1}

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

Name:		%{sname}_%{pgmajorversion}
Version:	1.11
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
Summary:	PL/pgSQL debugger server-side code
License:	Artistic 2.0
URL:		https://github.com/EnterpriseDB/%{sname}
Source0:	https://github.com/EnterpriseDB/%{sname}/archive/v%{version}.tar.gz
Source1:	%{sname}.LICENSE

BuildRequires:	postgresql%{pgmajorversion}-devel krb5-devel
%if 0%{?suse_version} >= 1500
Requires:	libopenssl3
BuildRequires:	libopenssl-3-devel
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8 || 0%{?amzn}
Requires:	openssl-libs >= 1.1.1k
BuildRequires:	openssl-devel
%endif
Requires:	postgresql%{pgmajorversion}-server

%description
This module is a set of shared libraries which implement an API for
debugging PL/pgSQL functions on PostgreSQL. The pgAdmin project
(https://www.pgadmin.org/) provides a client user interface.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pldebugger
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
This package provides JIT support for pldebugger
%endif

%prep
%setup -q -n %{sname}-%{version}

%{__cp} -p %{SOURCE1} ./LICENSE

%build
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} install DESTDIR=%{buildroot}

# Install README and howto file under PostgreSQL installation directory:
%{__install} -d %{buildroot}%{pginstdir}/share/extension
%{__install} -m 644 README-%{sname}.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%files
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%license LICENSE
%{pginstdir}/lib/plugin_debugger.so
%{pginstdir}/share/extension/pldbgapi*.sql
%{pginstdir}/share/extension/pldbgapi*.control

%if %llvm
%files llvmjit
 %{pginstdir}/lib/bitcode/plugin_debugger*.bc
 %{pginstdir}/lib/bitcode/plugin_debugger/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.11-3PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.11-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Tue Dec 1 2026 Devrim Gunduz <devrim@gunduz.org> - 1.11-1PGDG
- Update to 1.11 per changes described at:
  https://github.com/EnterpriseDB/pldebugger/releases/tag/v1.11
  This release includes security fixes: only the role being debugged or a
  superuser can attach to a debug target, and version 1.2 of the pldbgapi
  extension revokes the EXECUTE privilege on the debugger functions from
  PUBLIC.
- Restart PostgreSQL and run "ALTER EXTENSION pldbgapi UPDATE" in each
  database after the update for the fixes to take effect, and GRANT EXECUTE
  on the pldbg_* functions to the non-superuser roles that use the debugger.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/779

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.10-5PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.10-4PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Mon Aug 24 2026 Devrim Gunduz <devrim@gunduz.org> - 1.10-3PGDG
- Fix OpenSSL dependency for Amazon Linux 2023

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.10-2PGDG
- Add Amazon Linux 2023 support.

* Tue May 12 2026 Devrim Gunduz <devrim@gunduz.org> - 1.10-1PGDG
- Update to 1.10 per changes described at:
  https://github.com/EnterpriseDB/pldebugger/releases/tag/v1.10

* Thu Nov 20 2025 Devrim Gündüz <devrim@gunduz.org> - 1.9-4PGDG
- Modernise OpenSSL dependencies.

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 1.9-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 1.9-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Tue Sep 23 2025 Devrim Gunduz <devrim@gunduz.org> - 1.9-1PGDG
- Update to 1.9 per changes described at:
  https://github.com/EnterpriseDB/pldebugger/releases/tag/v1.9

* Wed Feb 26 2025 Devrim Gunduz <devrim@gunduz.org> - 1.8-3PGDG
- Add missing BRs and remove redundant BR

* Wed Jan 22 2025 Devrim Gunduz <devrim@gunduz.org> - 1.8-2PGDG
- Update LLVM dependencies and package description.

* Mon Jul 29 2024 Devrim Gunduz <devrim@gunduz.org> - 1.8-1PGDG
- Update to 1.8 per changes described at:
  https://github.com/EnterpriseDB/pldebugger/releases/tag/v1.8
  https://github.com/EnterpriseDB/pldebugger/releases/tag/v1.7
  https://github.com/EnterpriseDB/pldebugger/releases/tag/v1.6
- Update LLVM dependencies
- Remove RHEL 7 support


* Mon Aug 21 2023 Devrim Gunduz <devrim@gunduz.org> - 1.5-3PGDG
- Remove RHEL 6 bits
- Add PGDG branding

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 1.5-2.1
- Rebuild against LLVM 15 on SLES 15

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 1.5-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Thu Oct 6 2022 Devrim Gündüz <devrim@gunduz.org> - 1.5-1
- Update to 1.5

* Tue Oct 12 2021 Devrim Gündüz <devrim@gunduz.org> - 1.4-2
- Provide non-underscore version as well, in order not to break
  upgrades and existing scripts. Per Dave Page and others.

* Thu Sep 23 2021 Devrim Gündüz <devrim@gunduz.org> - 1.4-1
- Update to 1.4

* Wed Jun 2 2021 Devrim Gündüz <devrim@gunduz.org> - 1.3-3
- Remove pgxs patches, and export PATH instead.

* Tue Oct 27 2020 Devrim Gündüz <devrim@gunduz.org> - 1.3-2
- Use underscore before PostgreSQL version number for consistency, per:
  https://www.postgresql.org/message-id/CAD%2BGXYMfbMnq3c-eYBRULC3nZ-W69uQ1ww8_0RQtJzoZZzp6ug%40mail.gmail.com

* Wed Oct 21 2020 Devrim Gündüz <devrim@gunduz.org> - 1.3-1
- Update to 1.3
- Switch to the new URL

* Thu Sep 24 2020 Devrim Gündüz <devrim@gunduz.org> - 1.2-1
- Update to 1.2

* Thu Sep 26 2019 Devrim Gündüz <devrim@gunduz.org>
- Rebuild for PostgreSQL 12

* Thu Dec 6 2018 Devrim Gündüz <devrim@gunduz.org> - 1.1-1
- Update to 1.1

* Mon Oct 15 2018 Devrim Gündüz <devrim@gunduz.org> - 1.0-1.1
- Rebuild against PostgreSQL 11.0

* Mon Jun 5 2017 2017 Devrim Gündüz <devrim@gunduz.org> - 1.0-1
- Initial packaging for PostgreSQL YUM repository.


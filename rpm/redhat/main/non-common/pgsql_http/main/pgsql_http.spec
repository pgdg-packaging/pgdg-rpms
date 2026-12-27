%global pname pgsql_http
%global sname pgsql-http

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

Summary:	PostgreSQL HTTP client
Name:		%{pname}_%{pgmajorversion}
Version:	1.7.2
Release:	8PGDG%{?dist}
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
URL:		https://github.com/pramsey/%{sname}
Source0:	https://github.com/pramsey/%{sname}/archive/refs/tags/v%{version}.tar.gz
License:	MIT
BuildRequires:	postgresql%{pgmajorversion}-devel
BuildRequires:	libcurl-devel
Requires:	postgresql%{pgmajorversion}-server
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

%description
pgsql_http allows users to be able to write a trigger that calls a
web service either to get back a result, or to poke that service into
refreshing itself against the new state of the database.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pgsql_http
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
This package provides JIT support for pgsql_http
%endif

%prep
%setup -q -n %{sname}-%{version}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} USE_PGXS=1 %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH %{__make} USE_PGXS=1 %{?_smp_mflags} %{with_llvm_arg} DESTDIR=%{buildroot} install

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%check
%if %runselftest
# The tests send their requests to http://httpbin.org and
# https://postgis.net, so they need internet access:
%pgdg_check_installcheck %{with_llvm_arg}
%endif

%files
%defattr(-,root,root)
%{pginstdir}/lib/http.so
%{pginstdir}/share/extension/http*.sql
%{pginstdir}/share/extension/http*.control

%if %llvm
%files llvmjit
    %{pginstdir}/lib/bitcode/http.index*.bc
    %{pginstdir}/lib/bitcode/http/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.2-8PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.2-7PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.7.2-6PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Mon Oct 12 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.2-5PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. The tests need internet access. It is
  disabled by default; enable it with --define 'runselftest 1'. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/165

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.2-4PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.2-3PGDG
- Add Amazon Linux 2023 support.

* Thu Jul 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.7.2-2PGDG
- Rebuild because of a signature issue

* Thu Jul 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.7.2-1PGDG
- Update to 1.7.2 per changes described at:
  https://github.com/pramsey/pgsql-http/releases/tag/v1.7.2

* Tue Jun 16 2026 Devrim Gündüz <devrim@gunduz.org> - 1.7.1-1PGDG
- Update to 1.7.1 per changes described at:
  https://github.com/pramsey/pgsql-http/releases/tag/v1.7.1

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 1.7.0-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 1.7.0-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Mon Jul 28 2025 Devrim Gündüz <devrim@gunduz.org> - 1.7.0-1PGDG
- Update to 1.7.0 per changes described at:
  https://github.com/pramsey/pgsql-http/releases/tag/v1.7.0

* Wed Feb 26 2025 Devrim Gündüz <devrim@gunduz.org> - 1.6.3-2PGDG
- Simplify libcurl dependency. The package name is the same on all
  supported distros.

* Fri Jan 24 2025 Devrim Gündüz <devrim@gunduz.org> - 1.6.3-1PGDG
- Update to 1.6.3 per changes described at:
  https://github.com/pramsey/pgsql-http/releases/tag/v1.6.3

* Tue Jan 14 2025 Devrim Gündüz <devrim@gunduz.org> - 1.6.2-1PGDG
- Update to 1.6.2 per changes described at:
  https://github.com/pramsey/pgsql-http/releases/tag/v1.6.2

* Mon Jan 13 2025 Devrim Gündüz <devrim@gunduz.org> - 1.6.1-2PGDG
- Update LLVM dependencies

* Thu Oct 10 2024 Devrim Gündüz <devrim@gunduz.org> - 1.6.1-1PGDG
- Update to 1.6.1 per changes described at:
  https://github.com/pramsey/pgsql-http/releases/tag/v1.6.1

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 1.6.0-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Fri Apr 5 2024 Devrim Gunduz <devrim@gunduz.org> - 1.6.0-1PGDG
- Initial packaging for the PostgreSQL RPM repository


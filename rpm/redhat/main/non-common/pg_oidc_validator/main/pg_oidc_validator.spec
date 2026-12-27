%global sname pg_oidc_validator

# No llvmjit subpackage on Amazon Linux 2023: its only clang is 15, which
# does not support -std=c++23 and, even with -std=c++2b, cannot parse GCC 11's
# <ranges> header that the code uses. The bitcode must be built with the LLVM
# version the server's JIT uses, so a newer clang is not an option either.
%if 0%{?amzn}
%{!?llvm:%global llvm 0}
%else
%{!?llvm:%global llvm 1}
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

# The code needs C++23 (-std=c++23, <ranges>). SLES 15's default g++ is GCC 7,
# so use GCC 13 there, and point clang at GCC 13's libstdc++ for the bitcode
# (otherwise clang picks the newest GCC installation, with or without C++
# headers).
%if 0%{?suse_version} == 1500
%global oidc_cxx g++-13
%global oidc_make_args CXX=%{oidc_cxx} CLANG="%{_bindir}/clang --gcc-install-dir=$(dirname $(%{oidc_cxx} -print-libgcc-file-name))"
%else
%global oidc_cxx g++
%global oidc_make_args %{nil}
%endif


Summary:	OAuth validator for PostgreSQL
Name:		%{sname}_%{pgmajorversion}
Version:	1.1.0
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
License:	Apache 2.0
URL:		https://github.com/percona/%{sname}
Source0:	https://github.com/percona/%{sname}/archive/refs/tags/%{version}.tar.gz

%if 0%{?suse_version} >= 1500
BuildRequires:	libopenssl-3-devel
%endif
%if 0%{?fedora} >= 43 || 0%{?rhel} >= 9 || 0%{?amzn}
BuildRequires:	openssl-devel
%endif
%if 0%{?fedora} && 0%{?fedora} <= 44 && !0%{?amzn}
BuildRequires:	openssl-devel-engine
%endif
BuildRequires:	gcc-c++ krb5-devel libcurl-devel
%if 0%{?suse_version} == 1500
BuildRequires:	gcc13-c++
%endif
BuildRequires:	postgresql%{pgmajorversion}-devel
Requires:	postgresql%{pgmajorversion}-server
%if 0%{?suse_version} >= 1500
BuildRequires:	libstdc++-devel
%else
BuildRequires:	libstdc++-static
%endif
%description
OAuth validator library for PostgreSQL 18.

NOTE: This library is still experimental and not intended for production use.

This library should support most providers that implement OIDC and provide a
valid JWT as an access token.


%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pg_oidc_validator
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
%if ( 0%{?fedora} || 0%{?rhel} >= 8 ) && !0%{?amzn}
BuildRequires:	llvm-devel >= 19.0 clang-devel >= 19.0
Requires:	llvm >= 19.0
%endif

%description llvmjit
This packages provides JIT support for pg_oidc_validator
%endif

%prep
%setup -q -n %{sname}-%{version}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} USE_PGXS=1 %{?_smp_mflags} %{with_llvm_arg} %{oidc_make_args} PG_CXXFLAGS="%{optflags}" COMPILER='%{oidc_cxx} $(CXXFLAGS)'

%install
%{__rm} -rf %{buildroot}

PATH=%{pginstdir}/bin:$PATH %{__make} USE_PGXS=1 %{?_smp_mflags} %{with_llvm_arg} install DESTDIR=%{buildroot} %{oidc_make_args} PG_CXXFLAGS="%{optflags}" COMPILER='%{oidc_cxx} $(CXXFLAGS)'


# Install README
%{__install} -d %{buildroot}%{pginstdir}/doc/extension/
%{__install} README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files
%defattr(644,root,root,755)
%license LICENSE.txt
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%{pginstdir}/lib/%{sname}.so

%if %llvm
%files llvmjit
 %{pginstdir}/lib/bitcode/%{sname}*.bc
 %{pginstdir}/lib/bitcode/%{sname}/src/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.0-8PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.0-7PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Tue Nov 10 2026 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-6PGDG
- Fix builds on Amazon Linux 2023: disable the llvmjit subpackage there,
  as clang 15 cannot build the bitcode (no -std=c++23, and it fails on
  GCC 11's <ranges> header with -std=c++2b).
- Fix OpenSSL dependency on SLES.
- Fix builds on SLES 15: build with GCC 13, as GCC 7 does not support
  -std=c++23, and point clang at GCC 13's libstdc++ for the bitcode.

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-5PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Thu Sep 10 2026 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-4PGDG
- Add missing BR

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.0-3PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Mon Aug 17 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.0-2PGDG
- Rebuild on RHEL 10.2 x86_64 because of package signing issue

* Fri Aug 14 2026 Devrim Gunduz <devrim@gunduz.org> - 1.1.0-1PGDG
- Update to 1.1.0

* Tue Aug 11 2026 Devrim Gunduz <devrim@gunduz.org> - 1.0.0-1PGDG
- Update to 1.0.0

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 0.2.0-2PGDG
- Add Amazon Linux 2023 support.

* Mon Jun 29 2026 - Devrim Gündüz <devrim@gunduz.org> 0.2.0-1PGDG
- Initial RPM packaging for PostgreSQL RPM Repository

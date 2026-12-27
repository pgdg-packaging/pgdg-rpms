%global sname	biscuit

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

Summary:	High-Performance Pattern Matching Index for PostgreSQL
Name:		%{sname}_%{pgmajorversion}
Version:	3.1.1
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
License:	MIT
URL:		https://github.com/crystallinecore/%{sname}/
Source0:	https://github.com/crystallinecore/%{sname}/archive/refs/tags/v%{version}.tar.gz
BuildRequires:	postgresql%{pgmajorversion}-devel
Requires:	postgresql%{pgmajorversion}-server

%description
Biscuit is a specialized PostgreSQL index access method (IAM) designed for
blazing-fast pattern matching on LIKE and ILIKE queries, with native support
for multi-column searches. It eliminates the recheck overhead of trigram
indexes while delivering significant performance improvements on wildcard-heavy
queries. It stands for Bitmap Indexed Searching with Comprehensive Union and
Intersection Techniques.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for biscuit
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
This package provides JIT support for biscuit
%endif

%prep
%setup -q -n Biscuit-%{version}

%build
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} INSTALL_PREFIX=%{buildroot} DESTDIR=%{buildroot} install

# Install README and howto file under PostgreSQL installation directory:
%{__install} -d %{buildroot}%{pginstdir}/doc/extension
%{__install} -m 644 README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%files
%defattr(-,root,root,-)
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%license LICENSE
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}*.sql
%{pginstdir}/share/extension/%{sname}.control
%if %llvm
%files llvmjit
    %{pginstdir}/lib/bitcode/%{sname}*.bc
    %{pginstdir}/lib/bitcode/%{sname}/src/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 3.1.1-3PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 3.1.1-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Thu Nov 19 2026 Devrim Gündüz <devrim@gunduz.org> - 3.1.1-1PGDG
- Update to 3.1.1 per changes described at:
  https://github.com/CrystallineCore/Biscuit/releases/tag/v3.1.0
  https://github.com/CrystallineCore/Biscuit/releases/tag/v3.1.1
  3.1.1 adds PostgreSQL 19 support.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/678

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 3.0.0-2PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Mon Aug 31 2026 Devrim Gunduz <devrim@gunduz.org> - 3.0.0-1PGDG
- Update to 3.0.0 per changes described at:
  https://github.com/CrystallineCore/Biscuit/releases/tag/v3.0.0

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 2.4.1-3PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 2.4.1-2PGDG
- Add Amazon Linux 2023 support.

* Tue Jun 30 2026 Devrim Gündüz <devrim@gunduz.org> - 2.4.1-1PGDG
- Update to 2.4.1 per changes described at:
  https://github.com/CrystallineCore/Biscuit/releases/tag/v2.4.1
- Remove patch0, now in upstream.

* Mon Jun 29 2026 Devrim Gündüz <devrim@gunduz.org> - 2.4.0-1PGDG
- Update to 2.4.0 per changes described at:
  https://github.com/CrystallineCore/Biscuit/releases/tag/v2.4.0
- Add a (temp) patch per https://github.com/CrystallineCore/Biscuit/issues/14

* Fri Jun 19 2026 Devrim Gündüz <devrim@gunduz.org> - 2.3.0-1PGDG
- Update to 2.3.0 per changes described at:
  https://github.com/CrystallineCore/Biscuit/releases/tag/v2.3.0

* Mon Jun 15 2026 Devrim Gündüz <devrim@gunduz.org> - 2.2.3-1PGDG
- Update to 2.2.3 per changes described at:
  https://github.com/CrystallineCore/Biscuit/releases/tag/v2.2.3

* Wed Jan 7 2026 Devrim Gündüz <devrim@gunduz.org> - 2.2.2-1PGDG
- Initial RPM packaging for the PostgreSQL RPM Repository.

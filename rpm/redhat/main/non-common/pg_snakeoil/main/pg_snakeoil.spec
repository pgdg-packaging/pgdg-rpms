%global sname pg_snakeoil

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

Summary:	The PostgreSQL Antivirus
Name:		%{sname}_%{pgmajorversion}
Version:	1.4
Release:	9PGDG%{?dist}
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
License:	BSD
Source0:	https://github.com/df7cb/%{sname}/archive/refs/tags/v%{version}.tar.gz
URL:		https://github.com/df7cb//%{sname}
BuildRequires:	postgresql%{pgmajorversion}-devel clamav-devel
Requires:	postgresql%{pgmajorversion}-server
%if 0%{?suse_version} >= 1500
# freshclam is in the clamav package on SUSE, which also pulls in libclamav:
Requires:	clamav
# clamav.h includes the OpenSSL headers, but clamav-devel does not require them:
BuildRequires:	libopenssl-3-devel
%endif
%if 0%{?amzn}
# Amazon Linux has the ClamAV version in the package names. This one also pulls
# in clamav1.4-lib. When switching to 1.5, require the clamav1.5 package, too:
# freshclam 1.5 needs /etc/certs/clamav.crt, which is in that package.
Requires:	clamav1.4-freshclam
%endif
%if ( 0%{?fedora} || 0%{?rhel} ) && !0%{?amzn}
Requires:	clamav-lib clamav-freshclam
%endif

%description
pg_snakeoil provides ClamAV scanning of all data in PostgreSQL in a way
that does not interfere with the proper functioning of PostgreSQL and
does not cause collateral damage or unnecessary downtimes.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pg_snakeoil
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
This package provides JIT support for pg_snakeoil
%endif

%prep
%setup -q -n %{sname}-%{version}

%build
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} install DESTDIR=%{buildroot}
# Install README and howto file under PostgreSQL installation directory:
%{__install} -d %{buildroot}%{pginstdir}/doc/extension
%{__install} -m 644 README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%files
%defattr(644,root,root,755)
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%files llvmjit
	%{pginstdir}/lib/bitcode/%{sname}*bc
	%{pginstdir}/lib/bitcode/%{sname}/%{sname}.bc
%endif

%changelog
* Mon Dec 28 2026 Devrim Gündüz <devrim@gunduz.org> - 1.4-9PGDG
- SLES: Require clamav instead of clamav-lib and clamav-freshclam. SUSE
  does not have packages with these names, so the package could not be
  installed.
- SLES: Add libopenssl-3-devel to BuildRequires, as clamav.h needs the
  OpenSSL headers. Fixes builds in a clean build root.
- Amazon Linux 2023: Require clamav1.4-freshclam instead of clamav-lib and
  clamav-freshclam. The package names have the ClamAV version there, so
  the package could not be installed.

* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.4-8PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.4-7PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.4-6PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.4-5PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.4-4PGDG
- Add Amazon Linux 2023 support.

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 1.4-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 1.4-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Mon Oct 7 2024 - Devrim Gündüz <devrim@gunduz.org> 1.4-1PGDG
- Initial RPM packaging for PostgreSQL RPM Repository

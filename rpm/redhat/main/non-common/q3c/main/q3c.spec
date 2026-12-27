%global sname q3c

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
Version:	2.0.6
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
Summary:	PostgreSQL extension used for indexing the sky
License:	GPLv2
URL:		https://github.com/segasai/%{sname}
Source0:	https://github.com/segasai/%{sname}/archive/refs/tags/v%{version}.tar.gz

BuildRequires:	postgresql%{pgmajorversion}-devel
Requires:	postgresql%{pgmajorversion}

%description
Q3C, an extension for PostgreSQL, is designed for the work with large
astronomical catalogues or any catalogs of objects on the sphere. This
extension allows a user to perform fast circular, elliptical or polygonal
searches on the sky as well as fast cross-matches.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for q3c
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
This package provides JIT support for q3c
%endif

%prep
%setup -q -n %{sname}-%{version}

%build
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} DESTDIR=%{buildroot} install
%{__mkdir} -p %{buildroot}%{pginstdir}/doc/extension
%{__mv} q3c.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md
%{__rm} -f %{buildroot}%{pginstdir}/doc/extension/q3c.md

%files
%defattr(644,root,root,755)
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%license COPYING
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}--*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%files llvmjit
    %{pginstdir}/lib/bitcode/%{sname}*.bc
    %{pginstdir}/lib/bitcode/%{sname}/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0.6-4PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0.6-3PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0.6-2PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Thu Nov 5 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0.6-1PGDG
- Update to 2.0.6 per changes described at:
  https://github.com/segasai/q3c/releases/tag/v2.0.6
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/538

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0.5-2PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Sun Aug 9 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0.5-1PGDG
* Update to 2.0.5 per changes described at:
  https://github.com/segasai/q3c/releases/tag/v2.0.5

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0.4-2PGDG
- Add Amazon Linux 2023 support.

* Tue Jul 14 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0.4-1PGDG
* Update to 2.0.4 per changes described at:
  https://github.com/segasai/q3c/releases/tag/v2.0.4

* Mon Jun 29 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0.3-2PGDG
- Rebuild because of a package signing issue on some platforms

* Tue Jun 16 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0.3-1PGDG
* Update to 2.0.3 per changes described at:
  https://github.com/segasai/q3c/releases/tag/v2.0.3

* Mon Feb 23 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0.2-1PGDG
* Update to 2.0.2 per changes described at:
  https://github.com/segasai/q3c/releases/tag/v2.0.2

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 2.0.1-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 2.0.1-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Mon Apr 14 2025 Devrim Gündüz <devrim@gunduz.org> 2.0.1-1PGDG
- Initial packaging for the PostgreSQL RPM repository

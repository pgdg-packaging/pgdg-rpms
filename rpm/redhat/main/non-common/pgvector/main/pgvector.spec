%global pname vector
%global sname pgvector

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

Name:		%{sname}_%{pgmajorversion}
# pgvector 1.0.0 dropped PostgreSQL 14 support:
%if 0%{?pgmajorversion} == 14
Version:	0.8.7
Release:	5PGDG%{?dist}
%else
Version:	1.0.0
Release:	3PGDG%{?dist}
%endif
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
Summary:	Open-source vector similarity search for Postgres
License:	PostgreSQL
URL:		https://github.com/%{sname}/%{sname}/
Source0:	https://github.com/%{sname}/%{sname}/archive/refs/tags/v%{version}.tar.gz

# 1.0.0 compiles for portability by default, so only 0.8.x needs this:
# https://github.com/pgvector/pgvector/pull/311
%if 0%{?pgmajorversion} == 14
Patch0:		pgvector-0.6.2-fixillegalinstructionrror.patch
%endif

BuildRequires:	postgresql%{pgmajorversion}-devel
Requires:	postgresql%{pgmajorversion}-server
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

%description
Open-source vector similarity search for Postgres.

Store your vectors with the rest of your data. Supports:

* exact and approximate nearest neighbor search
* single-precision, half-precision, binary, and sparse vectors
* L2 distance, inner product, cosine distance, L1 distance, Hamming distance,
  and Jaccard distance
* any language with a Postgres client

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pgvector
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
This package provides JIT support for pgvector
%endif

%prep
%setup -q -n %{sname}-%{version}
%if 0%{?pgmajorversion} == 14
%patch -P 0 -p0
%endif

%build
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} install DESTDIR=%{buildroot}

# Remove header file, we don't need it right now:
%{__rm} %{buildroot}%{pginstdir}/include/server/extension/%{pname}/%{pname}.h

%check
%if %runselftest
%pgdg_check_installcheck %{with_llvm_arg}
%endif

%files
%doc README.md
%license LICENSE
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension//%{pname}.control
%{pginstdir}/share/extension/%{pname}*sql
%dir %{pginstdir}/include/server/extension/vector/
%{pginstdir}/include/server/extension/vector/*.h

%if %llvm
%files llvmjit
   %{pginstdir}/lib/bitcode/%{pname}*.bc
   %{pginstdir}/lib/bitcode/%{pname}/src/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.0.0-3PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.0.0-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Tue Dec 8 2026 Devrim Gunduz <devrim@gunduz.org> - 1.0.0-1PGDG
- Update to 1.0.0 per changes described at:
  https://github.com/pgvector/pgvector/blob/v1.0.0/CHANGELOG.md
- PostgreSQL 14 stays on 0.8.7 (as 0.8.7-3PGDG), as 1.0.0 dropped its
  support.
- Apply the portability patch only to 0.8.7: 1.0.0 compiles for
  portability by default.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/842

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 0.8.7-2PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Fri Oct 2 2026 Devrim Gündüz <devrim@gunduz.org> - 0.8.7-1PGDG
- Update to 0.8.7 per changes described at:
  https://github.com/pgvector/pgvector/blob/v0.8.7/CHANGELOG.md
  Fixes CVE-2026-103484 (buffer overflow with IVFFlat index build), per
  https://github.com/pgvector/pgvector/issues/1036

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - 0.8.6-4PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 0.8.6-3PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 0.8.6-2PGDG
- Add Amazon Linux 2023 support.

* Thu Jul 30 2026 Devrim Gündüz <devrim@gunduz.org> - 0.8.6-1PGDG
- Update to 0.8.6

* Thu Jul 9 2026 Devrim Gündüz <devrim@gunduz.org> - 0.8.5-1PGDG
- Update to 0.8.5

* Wed Jul 1 2026 Devrim Gündüz <devrim@gunduz.org> - 0.8.4-1PGDG
- Update to 0.8.4

* Fri Jun 19 2026 Devrim Gündüz <devrim@gunduz.org> - 0.8.3-1PGDG
- Update to 0.8.3

* Thu Feb 26 2026 Devrim Gündüz <devrim@gunduz.org> - 0.8.2-1PGDG
- Update to 0.8.2

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 0.8.1-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 0.8.1-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Fri Sep 5 2025 Devrim Gündüz <devrim@gunduz.org> - 0.8.1-1PGDG
- Update to 0.8.1

* Sun Jan 19 2025 Devrim Gündüz <devrim@gunduz.org> - 0.8.0-2PGDG
- Update package description

* Fri Nov 1 2024 Devrim Gündüz <devrim@gunduz.org> - 0.8.0-1PGDG
- Update to 0.8.0

* Tue Aug 6 2024 Devrim Gündüz <devrim@gunduz.org> - 0.7.4-1PGDG
- Update to 0.7.4

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 0.7.3-2PGDG
- Update LLVM dependencies

* Mon Jul 22 2024 Devrim Gündüz <devrim@gunduz.org> - 0.7.3-1PGDG
- Update to 0.7.3
- Remove RHEL 7 support

* Sat Jun 15 2024 Devrim Gündüz <devrim@gunduz.org> - 0.7.2-1PGDG
- Update to 0.7.2

* Tue Jun 4 2024 Devrim Gündüz <devrim@gunduz.org> - 0.7.1-1PGDG
- Update to 0.7.1

* Thu May 2 2024 Devrim Gündüz <devrim@gunduz.org> - 0.7.0-2PGDG
- Add a patch from upstream to fix extension instsallation on RHEL 8.
  https://github.com/pgvector/pgvector/issues/538

* Tue Apr 30 2024 Devrim Gündüz <devrim@gunduz.org> - 0.7.0-1PGDG
- Update to 0.7.0

* Wed Apr 3 2024 Devrim Gündüz <devrim@gunduz.org> - 0.6.2-2PGDG
  Add a patch to solve "illegal instruction error". This patch will be removed
  in 0.7.0 per: https://github.com/pgvector/pgvector/pull/311

* Wed Mar 20 2024 Devrim Gündüz <devrim@gunduz.org> - 0.6.2-1PGDG
- Update to 0.6.2

* Mon Mar 4 2024 Devrim Gündüz <devrim@gunduz.org> - 0.6.1-1PGDG
- Update to 0.6.1

* Mon Jan 29 2024 Devrim Gündüz <devrim@gunduz.org> - 0.6.0-1PGDG
- Update to 0.6.0

* Wed Oct 11 2023 Devrim Gündüz <devrim@gunduz.org> - 0.5.1-1PGDG
- Update to 0.5.1

* Thu Aug 31 2023 Devrim Gündüz <devrim@gunduz.org> - 0.5.0-1PGDG
- Update to 0.5.0
- Add PGDG branding

* Tue Jun 13 2023 Devrim Gündüz <devrim@gunduz.org> - 0.4.4-1
- Update to 0.4.4

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 0.4.2-1.1
- Rebuild against LLVM 15 on SLES 15

* Tue May 23 2023 Devrim Gündüz <devrim@gunduz.org> - 0.4.2-1
- Update to 0.4.2

* Thu Mar 30 2023 Devrim Gündüz <devrim@gunduz.org> - 0.4.1-1
- Initial packaging for PostgreSQL YUM repository.



%global sname plpgsql_check

%{!?runselftest:%global runselftest 0}

%{!?llvm:%global llvm 0}

Name:		%{sname}_%{pgmajorversion}
Version:	2.12.2
Release:	2PGDG%{?dist}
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
Summary:	Additional tools for PL/pgSQL functions validation
License:	BSD
URL:		https://github.com/okbob/%{sname}
Source0:	https://github.com/okbob/%{sname}/archive/v%{version}.tar.gz

BuildRequires:	gcc
BuildRequires:	postgresql%{pgmajorversion}-devel meson
Requires:	postgresql%{pgmajorversion}
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
# The package is built with meson, but the tests are run with make
BuildRequires:	make
%endif

# llvmjit package is not built with meson:
Obsoletes:	%{sname}_%{pgmajorversion} < 2.8.5-2

%description
plpgsql_check is a PostgreSQL extension with functionality for direct
or indirect extra validation of functions in PL/pgSQL language. It verifies
a validity of SQL identifiers used in PL/pgSQL code. It also tries to identify
performance issues.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for plpgsql_check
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
This package provides JIT support for plpgsql_check
%endif

%prep
%setup -q -n %{sname}-%{version}

%build
export PATH=%{pginstdir}/bin:$PATH
# Unlike PGXS, the meson build does not use the CPPFLAGS of PostgreSQL. Without
# _GNU_SOURCE memmem() is declared implicitly on older compilers, which
# truncates the pointer it returns, and crashes the backend:
export CFLAGS="%{optflags} -D_GNU_SOURCE"
%{__install} -d build
%meson
%meson_build

%install
export PATH=%{pginstdir}/bin:$PATH
%meson_install

%check
%if %runselftest
# plpgsql_check_expr_walk needs a UTF-8 database, but the build environment
# may run with LANG=C (EL-8), which would make the test cluster SQL_ASCII.
export LC_ALL=C.UTF-8
%pgdg_check_installcheck
%endif

%files
%defattr(644,root,root,755)
%doc README.md
%license LICENSE
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}--*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%files llvmjit
    %{pginstdir}/lib/bitcode/%{sname}*.bc
    %{pginstdir}/lib/bitcode/%{sname}/src/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 2.12.2-2PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 2.12.2-1PGDG
- Update to 2.12.2 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.12.2
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/984
- Build with _GNU_SOURCE, to fix a crash when a function has the
  @plpgsql_check_options comment.

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.12.1-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Tue Dec 8 2026 Devrim Gunduz <devrim@gunduz.org> - 2.12.1-1PGDG
- Update to 2.12.1 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.12.1

* Tue Dec 8 2026 Devrim Gunduz <devrim@gunduz.org> - 2.12.0-1PGDG
- Update to 2.12.0 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.12.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/839

* Thu Dec 3 2026 Devrim Gunduz <devrim@gunduz.org> - 2.11.3-1PGDG
- Update to 2.11.3 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.11.2
  https://github.com/okbob/plpgsql_check/releases/tag/v2.11.3
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/805
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/806

* Mon Nov 23 2026 Devrim Gündüz <devrim@gunduz.org> - 2.11.1-1PGDG
- Update to 2.11.1 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.11.1

* Wed Nov 18 2026 Devrim Gündüz <devrim@gunduz.org> - 2.11.0-1PGDG
- Update to 2.11.0 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.11.0

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 2.10.16-2PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Mon Oct 26 2026 Devrim Gunduz <devrim@gunduz.org> - 2.10.16-1PGDG
- Update to 2.10.16 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.16

* Mon Oct 12 2026 Devrim Gunduz <devrim@gunduz.org> - 2.10.15-1PGDG
- Update to 2.10.15 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.15

* Sat Oct 10 2026 Devrim Gunduz <devrim@gunduz.org> - 2.10.14-1PGDG
- Update to 2.10.14 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.14
- Run the tests with LC_ALL=C.UTF-8: the new expr_walk test needs a UTF-8
  database.

* Wed Oct 07 2026 Devrim Gunduz <devrim@gunduz.org> - 2.10.13-1PGDG
- Update to 2.10.13 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.13

* Mon Oct 5 2026 Devrim Gunduz <devrim@gunduz.org> - 2.10.12-1PGDG
- Update to 2.10.12 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.12

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - 2.10.11-2PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Sun Sep 27 2026 Devrim Gunduz <devrim@gunduz.org> - 2.10.11-1PGDG
- Update to 2.10.11 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.11
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.10
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.9

* Thu Sep 10 2026 Devrim Gunduz <devrim@gunduz.org> - 2.10.7-2PGDG
- Add missing BR

* Sat Sep 5 2026 Devrim Gunduz <devrim@gunduz.org> - 2.10.7-1PGDG
- Update to 2.10.7 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.7
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.6
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.5

* Mon Aug 31 2026 Devrim Gunduz <devrim@gunduz.org> - 2.10.4-1PGDG
- Update to 2.10.4 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.4

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 2.10.3-2PGDG
- Add Amazon Linux 2023 support.

* Mon Jul 27 2026 Devrim Gündüz <devrim@gunduz.org> 2.10.3-1PGDG
- Update to 2.10.3 per changes described at
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.3

* Tue Jul 21 2026 Devrim Gündüz <devrim@gunduz.org> 2.10.2-1PGDG
- Update to 2.10.2 per changes described at
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.2

* Thu Jul 16 2026 Devrim Gündüz <devrim@gunduz.org> 2.10.1-1PGDG
- Update to 2.10.1 per changes described at
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.1

* Wed Jul 15 2026 Devrim Gündüz <devrim@gunduz.org> 2.10.0-1PGDG
- Update to 2.10.0 per changes described at
  https://github.com/okbob/plpgsql_check/releases/tag/v2.10.0

* Fri Jul 10 2026 Devrim Gündüz <devrim@gunduz.org> 2.9.3-1PGDG
- Update to 2.9.3 per changes described at
  https://github.com/okbob/plpgsql_check/releases/tag/v2.9.3

* Wed Jul 1 2026 Devrim Gündüz <devrim@gunduz.org> 2.9.2-1PGDG
- Update to 2.9.2 per changes described at
  https://github.com/okbob/plpgsql_check/releases/tag/v2.9.2

* Sun May 31 2026 Devrim Gündüz <devrim@gunduz.org> 2.9.1-1PGDG
- Update to 2.9.1 per changes described at
  https://github.com/okbob/plpgsql_check/releases/tag/v2.9.1
  https://github.com/okbob/plpgsql_check/releases/tag/v2.9.0

* Wed Feb 18 2026 Devrim Gündüz <devrim@gunduz.org> 2.8.11-1PGDG
- Update to 2.8.11 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.8.11

* Wed Feb 18 2026 Devrim Gündüz <devrim@gunduz.org> 2.8.10-1PGDG
- Update to 2.8.10 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.8.10
  https://github.com/okbob/plpgsql_check/releases/tag/v2.8.9

* Sat Feb 7 2026 Devrim Gündüz <devrim@gunduz.org> 2.8.8-1PGDG
- Update to 2.8.8 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.8.8

* Thu Feb 5 2026 Devrim Gündüz <devrim@gunduz.org> 2.8.7-1PGDG
- Update to 2.8.7 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.8.6
  https://github.com/okbob/plpgsql_check/releases/tag/v2.8.7

* Mon Feb 2 2026 Devrim Gündüz <devrim@gunduz.org> 2.8.5-2PGDG
- Switch to meson build

* Tue Dec 2 2025 Devrim Gündüz <devrim@gunduz.org> 2.8.5-1PGDG
- Update to 2.8.5 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.8.5

* Mon Nov 24 2025 Devrim Gündüz <devrim@gunduz.org> 2.8.4-1PGDG
- Update to 2.8.4 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.8.4

* Mon Oct 13 2025 Devrim Gündüz <devrim@gunduz.org> 2.8.3-1PGDG
- Update to 2.8.3 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.8.3

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 2.8.2-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 2.8.2-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Mon Jul 28 2025 Devrim Gündüz <devrim@gunduz.org> 2.8.2-1PGDG
- Update to 2.8.2 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.8.2

* Tue Apr 29 2025 Devrim Gündüz <devrim@gunduz.org> 2.8.1-1PGDG
- Update to 2.8.1 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.8.1

* Sat Mar 22 2025 Devrim Gündüz <devrim@gunduz.org> 2.8.0-1PGDG
- Update to 2.8.0 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.8.0

* Fri Feb 7 2025 Devrim Gündüz <devrim@gunduz.org> 2.7.15-1PGDG
- Update to 2.7.15 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.15

* Wed Feb 5 2025 Devrim Gündüz <devrim@gunduz.org> 2.7.14-1PGDG
- Update to 2.7.14 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.14
- Update LLVM dependencies.

* Tue Oct 15 2024 Devrim Gündüz <devrim@gunduz.org> 2.7.12-1PGDG
- Update to 2.7.12 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.12

* Mon Sep 16 2024 Devrim Gündüz <devrim@gunduz.org> 2.7.11-1PGDG
- Update to 2.7.11 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.11

* Mon Sep 16 2024 Devrim Gündüz <devrim@gunduz.org> 2.7.10-1PGDG
- Update to 2.7.10 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.10

* Mon Sep 2 2024 Devrim Gündüz <devrim@gunduz.org> 2.7.9-1PGDG
- Update to 2.7.9 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.9

* Tue Aug 6 2024 Devrim Gündüz <devrim@gunduz.org> 2.7.8-1PGDG
- Update to 2.7.8 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.8

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> 2.7.7-2PGDG
- Update LLVM dependencies
- Fix changelog date
- Remove RHEL 7 support

* Tue Jun 25 2024 Devrim Gündüz <devrim@gunduz.org> 2.7.7-1PGDG
- Update to 2.7.7 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.7

* Thu Jun 6 2024 Devrim Gündüz <devrim@gunduz.org> 2.7.6-1PGDG
- Update to 2.7.6 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.6

* Sun Mar 31 2024 Devrim Gündüz <devrim@gunduz.org> 2.7.5-1PGDG
- Update to 2.7.5 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.5

* Fri Mar 15 2024 Devrim Gündüz <devrim@gunduz.org> 2.7.4-1PGDG
- Update to 2.7.4 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.4

* Tue Mar 12 2024 Devrim Gündüz <devrim@gunduz.org> 2.7.3-1PGDG
- Update to 2.7.3 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.3

* Mon Feb 26 2024 Devrim Gündüz <devrim@gunduz.org> 2.7.2-2PGDG
- Enable -debug* subpackages

* Tue Jan 23 2024 Devrim Gündüz <devrim@gunduz.org> 2.7.2-1PGDG
- Update to 2.7.2 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.2

* Thu Dec 21 2023 Devrim Gündüz <devrim@gunduz.org> 2.7.1-1PGDG
- Update to 2.7.1 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.1

* Wed Dec 6 2023 Devrim Gündüz <devrim@gunduz.org> 2.7.0-1PGDG
- Update to 2.7.0 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.7.0

* Tue Nov 28 2023 Devrim Gündüz <devrim@gunduz.org> 2.6.2-1PGDG
- Update to 2.6.2 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.6.2

* Sun Nov 5 2023 Devrim Gündüz <devrim@gunduz.org> 2.6.1-1PGDG
- Update to 2.6.1 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.6.1

* Wed Nov 1 2023 Devrim Gündüz <devrim@gunduz.org> 2.6.0-1PGDG
- Update to 2.6.0 per changes described at:
  https://github.com/okbob/plpgsql_check/releases/tag/v2.6.0

* Thu Oct 5 2023 Devrim Gündüz <devrim@gunduz.org> 2.5.3-1PGDG
- Update to 2.5.3

* Sat Sep 16 2023 Devrim Gündüz <devrim@gunduz.org> 2.5.1-1PGDG
- Update to 2.5.1

* Wed Sep 13 2023 Devrim Gündüz <devrim@gunduz.org> 2.5.0-1PGDG
- Update to 2.5.0

* Mon Aug 21 2023 Devrim Gündüz <devrim@gunduz.org> 2.4.0-2PGDG
- Remove RHEL 6 bits
- Fix rpmlint warnings

* Thu Aug 10 2023 Devrim Gündüz <devrim@gunduz.org> 2.4.0-1PGDG
- Update to 2.4.0
- Add PGDG branding

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 2.3.4-1.1
- Rebuild against LLVM 15 on SLES 15

* Tue Apr 18 2023 Devrim Gündüz <devrim@gunduz.org> 2.3.4-1
- Update to 2.3.4

* Sun Mar 12 2023 Devrim Gündüz <devrim@gunduz.org> 2.3.3-1
- Update to 2.3.3

* Wed Mar 1 2023 Devrim Gündüz <devrim@gunduz.org> 2.3.2-1
- Update to 2.3.2

* Tue Feb 21 2023 Devrim Gündüz <devrim@gunduz.org> 2.3.1-1
- Update to 2.3.1

* Wed Jan 11 2023 Devrim Gündüz <devrim@gunduz.org> 2.3.0-1
- Update to 2.3.0

* Thu Dec 22 2022 Devrim Gündüz <devrim@gunduz.org> 2.2.6-1
- Update to 2.2.6

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 2.2.5-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Tue Nov 29 2022 Devrim Gündüz <devrim@gunduz.org> 2.2.5-1
- Update to 2.2.5

* Tue Nov 22 2022 Devrim Gündüz <devrim@gunduz.org> 2.2.4-1
- Update to 2.2.4

* Mon Oct 24 2022 Devrim Gündüz <devrim@gunduz.org> 2.2.3-1
- Update to 2.2.3

* Thu Oct 6 2022 Devrim Gündüz <devrim@gunduz.org> 2.2.2-1
- Update to 2.2.2

* Mon Sep 26 2022 Devrim Gündüz <devrim@gunduz.org> 2.2.1-1
- Update to 2.2.1

* Wed Sep 7 2022 Devrim Gündüz <devrim@gunduz.org> 2.1.10-1
- Update to 2.1.10

* Mon Jul 25 2022 Devrim Gündüz <devrim@gunduz.org> 2.1.8-1
- Update to 2.1.8

* Sat Jun 4 2022 Devrim Gündüz <devrim@gunduz.org> 2.1.7-2
- Attempt to fix RHEL 8 - ppc64le builds.

* Sat Jun 4 2022 Devrim Gündüz <devrim@gunduz.org> 2.1.7-1
- Update to 2.1.7

* Sun May 8 2022 Devrim Gündüz <devrim@gunduz.org> 2.1.5-1
- Update to 2.1.5

* Thu May 5 2022 Devrim Gündüz <devrim@gunduz.org> 2.1.4-1
- Update to 2.1.4

* Thu Apr 7 2022 Devrim Gündüz <devrim@gunduz.org> 2.1.3-1
- Update to 2.1.3

* Tue Feb 1 2022 Devrim Gündüz <devrim@gunduz.org> 2.1.2-1
- Update to 2.1.2

* Tue Jan 4 2022 Devrim Gündüz <devrim@gunduz.org> 2.1.1-1
- Update to 2.1.1

* Thu Nov 4 2021 Devrim Gündüz <devrim@gunduz.org> 2.0.5-2
- Rebuild against LLVM 11 on SLES 15.
- Make sure that LLVM dependency versions are the same as
  PostgreSQL.

* Tue Oct 19 2021 Devrim Gündüz <devrim@gunduz.org> 2.0.5-1
- Update to 2.0.5

* Thu Sep 30 2021 Devrim Gündüz <devrim@gunduz.org> 2.0.3-1
- Update to 2.0.3

* Mon Jul 26 2021 Devrim Gündüz <devrim@gunduz.org> 1.17.1-1
- Update to 1.17.1

* Mon Jun 21 2021 Devrim Gündüz <devrim@gunduz.org> 1.17.0-1
- Update to 1.17.0

* Thu Mar 11 2021 Devrim Gündüz <devrim@gunduz.org> 1.16.0-1
- Update to 1.16.0

* Thu Feb 11 2021 Devrim Gündüz <devrim@gunduz.org> 1.15.3-2
- Split llvmjit into separate package

* Tue Feb 9 2021 Devrim Gündüz <devrim@gunduz.org> 1.15.3-1
- Update to 1.15.3

* Fri Feb 5 2021 Devrim Gündüz <devrim@gunduz.org> 1.15.2-1
- Update to 1.15.2

* Wed Jan 27 2021 Devrim Gündüz <devrim@gunduz.org> 1.15.1-2
- export PATH for pg_config, to get rid of patches.

* Tue Dec 22 2020 Devrim Gündüz <devrim@gunduz.org> 1.15.1-1
- Update to 1.15.1

* Wed Aug 19 2020 Devrim Gündüz <devrim@gunduz.org> 1.13.1-1
- Update to 1.13.1

* Wed Jul 29 2020 Devrim Gündüz <devrim@gunduz.org> 1.11.4-1
- Update to 1.11.4

* Wed May 13 2020 Devrim Gündüz <devrim@gunduz.org> 1.9.2-1
- Update to 1.9.2

* Tue Mar 31 2020 Devrim Gündüz <devrim@gunduz.org> 1.9.0-1
- Update to 1.9.0
- Switch to pgdg-srpm-macros

* Fri Jan 31 2020 Devrim Gündüz <devrim@gunduz.org> 1.8.2-1
- Update to 1.8.2

* Thu Sep 26 2019 Devrim Gündüz <devrim@gunduz.org>
- Rebuild for PostgreSQL 12

* Tue Sep 24 2019 Devrim Gündüz <devrim@gunduz.org> 1.7.6-1
- Update to 1.7.6

* Thu Aug 15 2019 Devrim Gündüz <devrim@gunduz.org> 1.7.4-1
- Update to 1.7.4

* Wed Jul 24 2019 Devrim Gündüz <devrim@gunduz.org> 1.7.3-1
- Update to 1.7.3

* Fri Apr 26 2019 Devrim Gündüz <devrim@gunduz.org> 1.7.1-1
- Update to 1.7.1

* Tue Jan 1 2019 Devrim Gündüz <devrim@gunduz.org> 1.4.2-1
- Update to 1.4.2

* Mon Oct 15 2018 Devrim Gündüz <devrim@gunduz.org> - 1.2.3-1.1
- Rebuild against PostgreSQL 11.0

* Tue Jun 19 2018 - Devrim Gündüz <devrim@gunduz.org> 1.2.3-1
- Update to 1.2.3

* Fri Sep 15 2017 - Devrim Gündüz <devrim@gunduz.org> 1.2.1-1
- Update to 1.2.1, per #2711

* Thu Jun 1 2017 - Devrim Gündüz <devrim@gunduz.org> 1.2.0-1
- Update to 1.2.0

* Sat Sep 17 2016 - Devrim Gündüz <devrim@gunduz.org> 1.0.6-1
- Update to 1.0.6

* Wed Jun 8 2016 - Devrim Gündüz <devrim@gunduz.org> 1.0.5-1
- Update to 1.0.5

* Tue Jan 26 2016 - Devrim Gündüz <devrim@gunduz.org> 1.0.4-1
- Update to 1.0.4

* Mon Jul 13 2015 - Devrim Gündüz <devrim@gunduz.org> 1.0.2-1
- Update to 1.0.2

* Tue Jan 20 2015 - Devrim Gündüz <devrim@gunduz.org> 0.9.3-1
- Update to 0.9.3

* Mon Aug 25 2014 - Pavel STEHULE <pavel.stehule@gmail.com> 0.9.2-1
- Initial packaging

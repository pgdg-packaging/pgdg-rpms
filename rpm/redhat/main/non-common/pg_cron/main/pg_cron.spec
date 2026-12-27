%global sname pg_cron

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

Summary:	Run periodic jobs in PostgreSQL
Name:		%{sname}_%{pgmajorversion}
Version:	1.6.8
Release:	6PGDG%{dist}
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
Source0:	https://github.com/citusdata/%{sname}/archive/v%{version}.tar.gz
URL:		https://github.com/citusdata/%{sname}
BuildRequires:	postgresql%{pgmajorversion}-devel libxml2-devel
Requires:	postgresql%{pgmajorversion}-server
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif
Requires(post):	%{_sbindir}/update-alternatives
Requires(postun):	%{_sbindir}/update-alternatives

%if 0%{?suse_version} >= 1500
Requires:	libopenssl3
BuildRequires:	libopenssl-3-devel openldap2-devel
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8 || 0%{?amzn}
Requires:	openssl-libs >= 1.1.1k
BuildRequires:	openssl-devel openldap-devel
%endif

%description
pg_cron is a simple cron-based job scheduler for PostgreSQL
that runs inside the database as an extension. It uses the
same syntax as regular cron, but it allows you to schedule
PostgreSQL commands directly from the database.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pg_cron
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
This package provides JIT support for pg_cron
%endif

%prep
%setup -q -n %{sname}-%{version}

%build
PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
PATH=%{pginstdir}/bin/:$PATH %make_install %{with_llvm_arg}
# Install documentation with a better name:
%{__mkdir} -p %{buildroot}%{pginstdir}/doc/extension
%{__cp} README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%check
%if %runselftest
# pg_cron's installcheck runs the tests in a temporary instance of its own,
# with pg_cron preloaded, so there is no need to start a server here.
%pgdg_check_init
pgdg_installcheck %{with_llvm_arg}
%endif

%files
%defattr(-,root,root,-)
%doc CHANGELOG.md
%license LICENSE
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}-*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%files llvmjit
   %{pginstdir}/lib/bitcode/%{sname}*.bc
   %{pginstdir}/lib/bitcode/%{sname}/src/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.6.8-6PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.6.8-5PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.6.8-4PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Tue Sep 29 2026 Devrim Gündüz <devrim@gunduz.org> - 1.6.8-3PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Thu Sep 10 2026 Devrim Gündüz <devrim@gunduz.org> - 1.6.8-2PGDG
- Rebuild on AL 2023 because of a signature issue.

* Wed Sep 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.6.8-1PGDG
- Update to 1.6.8, per changes described at:
  https://github.com/citusdata/pg_cron/releases/tag/v1.6.8

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.6.7-8PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Mon Aug 24 2026 Devrim Gunduz <devrim@gunduz.org> - 1.6.7-7PGDG
- Fix OpenSSL dependency for Amazon Linux 2023

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.6.7-6PGDG
- Add Amazon Linux 2023 support.

* Wed Mar 11 2026 John K. Harvey <john.harvey@snowflake.com> - 1.6.7-5PGDG
- Adjust license type to match source code

* Wed Nov 5 2025 Devrim Gündüz <devrim@gunduz.org> - 1.6.7-4PGDG
- Rebuild against OpenSSL 3 on SLES 15

* Tue Oct 7 2025 Devrim Gündüz <devrim@gunduz.org> - 1.6.7-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 1.6.7-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Thu Sep 4 2025 Devrim Gündüz <devrim@gunduz.org> - 1.6.7-1PGDG
- Update to 1.6.7, per changes described at:
  https://github.com/citusdata/pg_cron/releases/tag/v1.6.7
  https://github.com/citusdata/pg_cron/releases/tag/v1.6.6

* Thu Dec 12 2024 Devrim Gündüz <devrim@gunduz.org> - 1.6.5-1PGDG
- Update to 1.6.5, per changes described at:
  https://github.com/citusdata/pg_cron/releases/tag/v1.6.5
- Remove SLES 12 bits and also update LLVM dependencies.

* Fri Aug 16 2024 Devrim Gündüz <devrim@gunduz.org> - 1.6.4-1PGDG
- Update to 1.6.4, per changes described at:
  https://github.com/citusdata/pg_cron/releases/tag/v1.6.4

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 1.6.3-1PGDG
- Update to 1.6.3, per changes described at:
  https://github.com/citusdata/pg_cron/releases/tag/v1.6.3
- Update LLVM dependencies
- Remove RHEL 7 support

* Tue Oct 24 2023 Devrim Gündüz <devrim@gunduz.org> - 1.6.2-1PGDG
- Update to 1.6.2, per changes described at:
  https://github.com/citusdata/pg_cron/releases/tag/v1.6.2

* Wed Oct 18 2023 Devrim Gündüz <devrim@gunduz.org> - 1.6.1-1PGDG
- Update to 1.6.1, per changes described at:
  https://github.com/citusdata/pg_cron/releases/tag/v1.6.1

* Fri Sep 8 2023 Devrim Gündüz <devrim@gunduz.org> - 1.6.0-1PGDG
- Update to 1.6.0, per changes described at:
  https://github.com/citusdata/pg_cron/releases/tag/v1.6.0
- Add PGDG branding

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 1.5.2-1.1
- Rebuild against LLVM 15 on SLES 15

* Mon Apr 10 2023 Devrim Gündüz <devrim@gunduz.org> - 1.5.2-1
- Update to 1.5.2, per changes described at:
  https://github.com/citusdata/pg_cron/releases/tag/v1.5.2

* Mon Feb 27 2023 Devrim Gündüz <devrim@gunduz.org> - 1.5.1-1
- Update to 1.5.1, per changes described at:
  https://github.com/citusdata/pg_cron/releases/tag/v1.5.0
  and
  https://github.com/citusdata/pg_cron/releases/tag/v1.5.1

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 1.4.2-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Tue Aug 23 2022 Devrim Gündüz <devrim@gunduz.org> - 1.4.2-1
- Update to 1.4.2
- Add a (temp) patch to fix builds on Fedora 36, per
  https://github.com/citusdata/pg_cron/issues/187

* Sat Oct 16 2021 Devrim Gündüz <devrim@gunduz.org> - 1.4.1-2
- Fix SLES dependencies, per report from Tiago ANASTACIO.

* Mon Sep 27 2021 Devrim Gündüz <devrim@gunduz.org> - 1.4.1-1
- Update to 1.4.1

* Wed May 26 2021 Devrim Gündüz <devrim@gunduz.org> - 1.3.1-2
- Remove pgxs patches, and export PATH instead.

* Thu Apr 22 2021 Devrim Gündüz <devrim@gunduz.org> - 1.3.1-1
- Update to 1.3.1

* Thu Oct 8 2020 Devrim Gündüz <devrim@gunduz.org> - 1.3.0-1
- Update to 1.3.0

* Thu Sep 26 2019 Devrim Gündüz <devrim@gunduz.org> - 1.2.0-1.1
- Rebuild for PostgreSQL 12

* Fri Sep 6 2019 Devrim Gündüz <devrim@gunduz.org> 1.2.0-1
- Update to 1.2.0

* Tue Apr 16 2019 Devrim Gündüz <devrim@gunduz.org> 1.1.4-1
- Update to 1.1.4

* Wed Feb 13 2019 Devrim Gündüz <devrim@gunduz.org> 1.1.3-2
- Rebuild against PostgreSQL 11.2

* Tue Feb 5 2019 Devrim Gündüz <devrim@gunduz.org> 1.1.3-1
- Initial RPM packaging for PostgreSQL RPM Repository,

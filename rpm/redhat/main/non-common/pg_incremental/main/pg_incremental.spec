%global sname	pg_incremental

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


Summary:	Incremental Data Processing in PostgreSQL
Name:		%{sname}_%{pgmajorversion}
Version:	1.6.1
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
Group:		Applications/Databases
URL:		https://github.com/CrunchyData/%{sname}
Source0:	https://github.com/CrunchyData/%{sname}/archive/refs/tags/v%{version}.tar.gz
BuildRequires:	postgresql%{pgmajorversion}-devel
Requires:	postgresql%{pgmajorversion}-server pg_cron_%{pgmajorversion}
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
BuildRequires:	pg_cron_%{pgmajorversion}
%endif

%description
pg_incremental is a simple extension that helps you do fast, reliable,
incremental batch processing in PostgreSQL.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pg_incremental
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
This package provides JIT support for pg_incremental
%endif

%prep
%setup -q -n %{sname}-%{version}

%build
%{__make} PG_CONFIG=%{pginstdir}/bin/pg_config USE_PGXS=1 %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
%{__make} PG_CONFIG=%{pginstdir}/bin/pg_config USE_PGXS=1 %{?_smp_mflags} %{with_llvm_arg} DESTDIR=%{buildroot} install
%{__mkdir} -p %{buildroot}%{pginstdir}/doc/extension
%{__mv} README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%check
%if %runselftest
# pg_incremental needs pg_cron, which has to be preloaded and can only be
# created in cron.database_name.
%pgdg_check_init
pgdg_check_start main "shared_preload_libraries = 'pg_cron'" \
	"cron.database_name = 'contrib_regression'"
pgdg_installcheck %{with_llvm_arg}
%endif

%files
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%license LICENSE
%defattr(-,root,root,-)
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}*.sql
%{pginstdir}/share/extension/%{sname}*.control

%if %llvm
%files llvmjit
    %{pginstdir}/lib/bitcode/%{sname}*.bc
    %{pginstdir}/lib/bitcode/%{sname}/src/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.6.1-4PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.6.1-3PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.6.1-2PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 1.6.1-1PGDG
- Update to 1.6.1 per changes described at:
  https://github.com/CrunchyData/pg_incremental/releases/tag/v1.6.1
  https://github.com/CrunchyData/pg_incremental/releases/tag/v1.6.0

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - 1.5.0-2PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Mon Aug 31 2026 Devrim Gunduz <devrim@gunduz.org> - 1.5.0-1PGDG
- Update to 1.5.0 per changes described at:
  https://github.com/CrunchyData/pg_incremental/releases/tag/v1.5.0
  https://github.com/CrunchyData/pg_incremental/releases/tag/v1.4.1
  https://github.com/CrunchyData/pg_incremental/releases/tag/v1.3.0
  https://github.com/CrunchyData/pg_incremental/releases/tag/v1.2.0
  https://github.com/CrunchyData/pg_incremental/releases/tag/v1.1.1
  https://github.com/CrunchyData/pg_incremental/releases/tag/v1.1.0
  https://github.com/CrunchyData/pg_incremental/releases/tag/v1.0.1

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.0.0-5PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.0.0-4PGDG
- Add Amazon Linux 2023 support.

* Tue Oct 7 2025 Devrim Gündüz <devrim@gunduz.org> - 1.0.0-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 1.0.0-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Thu Jan 9 2025 - Devrim Gündüz <devrim@gunduz.org> - 1.0.0-1PGDG
- Initial RPM packaging for the PostgreSQL RPM repository.

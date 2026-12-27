%global sname	pg_dbms_job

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

Summary:	PostgreSQL extension to schedules and manages jobs in a job queue similar to Oracle DBMS_JOB package
Name:		%{sname}_%{pgmajorversion}
Version:	2.2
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
License:	PostgreSQL
Source0:	https://github.com/HexaCluster/%{sname}/archive/refs/tags/v%{version}.tar.gz
Patch0:		%{sname}-include.patch
URL:		https://github.com/HexaCluster/%{sname}/
BuildRequires:	postgresql%{pgmajorversion}-devel make
Requires:	postgresql%{pgmajorversion}-server

%description
This PostgreSQL extension provided full compatibility with the DBMS_JOB
Oracle module.

It allows to manage scheduled jobs from a job queue or to execute immediately
jobs asynchronously. A job definition consist on a code to execute, the next
date of execution and how often the job is to be run. A job runs a SQL
command, plpgsql code or an existing stored procedure.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pg_dbms.job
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
This package provides JIT support for pg_dbms.job
%endif

%prep
%setup -q -n %{sname}-%{version}
%patch -P 0 -p0

%build

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} PG_CPPFLAGS=-I%{pginstdir}/include INSTALL_PREFIX=%{buildroot} DESTDIR=%{buildroot} install

# Install README and howto file under PostgreSQL installation directory:
%{__install} -d %{buildroot}%{pginstdir}/doc/extension
%{__install} -m 644 README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md
%{__rm} -f %{buildroot}%{pginstdir}/doc/extension/README.md

%files
%defattr(-,root,root,-)
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%license LICENSE
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%files llvmjit
    %{pginstdir}/lib/bitcode/%{sname}.index.bc
    %{pginstdir}/lib/bitcode/%{sname}/%{sname}.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 2.2-3PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.2-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Thu Dec 24 2026 Devrim Gunduz <devrim@gunduz.org> - 2.2-1PGDG
- Update to 2.2 per changes described at:
  https://github.com/HexaCluster/pg_dbms_job/releases/tag/v2.2
  This is a security release. PostgreSQL must be restarted after the update.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/969

* Sun Dec 6 2026 Devrim Gunduz <devrim@gunduz.org> - 2.1-1PGDG
- Update to 2.1 per changes described at:
  https://github.com/HexaCluster/pg_dbms_job/releases/tag/v2.1
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/819

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0-6PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Sat Sep 12 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0-5PGDG
- Pass PG_CPPFLAGS=-I%{pginstdir}/include to make to fix builds.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0-4PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0-3PGDG
- Add Amazon Linux 2023 support.

* Tue Jul 28 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0-2PGDG
- Update URLs

* Sun Apr 19 2026 Devrim Gunduz <devrim@gunduz.org> - 2.0-1PGDG
- Update to 2.0 per changes described at:
  https://github.com/HexaCluster/pg_dbms_job/releases/tag/v2.0

* Tue Feb 25 2025 Devrim Gunduz <devrim@gunduz.org> - 1.5-5PGDG
- Add missing BRs and Requires.

* Mon Jan 13 2025 Devrim Gunduz <devrim@gunduz.org> - 1.5-4PGDG
- Fix location of README file name and path.

* Fri Sep 8 2023 Devrim Gunduz <devrim@gunduz.org> - 1.5-3PGDG
- Add PGDG branding

* Mon Apr 24 2023 Devrim Gunduz <devrim@gunduz.org> - 1.5-2.1
- Modernise %%patch usage, which has been deprecated in Fedora 38

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 1.5-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Sun Oct 2 2022 Devrim Gündüz <devrim@gunduz.org> - 1.5-1
- Update to 1.5

* Fri May 6 2022 Devrim Gündüz <devrim@gunduz.org> - 1.4.0-1
- Update to 1.4.0

* Fri May 6 2022 Devrim Gündüz <devrim@gunduz.org> - 1.2.0-1
- Initial RPM packaging for the PostgreSQL RPM Repository.

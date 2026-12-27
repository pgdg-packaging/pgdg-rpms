%global sname	rum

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

Summary:	RUM access method - inverted index with additional information in posting lists
Name:		%{sname}_%{pgmajorversion}
Version:	1.3.15
Release:	5PGDG%{?dist}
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
Source0:	https://github.com/postgrespro/%{sname}/archive/%{version}.tar.gz
URL:		https://github.com/postgrespro/%{sname}/
BuildRequires:	postgresql%{pgmajorversion}-devel postgresql%{pgmajorversion}
# rum includes utils/probes.h, which needs sys/sdt.h when the server was
# built with dtrace support
BuildRequires:	systemtap-sdt-devel
Requires:	postgresql%{pgmajorversion}
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
# prove and IPC::Run, for the TAP tests
BuildRequires:	perl(Test::Harness) perl(IPC::Run)
%endif

%description
The rum module provides access method to work with RUM index.
It is based on the GIN access methods code.

%package devel
Summary:	RUM access method development header files
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description devel
This package includes the development headers for the rum extension.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for rum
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
This package provides JIT support for rum
%endif

%prep
%setup -q -n %{sname}-%{version}
# The "Select using incorrect operator class" query of the rum_validate test
# passes a rum_distance_query (a composite type) where the deliberately broken
# operator class expects a tsquery. The result was never defined, and since
# the composite type versioning of the November 2026 minor releases
# (CVE-2026-6460) it fails with "unrecognized operator". Remove only that
# query; the rest of rum_validate still runs:
sed -i '/^-- PGPRO-1175: Select using incorrect operator class$/,/^$/d' \
	sql/rum_validate.sql expected/rum_validate.out
if grep -q 'Select using incorrect operator class' sql/rum_validate.sql expected/rum_validate.out; then
	echo 'rum_validate: removing the PGPRO-1175 query failed'; exit 1
fi

%build
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
%{__install} -d %{buildroot}%{pginstdir}/include/server
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} DESTDIR=%{buildroot} install
# Install devel files manually:
%{__install} -m 644 src/rum.h src/rumsort.h %{buildroot}%{pginstdir}/include/server/
# Install README and howto file under PostgreSQL installation directory:
%{__install} -d %{buildroot}%{pginstdir}/doc/extension
%{__install} -m 644 README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md
%{__rm} -f %{buildroot}%{pginstdir}/doc/extension/README.md

%check
%if %runselftest
%pgdg_check_installcheck %{with_llvm_arg}
%endif

%files
%defattr(-,root,root,-)
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%files llvmjit
  %{pginstdir}/lib/bitcode/%{sname}*.bc
  %{pginstdir}/lib/bitcode/%{sname}/src/*.bc
%endif

%files devel
%defattr(-,root,root,-)
%{pginstdir}/include/server/rum*.h

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.3.15-5PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.3.15-4PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.3.15-3PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).
- Remove the "Select using incorrect operator class" query from the
  rum_validate test. It never had a defined result, and fails with
  "unrecognized operator" since the composite type versioning of the
  November 2026 minor releases (CVE-2026-6460).

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - 1.3.15-2PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.
- Add systemtap-sdt-devel to BuildRequires: the build failed against
  PostgreSQL 14 and 15 with "sys/sdt.h: No such file or directory".

* Mon Aug 31 2026 Devrim Gunduz <devrim@gunduz.org> - 1.3.15-1PGDG
- Update to 1.3.15 per changes described at:
  https://github.com/postgrespro/rum/releases/tag/1.3.15

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.3.14-6PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.3.14-5PGDG
- Add Amazon Linux 2023 support.

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 1.3.14-4PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 1.3.14-3PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Thu Mar 13 2025 Devrim Gunduz <devrim@gunduz.org> - 1.3.14-2PGDG
- Remove irrelevant dependency from -devel subpackage.
- Remove redundant BR

* Thu Oct 10 2024 Devrim Gunduz <devrim@gunduz.org> - 1.3.14-1PGDG
- Update to 1.3.14 per changes described at:
  https://github.com/postgrespro/rum/releases/tag/1.3.14

* Mon Jul 29 2024 Devrim Gunduz <devrim@gunduz.org> - 1.3.13-4PGDG
- Update LLVM dependencies

* Mon Feb 26 2024 Devrim Gunduz <devrim@gunduz.org> - 1.3.13-3PGDG
- Add PGDG brandign

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 1.3.13-2.1
- Rebuild against LLVM 15 on SLES 15

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 1.3.13-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Mon Oct 10 2022 Devrim Gündüz <devrim@gunduz.org> 1.3.13-1
- Update to 1.3.13
- Split llvm into its own subpackage.

* Tue Jun 14 2022 Devrim Gündüz <devrim@gunduz.org> 1.3.11-1
- Update to 1.3.11

* Fri Jun 11 2021 Devrim Gündüz <devrim@gunduz.org> 1.3.8-1
- Update to 1.3.8

* Wed Jun 2 2021 Devrim Gündüz <devrim@gunduz.org> 1.3.7-2
- Remove pgxs patches, and export PATH instead.

* Wed Oct 21 2020 Devrim Gündüz <devrim@gunduz.org> 1.3.7-1
- Update to 1.3.7

* Wed Apr 1 2020 Devrim Gündüz <devrim@gunduz.org> 1.3.1-2
- Add missing BR and Requires
- Switch to pgdg-srpm-macros
- Fix rpmlint warning

* Wed Feb 13 2019 Devrim Gündüz <devrim@gunduz.org> 1.3.1-1
- Update to 1.3.1

* Mon Oct 15 2018 Devrim Gündüz <devrim@gunduz.org> 1.2.1-2
- Rebuild against PostgreSQL 11.0

* Tue Jul 3 2018 - Devrim Gündüz <devrim@gunduz.org> 1.2.1-1
- Update to 1.2.1

* Thu Oct 5 2017 - Devrim Gündüz <devrim@gunduz.org> 1.1.0-1
- Update to 1.1.0

* Thu Oct 27 2016 - Devrim Gündüz <devrim@gunduz.org> 1.0.0-1
- Update to 1.0.0

* Fri Oct 21 2016 - Devrim Gündüz <devrim@gunduz.org> 0.0.4-1
- Initial RPM packaging for PostgreSQL RPM Repository

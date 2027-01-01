%pgdg_python3_setup

%global sname multicorn2
%global pname multicorn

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

%if 0%{?rhel} && 0%{?rhel} <= 10
# The RHEL 8 macro needs distutils, which python3.12 only has with setuptools:
%global	python3_sitearch %{_libdir}/python3.12/site-packages
%endif
%if 0%{?suse_version} == 1500
# The SUSE macro points to the default python3 (3.6):
%global	python3_sitearch %{_libdir}/python3.11/site-packages
%endif
%if 0%{?suse_version} >= 1600
# python313-devel does not pull in the macros that define this:
%global	python3_sitearch %{_libdir}/python3.13/site-packages
%endif

%{expand: %%global pyver %(echo `%{__python3} -c "import sys; sys.stdout.write(sys.version[:4])"`)}

Summary:	Multicorn Python bindings for Postgres FDW
Name:		%{sname}_%{pgmajorversion}
Version:	3.2
Release:	15PGDG%{?dist}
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
# The upstream repository (pgsql-io/multicorn2) was removed, this is a mirror of it:
Source0:	https://github.com/devrimgunduz/%{sname}/archive/refs/tags/v%{version}.tar.gz
Patch0:		%{sname}-Makefile-removepip.patch
# https://github.com/ShaheedHaque/multicorn2/commit/ef55054e655fbf4041da4c42ddc598a58cf112a5
Patch1:		%{sname}-log_to_postgres-refcount.patch
Patch2:		%{sname}-qual-exprtype.patch
URL:		https://github.com/devrimgunduz/%{sname}
BuildRequires:	postgresql%{pgmajorversion}-devel
BuildRequires:	python%{python3_pkgversion}-devel

Provides:	python3dist(multicorn)%{?_isa} = %{version}-%{release}
# Provide versionless multicorn. This will simplify using
# bigquery_fdw package.
Provides:	%{sname} = %{version}

%description
Multicorn2 Python3 Wrapper for Postgresql Foreign Data Wrapper. Tested
tested on Linux w/ Python 3.9-3.12 & Postgres 13-17.

The Multicorn Foreign Data Wrapper allows you to fetch foreign data in
Python in your PostgreSQL server.

Multicorn2 is distributed under the PostgreSQL license. See the LICENSE
file for details.The Multicorn Foreign Data Wrapper allows you to write
foreign data wrappers in Python.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for multicorn2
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
This package provides JIT support for multicorn2
%endif

%prep
%setup -q -n %{sname}-%{version}
%patch -P 0 -p0
%patch -P 1 -p1
%patch -P 2 -p1

%build
# Without PYTHON_OVERRIDE, multicorn links the libpython that PostgreSQL
# was built with (the default python3), while its Python code is installed
# for %{__python3} below:
PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} PYTHON_OVERRIDE=%{__python3}

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin/:$PATH %{__make} DESTDIR=%{buildroot} %{?_smp_mflags} install %{with_llvm_arg} PYTHON_OVERRIDE=%{__python3}
# Install Python portions manually:
%{__mkdir} -p %{buildroot}%{python3_sitearch}/%{pname}
%{__cp} -rp python/multicorn/* %{buildroot}%{python3_sitearch}/%{pname}

%files
%defattr(644,root,root,755)
%doc README.md
%doc %{pginstdir}/doc/extension/%{pname}.md
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension/%{pname}*.sql
%{pginstdir}/share/extension/%{pname}.control
%{python3_sitearch}/%{pname}/*

%if %llvm
%files llvmjit
    %{pginstdir}/lib/bitcode/%{pname}*.bc
    %{pginstdir}/lib/bitcode/%{pname}/src/*.bc
%endif

%changelog
* Thu Dec 31 2026 Devrim Gunduz <devrim@gunduz.org> - 3.2-15PGDG
- Switch to a mirror of the upstream repository, as the pgsql-io
  organisation was removed from GitHub. The sources are the same.
- Add a patch to fix wrong reference counting in log_to_postgres(), which
  was reported to crash the backend with Python 3.14.
- Add a patch to fix "lookup failed for type" errors in queries that compare
  a column with a converted run-time value, like col > $1::text.

* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 3.2-14PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 3.2-13PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 3.2-12PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 3.2-11PGDG
- Use %%pgdg_python3_setup from pgdg-srpm-macros 2.5.0 instead of the
  per-distro Python block and the __ospython macro. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Tue Oct 13 2026 Devrim Gunduz <devrim@gunduz.org> - 3.2-10PGDG
- Link against the libpython of the interpreter that the Python code is
  installed for (python3.12 on RHEL, python3.13 on Amazon Linux 2023,
  python3.11 on SLES 15), via PYTHON_OVERRIDE, and BuildRequire its devel
  package. multicorn.so used to link the libpython PostgreSQL was built
  with (the default python3), which could not import the multicorn module
  on RHEL 8, RHEL 9, Amazon Linux 2023 and SLES 15. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/367
- Also set __python3 and python3_sitearch on RHEL and SLES 15, and
  python3_sitearch on SLES 16, so that the Python code is installed for
  that interpreter everywhere. It went to the python3.6 site-packages on
  RHEL 8 and SLES 15.
- Note that, as with Python >= 3.12 everywhere, multicorn2 and PL/Python
  cannot be used in the same database; see "Known Issues" at
  https://github.com/pgsql-io/multicorn2#known-issues

* Sun Sep 20 2026 Devrim Gunduz <devrim@gunduz.org> - 3.2-9PGDG
- Add Fedora 45 support

* Fri Sep 11 2026 Devrim Gunduz <devrim@gunduz.org> - 3.2-8PGDG
- Remove Fedora <= 42 support

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 3.2-7PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Tue Aug 25 2026 Devrim Gunduz <devrim@gunduz.org> - 3.2-6PGDG
- Also set __python3 (not just __ospython) for Amazon Linux 2023, so
  %pyproject_wheel/%pyproject_install actually build against python3.13
  instead of silently falling back to the system default python3.
  This one already had its own local sitelib override, so the
  mismatch was active (not just cosmetic): pip would install via 3.9
  while %files looked for files under python3.13's site-packages.

* Tue Aug 25 2026 Devrim Gunduz <devrim@gunduz.org> - 3.2-5PGDG
- Set python3_pkgversion/__ospython for Amazon Linux 2023 (python3.13),
  to keep the Python stack consistent across all packages in the repo.
  The llvmjit subpackage already had separate amzn handling for llvm.

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 3.2-4PGDG
- Add Amazon Linux 2023 support.

* Tue Apr 28 2026 Devrim Gündüz <devrim@gunduz.org> - 3.2-3PGDG
- Use Python 3.14 on Fedora 44, per #167

* Thu Apr 2 2026 Devrim Gündüz <devrim@gunduz.org> - 3.2-2PGDG
- Add Fedora 44 support

* Mon Oct 13 2025 Devrim Gündüz <devrim@gunduz.org> - 3.2-1PGDG
- Update to 3.2

* Mon Oct 6 2025 Devrim Gunduz <devrim@gunduz.org> - 3.1-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 3.1-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Wed Aug 27 2025 Devrim Gündüz <devrim@gunduz.org> - 3.1-1PGDG
- Update to 3.1
- Build with Python 3.12 on RHEL 8 and 9.

* Fri Jan 3 2025 Devrim Gündüz <devrim@gunduz.org> - 3.0-2PGDG
- Add RHEL 10 support
- Update LLVM dependencies

* Wed Sep 25 2024 Devrim Gündüz <devrim@gunduz.org> - 3.0-1PGDG
- Update to 3.0
- Remove patch1, it is now in upstream tarball.

* Mon Sep 23 2024 Devrim Gündüz <devrim@gunduz.org> - 3.0beta1-3PGDG
- Add a (temporary) patch from upstream to fix builds against PostgreSQL 17.

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 3.0beta1-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Wed Jun 26 2024 Devrim Gündüz <devrim@gunduz.org> - 3.0beta1-1PGDG
- Update to 3.0 beta1
- Explicitly provide python module, per
  https://redmine.postgresql.org/issues/7811#note-3

* Mon Sep 25 2023 Devrim Gündüz <devrim@gunduz.org> - 2.5-1PGDG
- Update to 2.5
- Add PGDG branding

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 2.4-2.1
- Rebuild against LLVM 15 on SLES 15

* Mon May 22 2023 Devrim Gunduz <devrim@gunduz.org> - 2.4-2
- Install Python portions, per
  https://redmine.postgresql.org/issues/7811

* Mon Apr 24 2023 Devrim Gunduz <devrim@gunduz.org> - 2.4-1.1
- Modernise %%patch usage, which has been deprecated in Fedora 38

* Wed Apr 12 2023 Devrim Gündüz <devrim@gunduz.org> - 2.4-1
- Update to 2.4

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 2.3-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Sat Jun 11  2022 Devrim Gündüz <devrim@gunduz.org> 2.3-1
- Switch to new repo

* Tue Oct 27 2020 Devrim Gündüz <devrim@gunduz.org> 1.4.0-4
- Remove pgxs patches, and export PATH instead.

* Tue Oct 27 2020 Devrim Gündüz <devrim@gunduz.org> 1.4.0-3
- Use underscore before PostgreSQL version number for consistency, per:
  https://www.postgresql.org/message-id/CAD%2BGXYMfbMnq3c-eYBRULC3nZ-W69uQ1ww8_0RQtJzoZZzp6ug%40mail.gmail.com

* Tue May 19 2020 - Devrim Gündüz <devrim@gunduz.org> 1.4.0-2
- Provide versionless multicorn. This will simplify using
  bigquery_fdw package.

* Sat Mar 21 2020 - Devrim Gündüz <devrim@gunduz.org> 1.4.0-1
- Update to 1.4.0

* Mon Oct 15 2018 Devrim Gündüz <devrim@gunduz.org> - 1.3.5-1.1
- Rebuild against PostgreSQL 11.0

* Fri Jan 12 2018 - Devrim Gündüz <devrim@gunduz.org> 1.3.5-1
- Update to 1.3.5, per #2888 .

* Tue Nov 21 2017 - Devrim Gündüz <devrim@gunduz.org> 1.3.4-1
- Update to 1.3.4, per #2888 .

* Mon Mar 6 2017 - Devrim Gündüz <devrim@gunduz.org> 1.3.3-1
- Update to 1.3.3, per #2224 .

* Thu Mar 3 2016 - Devrim Gündüz <devrim@gunduz.org> 1.3.2-1
- Update to 1.3.2

* Mon Jan 18 2016 - Devrim Gündüz <devrim@gunduz.org> 1.3.1-1
- Update to 1.3.1

* Thu Dec 10 2015 - Devrim Gündüz <devrim@gunduz.org> 1.2.4-1
- Update to 1.2.4

* Wed Jan 21 2015 - Devrim Gündüz <devrim@gunduz.org> 1.2.3-1
- Initial packaging for PostgreSQL RPM Repository

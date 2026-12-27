%global sname pljs
# pljs builds the QuickJS that its deps/quickjs git submodule points to,
# with its own patches. Take the commit from there on each update:
%global quickjscommit 19abf1888db5884a5758036ff6e7fa2b340acedc
%global quickjsversion 2025.04.26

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
Version:	1.0.7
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
Summary:	JavaScript procedural language for PostgreSQL, based on QuickJS
# pljs is under the PostgreSQL License, QuickJS is under the MIT License:
License:	PostgreSQL AND MIT
URL:		https://github.com/plv8/%{sname}
Source0:	https://github.com/plv8/%{sname}/archive/v%{version}/%{sname}-%{version}.tar.gz
Source1:	https://github.com/bellard/quickjs/archive/%{quickjscommit}/quickjs-%{quickjscommit}.tar.gz

BuildRequires:	gcc make patch
BuildRequires:	postgresql%{pgmajorversion}-devel
Requires:	postgresql%{pgmajorversion}-server
Provides:	bundled(quickjs) = %{quickjsversion}
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
# The tests use the ltree extension:
BuildRequires:	postgresql%{pgmajorversion}-contrib
%endif

%description
PL/JS is a trusted JavaScript procedural language for PostgreSQL. It is
compact, lightweight and fast, and uses the QuickJS JavaScript engine.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pljs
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
This package provides JIT support for pljs
%endif

%prep
%setup -q -n %{sname}-%{version}
# The GitHub archive has no submodules, so put QuickJS in its place, and
# apply the patches that the upstream Makefile would apply after cloning it
# (QUICKJS_PATCHES). The Makefile skips the ones that are already applied:
%{__mkdir_p} deps/quickjs
tar -xzf %{SOURCE1} -C deps/quickjs --strip-components=1
patch -p1 < patches/01-shared-lib-build
patch -p1 < patches/02-unicode-conflict
patch -p1 < patches/03-bigint-to-string
%{__cp} -p deps/quickjs/LICENSE LICENSE.quickjs

%build
# Build only the library, not the qjs interpreter and compiler. Pass the
# distribution's compiler flags in the environment: the QuickJS Makefile
# appends its own settings (and the ones of the pljs patches) to CFLAGS.
# Setting CFLAGS on the make command line would drop them:
CFLAGS="%{optflags}" %{__make} %{?_smp_mflags} -C deps/quickjs libquickjs.a
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} install DESTDIR=%{buildroot}

%{__install} -d %{buildroot}%{pginstdir}/doc/extension
%{__install} -m 644 README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%check
%if %runselftest
# Some tests need a UTF-8 database:
export LC_ALL=C.UTF-8
# Some tests use syntax that older PostgreSQL releases do not have:
%if 0%{?pgmajorversion} < 15
sed -i 's/LOCALE_PROVIDER libc //' sql/pg_utf8_validation.sql expected/pg_utf8_validation*.out \
	sql/pg_encoding_text.sql expected/pg_encoding_text*.out
%endif
%if 0%{?pgmajorversion} < 16
sed -i 's/debug_parallel_query/force_parallel_mode/g' sql/pg_parallel_mode.sql expected/pg_parallel_mode*.out
%endif
%pgdg_check_installcheck %{with_llvm_arg}
%endif

%files
%license LICENSE LICENSE.quickjs
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}--*.sql

%if %llvm
%files llvmjit
%{pginstdir}/lib/bitcode/%{sname}*.bc
%{pginstdir}/lib/bitcode/%{sname}/src/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.0.7-3PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.0.7-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Sun Dec 13 2026 Devrim Gunduz <devrim@gunduz.org> - 1.0.7-1PGDG
- Update to 1.0.7 per changes described at:
  https://github.com/plv8/pljs/compare/v1.0.6...v1.0.7
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/884

* Tue Dec 8 2026 Devrim Gunduz <devrim@gunduz.org> - 1.0.6-1PGDG
- Initial packaging for the PostgreSQL RPM repository.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/843

%global sname pguri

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

# On RHEL, uriparser comes from pgdg-uriparser (EPEL is not needed). Amazon
# Linux 2023 has no uriparser package, so it uses pgdg-uriparser, too.
# pgdg-uriparser does not provide its soname; it is found through the rpath:
%if 0%{?rhel} || 0%{?amzn}
%global __requires_exclude ^liburiparser\\.so
%endif

Summary:	uri type for PostgreSQL
Name:		%{sname}_%{pgmajorversion}
Version:	1.20251029
Release:	8PGDG%{?dist}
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
Source0:	https://github.com/petere/%{sname}/archive/%{version}.tar.gz
Patch0:		%{sname}-fix-pg_cppflags.patch
URL:		https://github.com/petere/%{sname}
BuildRequires:	postgresql%{pgmajorversion}-devel
Requires:	postgresql%{pgmajorversion}-server
%if 0%{?rhel} || 0%{?amzn}
BuildRequires:	pgdg-srpm-macros >= 2.1.0 pgdg-uriparser-devel
Requires:	pgdg-uriparser%{?_isa}
%else
BuildRequires:	uriparser-devel
Requires:	uriparser
%endif
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

Obsoletes:	%{sname}%{pgmajorversion} < 1.20151224-2

%description
This is an extension for PostgreSQL that provides a uri data type. Advantages
over using plain text for storing URIs include:

 * URI syntax checking
 * functions for extracting URI components
 * human-friendly sorting

The actual URI parsing is provided by the uriparser library, which supports
URI syntax as per RFC 3986.

Note that this might not be the right data type to use if you want to store
user-provided URI data, such as HTTP referrers, since they might contain
arbitrary junk.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pguri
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
This package provides JIT support for pguri
%endif

%prep
%setup -q -n %{sname}-%{version}
%patch -P 0 -p0

%build
#export PG_CPPFLAGS="$PG_CPPFLAGS -Wno-int-conversion"
%if 0%{?rhel} || 0%{?amzn}
export PKG_CONFIG_PATH=%{pgdg_uriparserinstdir}/lib64/pkgconfig
# The Makefile appends the pkg-config flags to this:
export SHLIB_LINK="-Wl,-rpath,%{pgdg_uriparserinstdir}/lib64"
%endif
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}

USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} install DESTDIR=%{buildroot}

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%check
%if %runselftest
%pgdg_check_installcheck %{with_llvm_arg}
%endif

%files
%defattr(644,root,root,755)
%doc README.md
%license LICENSE.md
%{pginstdir}/lib/uri.so
%{pginstdir}/share/extension/uri-*.sql
%{pginstdir}/share/extension/uri.control

%if %llvm
%files llvmjit
   %{pginstdir}/lib/bitcode/uri*.bc
   %{pginstdir}/lib/bitcode/uri/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.20251029-8PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.20251029-7PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Tue Nov 10 2026 Devrim Gündüz <devrim@gunduz.org> - 1.20251029-6PGDG
- Amazon Linux 2023: build against pgdg-uriparser, as uriparser-devel is
  not available on that platform.

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.20251029-5PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - 1.20251029-4PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.
- RHEL: build against pgdg-uriparser (installed under /usr/pgdg-uriparser),
  so that pguri does not need the EPEL uriparser package anymore. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.20251029-3PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.20251029-10PGDG
- Add Amazon Linux 2023 support.

* Wed Oct 29 2025 Devrim Gündüz <devrim@gunduz.org> - 1.20251029-9PGDG
- Update to 1.20251029 per changes described at:
  https://github.com/petere/pguri/releases/tag/1.20251029

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 1.20151224-9PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 1.20151224-8PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Sun Jan 19 2025 Devrim Gündüz <devrim@gunduz.org> - 1.20151224-8PGDG
- Update LLVM dependencies
- Install licensef file

* Sun Sep 22 2024 Devrim Gündüz <devrim@gunduz.org> - 1.20151224-7PGDG
- Fix builds against PostgreSQL 16+. Per
  https://github.com/petere/pguri/issues/16#issuecomment-1827546607

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 1.20151224-6PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Sun Feb 25 2024 Devrim Gunduz <devrim@gunduz.org> - 1.20151224-5PGDG
- Add PGDG branding
- Fix PostgreSQL 16 builds

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 1.20151224-4.1
- Rebuild against LLVM 15 on SLES 15

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 1.20151224-4
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Wed Jun 2 2021 Devrim Gündüz <devrim@gunduz.org> - 1.20151224-3
- Remove pgxs patches, and export PATH instead.

* Tue Oct 27 2020 Devrim Gündüz <devrim@gunduz.org> - 1.20151224-2
- Use underscore before PostgreSQL version number for consistency, per:
  https://www.postgresql.org/message-id/CAD%2BGXYMfbMnq3c-eYBRULC3nZ-W69uQ1ww8_0RQtJzoZZzp6ug%40mail.gmail.com

* Thu Sep 26 2019 Devrim Gündüz <devrim@gunduz.org>
- Rebuild for PostgreSQL 12

* Mon Oct 15 2018 Devrim Gündüz <devrim@gunduz.org> - 1.20151224-1.1
- Rebuild against PostgreSQL 11.0

* Tue Jan 26 2016 - Devrim Gündüz <devrim@gunduz.org> 1.20151224-1
- Update to 1.20151224

* Fri Apr 17 2015 - Devrim Gündüz <devrim@gunduz.org> 1.20150415-1
- Initial RPM packaging for PostgreSQL YUM Repository

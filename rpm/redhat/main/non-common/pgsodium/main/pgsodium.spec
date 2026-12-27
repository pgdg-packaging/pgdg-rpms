%global sname pgsodium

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

# On RHEL, libsodium comes from pgdg-libsodium (EPEL is not needed), which
# does not provide its soname; it is found through the rpath. The Makefile
# sets these variables, so override them on the make command line. Pass the
# full path of the library instead of -L and -lsodium: PGXS puts the LDFLAGS
# of PostgreSQL, which include -L/usr/lib64, before SHLIB_LINK, so -lsodium
# picks EPEL's libsodium, when libsodium-devel is installed on the build host:
%if 0%{?rhel}
%global __requires_exclude ^libsodium\\.so
%global sodium_includedir %{pgdg_libsodiuminstdir}/include
%global sodium_make_args PG_CPPFLAGS="-O0 -I%{sodium_includedir}" SHLIB_LINK="%{pgdg_libsodiuminstdir}/lib64/libsodium.so -Wl,-rpath,%{pgdg_libsodiuminstdir}/lib64"
%else
%global sodium_includedir %{_includedir}
%global sodium_make_args %{nil}
%endif

Summary:	PostgreSQL extension for high level cryptographic algorithms
Name:		%{sname}_%{pgmajorversion}
Version:	3.1.11
Release:	11PGDG%{dist}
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
URL:		https://github.com/michelp/%{sname}/
Source0:	https://github.com/michelp/%{sname}/archive/refs/tags/v%{version}.tar.gz
# The ipcrypt functions need libsodium 1.0.21 or newer. Build them as stubs that
# raise an error with an older libsodium (SLES 15), so that the
# rest of pgsodium can still be built there. From upstream PR
# https://github.com/michelp/pgsodium/pull/125 ; remove when it is released:
Patch0:		%{sname}-ipcrypt-old-libsodium.patch
BuildRequires:	postgresql%{pgmajorversion}-devel
%if 0%{?rhel}
BuildRequires:	pgdg-srpm-macros >= 2.3.0 pgdg-libsodium-devel >= 1.0.22
Requires:	pgdg-libsodium%{?_isa} >= 1.0.22
%else
BuildRequires:	libsodium-devel
%endif
Requires:	postgresql%{pgmajorversion}-server
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
BuildRequires:	pgtap_%{pgmajorversion}
%endif

%if 0%{?fedora}
Requires:	libsodium
%endif
%if 0%{?suse_version} == 1500
Requires:	libsodium23
%endif
%if 0%{?suse_version} >= 1600
Requires:	libsodium26
%endif

%description
pgsodium is an encryption library extension for PostgreSQL using the
libsodium library for high level cryptographic algorithms.

pgsodium can be used a straight interface to libsodium, but it can also use
a powerful feature called Server Key Management where pgsodium loads an
external secret key into memory that is never accessible to SQL. This
inaccessible root key can then be used to derive sub-keys and keypairs by
key id. This id (type bigint) can then be stored instead of the derived key.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pgsodium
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
This package provides JIT support for pgsodium
%endif


%prep
%setup -q -n %{sname}-%{version}
%patch -P0 -p1

%build

USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} %{sodium_make_args}
%if 0%{?rhel}
# The soname is filtered out of Requires, so nothing else would catch a link
# against any other libsodium:
sodium_soname=$(readelf -d %{pgdg_libsodiuminstdir}/lib64/libsodium.so | sed -n 's/.*(SONAME).*\[\(.*\)\]$/\1/p')
readelf -d %{sname}.so | grep -F "(NEEDED)" | grep -qF "[$sodium_soname]"
%endif

%install
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} %{sodium_make_args} install DESTDIR=%{buildroot}
# Install documentation with a better name:
%{__mkdir} -p %{buildroot}%{pginstdir}/doc/extension
%{__cp} README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%check
%if %runselftest
# Upstream's tests are a pgTAP suite, run with pg_prove (the sql/ directory
# only has documentation examples). Run it as upstream does, once with
# pgsodium preloaded and a getkey script, which enables the server key
# tests, and once without:
%pgdg_check_init
mkdir -p tmp_check
# Without the ipcrypt functions of libsodium (see Patch0), skip their tests:
if ! grep -qs '^#define crypto_ipcrypt_KEYBYTES' %{sodium_includedir}/sodium/crypto_ipcrypt.h; then
	sed -i '/^\\ir ipcrypt\.sql$/d' test/test.sql
	if grep -q 'ipcrypt\.sql' test/test.sql; then exit 1; fi
fi
head -c 32 /dev/urandom | od -A n -t x1 | tr -d ' \n' > tmp_check/root.key
printf '#!/bin/sh\ncat %s\n' "$PWD/tmp_check/root.key" > tmp_check/getkey
chmod 700 tmp_check/getkey
pgdg_check_start serverkeys "shared_preload_libraries = 'pgsodium'" \
	"pgsodium.getkey_script = '$PWD/tmp_check/getkey'"
pg_prove -d postgres -p $(pgdg_check_port serverkeys) test/test.sql
pgdg_check_start plain
pg_prove -d postgres -p $(pgdg_check_port plain) test/test.sql
%endif

%files
%defattr(-,root,root,-)
%doc README.md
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
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 3.1.11-11PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 3.1.11-10PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 3.1.11-9PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Tue Nov 3 2026 Devrim Gunduz <devrim@gunduz.org> - 3.1.11-8PGDG
- RHEL: Link against the libsodium of pgdg-libsodium by its full path:
  -lsodium picked EPEL's libsodium on the build hosts, so pgsodium.so
  needed libsodium.so.23 on RHEL 8 and 9, which pgdg-libsodium does not
  have, and could not be loaded. Fail the build on such a link, and
  require pgdg-libsodium >= 1.0.22. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/518

* Mon Oct 12 2026 Devrim Gunduz <devrim@gunduz.org> - 3.1.11-7PGDG
- Use the patch from upstream PR https://github.com/michelp/pgsodium/pull/125
  to build the ipcrypt functions as stubs with libsodium older than 1.0.21,
  instead of our own one, which does the same.
- RHEL: build against pgdg-libsodium 1.0.22 (installed under
  /usr/pgdg-libsodium), so that pgsodium does not need the EPEL libsodium
  package anymore. This also enables the ipcrypt functions on RHEL 8 and 9.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Mon Oct 12 2026 Devrim Gunduz <devrim@gunduz.org> - 3.1.11-6PGDG
- Add %%check, running the pgTAP tests of upstream with pg_prove and the
  %%check helpers from pgdg-srpm-macros 2.0.0, with and without server keys.
  It is disabled by default; enable it with --define 'runselftest 1'. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/165
- Add a patch to build the ipcrypt functions as stubs that raise an error,
  when libsodium is older than 1.0.21, which does not have them. This makes
  pgsodium 3.1.11 build on RHEL 8 and 9.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 3.1.11-5PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 3.1.11-4PGDG
- Add Amazon Linux 2023 support.

* Tue Jun 30 2026 Devrim Gündüz <devrim@gunduz.org> - 3.1.11-3PGDG
- Rebuild because of package signing issue on some platforms

* Tue Jun 30 2026 Devrim Gündüz <devrim@gunduz.org> - 3.1.11-2PGDG
- Rebuild because of package signing issue on some platforms

* Mon Jun 29 2026 Devrim Gündüz <devrim@gunduz.org> - 3.1.11-1PGDG
- Update to 3.1.11 per changes described at:
  https://github.com/michelp/pgsodium/releases/tag/v3.1.11

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 3.1.9-6PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 3.1.9-5PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Fri Feb 21 2025 Devrim Gündüz <devrim@gunduz.org> - 3.1.9-4PGDG
- Update LLVM dependencies

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 3.1.9-3PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Fri Feb 23 2024 Devrim Gündüz <devrim@gunduz.org> - 3.1.9-2PGDG
- Fix rpmlint warnings

* Mon Nov 13 2023 Devrim Gündüz <devrim@gunduz.org> - 3.1.9-1PGDG
- Update to 3.1.9

* Wed Jul 19 2023 Devrim Gündüz <devrim@gunduz.org> - 3.1.8-1PGDG
- Update to 3.1.8
- Add PGDG branding

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 3.1.7-1.1
- Rebuild against LLVM 15 on SLES 15

* Mon May 29 2023 Devrim Gündüz <devrim@gunduz.org> - 3.1.7-1
- Update to 3.1.7

* Tue Apr 4 2023 Devrim Gündüz <devrim@gunduz.org> - 3.1.6-1
- Update to 3.1.6

* Wed Jan 4 2023 Devrim Gündüz <devrim@gunduz.org> - 3.1.5-1
- Update to 3.1.5

* Wed Dec 14 2022 Devrim Gündüz <devrim@gunduz.org> - 3.1.4-1
- Update to 3.1.4

* Tue Dec 13 2022 Devrim Gündüz <devrim@gunduz.org> - 3.1.1-1
- Update to 3.1.1

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 3.1.0-1
- Update to 3.1.0

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 3.0.6-3
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Sun Nov 13 2022 Devrim Gündüz <devrim@gunduz.org> 3.0.6-2
- Fix SLES dependency, per report from Tiago ANASTACIO.
  Fixes https://redmine.postgresql.org/issues/7739

* Sat Oct 22 2022 Devrim Gündüz <devrim@gunduz.org> 3.0.6-1
- Update to 3.0.6

* Tue Oct 18 2022 Devrim Gündüz <devrim@gunduz.org> 3.0.5-1
- Update to 3.0.5

* Thu Aug 25 2022 Devrim Gündüz <devrim@gunduz.org> 3.0.4-2
- Update SLES 15 dependencies for SP4.

* Mon Aug 22 2022 Devrim Gündüz <devrim@gunduz.org> 3.0.4-1
- Update to 3.0.4

* Tue Aug 9 2022 Devrim Gündüz <devrim@gunduz.org> 3.0.2-1
- Update to 3.0.2

* Mon Aug 8 2022 Devrim Gündüz <devrim@gunduz.org> 3.0.0-1
- Update to 3.0.0

* Tue Feb 15 2022 Devrim Gündüz <devrim@gunduz.org> 2.0.2-1
- Initial RPM packaging for the PostgreSQL RPM Repository.

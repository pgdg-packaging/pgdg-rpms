%global sname pgpool-II

# On RHEL 10, libmemcached comes from pgdg-libmemcached-awesome (EPEL is not
# needed), which does not provide its sonames; it is found through the rpath:
%if 0%{?rhel} == 10
%global __requires_exclude ^lib(hashkit|memcached|memcachedutil)\\.so
%global memcached_dir %{pgdg_libmemcachedinstdir}
%else
%global memcached_dir %{_includedir}/libmemcached
%endif

Summary:	PostgreSQL extensions for pgpool-II
Name:		%{sname}-pg%{pgmajorversion}-extensions
Version:	4.8.0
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
License:	BSD
URL:		https://pgpool.net
Source0:	https://www.pgpool.net/source/%{sname}-%{version}.tar.gz
Requires:	postgresql%{pgmajorversion}-server %{sname}-pcp

BuildRequires:	gcc
%if 0%{?suse_version} == 1500
BuildRequires:	llvm17-devel clang17-devel
%endif
%if 0%{?suse_version} == 1600
BuildRequires:	llvm19-devel clang19-devel
%endif
%if 0%{?suse_version} >= 1610
BuildRequires:	llvm21-devel clang21-devel
%endif
%if 0%{?amzn}
BuildRequires:	llvm-devel >= 15.0 clang-devel >= 15.0
%endif
%if ( 0%{?fedora} || 0%{?rhel} >= 8 ) && !0%{?amzn}
BuildRequires:	llvm-devel >= 19.0 clang-devel >= 19.0
%endif

BuildRequires:	postgresql%{pgmajorversion}-devel pam-devel
%if 0%{?rhel} == 10
BuildRequires:	pgdg-srpm-macros >= 2.5.1 pgdg-libmemcached-awesome-devel
%else
BuildRequires:	libmemcached-devel
%endif
%if 0%{?suse_version} >= 1500
Requires:	libopenssl3
BuildRequires:	libopenssl-3-devel
%endif
%if 0%{?fedora} >= 43 || 0%{?rhel} >= 8 || 0%{?amzn}
Requires:	openssl-libs >= 1.1.1k
BuildRequires:	openssl-devel
%endif

%if 0%{?suse_version} >= 1500
BuildRequires:	openldap2-devel
%else
BuildRequires:	openldap-devel
Requires(post):	systemd
Requires(preun):	systemd
Requires(postun):	systemd
%endif

%if 0%{?rhel} == 10
Requires:	pgdg-libmemcached-awesome%{?_isa}
%else
Requires:	libmemcached
%endif
Requires:	%{sname}

%description
PostgreSQL extensions, libraries and sql files for pgpool-II.

%prep
%setup -q -n %{sname}-%{version}

%build
# We need this flag on SLES so that pgpool can find libmemched.
# Otherwise, we get "libmemcached.so: undefined reference to `pthread_once'" error.
%if 0%{?suse_version}
	export LDFLAGS='-lpthread'
%endif
# configure checks for libmemcached in --with-memcached, but the Makefiles
# do not use that directory, so pass it in CPPFLAGS and LDFLAGS too:
%if 0%{?rhel} == 10
export CPPFLAGS="$CPPFLAGS -I%{memcached_dir}/include"
export LDFLAGS="$LDFLAGS -L%{memcached_dir}/lib64 -Wl,-rpath,%{memcached_dir}/lib64"
%endif
%ifarch ppc64 ppc64le
%configure --build=ppc64le \
%else
./configure \
%endif
	--prefix /usr \
	--libdir %{_libdir} \
	--disable-static \
	--sysconfdir=%{_sysconfdir}/%{name}/ \
	--with-ldap \
	--with-memcached=%{memcached_dir} \
	--with-openssl \
	--with-pam \
	--with-pgsql=%{pginstdir}

# https://fedoraproject.org/wiki/Packaging:Guidelines#Removing_Rpath
sed -i 's|^hardcode_libdir_flag_spec=.*|hardcode_libdir_flag_spec=""|g' libtool
sed -i 's|^runpath_var=LD_RUN_PATH|runpath_var=DIE_RPATH_DIE|g' libtool

export PATH=%{pginstdir}/bin/:$PATH
USE_PGXS=1 %{__make} %{?_smp_mflags}
USE_PGXS=1 %{__make} %{?_smp_mflags} -C src/sql/pgpool_adm
USE_PGXS=1 %{__make} %{?_smp_mflags} -C src/sql/pgpool-recovery
USE_PGXS=1 %{__make} %{?_smp_mflags} -C src/sql/pgpool-regclass

%install
export PATH=%{pginstdir}/bin/:$PATH
%{__make} %{?_smp_mflags} DESTDIR=%{buildroot} install -C src/sql/pgpool_adm
%{__make} %{?_smp_mflags} DESTDIR=%{buildroot} install -C src/sql/pgpool-recovery
%{__make} %{?_smp_mflags} DESTDIR=%{buildroot} install -C src/sql/pgpool-regclass

# nuke libtool archive and static lib
%{__rm} -f %{buildroot}%{_libdir}/libpgpoolpcp.{a,la}
# Remove bitcode files
%{__rm} -rf %{buildroot}%{pginstdir}/lib/bitcode/

%files
%doc README AUTHORS
%license COPYING
%{pginstdir}/lib/pgpool_adm.so
%{pginstdir}/lib/pgpool-recovery.so
%{pginstdir}/lib/pgpool-regclass.so
%{pginstdir}/share/extension/pgpool_adm*.sql
%{pginstdir}/share/extension/pgpool_adm.control
%{pginstdir}/share/extension/pgpool-regclass.sql
%{pginstdir}/share/extension/pgpool_regclass--1.0.sql
%{pginstdir}/share/extension/pgpool_regclass.control
%{pginstdir}/share/extension/pgpool-recovery.sql
%{pginstdir}/share/extension/pgpool_recovery*.sql
%{pginstdir}/share/extension/pgpool_recovery.control

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 4.8.0-3PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 4.8.0-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Tue Dec 22 2026 Devrim Gündüz <devrim@gunduz.org> - 4.8.0-1PGDG
- Update to 4.8.0 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-8-0.html
  https://github.com/pgdg-packaging/pgdg-rpms/issues/963

* Thu Dec 10 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.4-1PGDG
- Update to 4.7.4 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-7-4.html
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/864
- Drop the PostgreSQL 19 patch, which is included upstream now.

* Tue Nov 24 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.3-4PGDG
- Add a patch to build pgpool-regclass against PostgreSQL 19: include
  utils/lsyscache.h for get_database_name(). Backported from upstream
  commit f0c5abc. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/729

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.3-3PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 4.7.3-2PGDG
- RHEL 10: Build against pgdg-libmemcached-awesome (installed under
  /usr/pgdg-libmemcached), so that the package does not need the EPEL
  libmemcached-awesome package anymore. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Fri Oct 2 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.3-1PGDG
- Update to 4.7.3 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-7-3.html
  Fixes CVE-2026-92867, CVE-2026-92868, CVE-2026-92869, CVE-2026-92870,
  CVE-2026-92871, CVE-2026-92872 and CVE-2026-92873.

* Thu Sep 10 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.2-4PGDG
- Add missing BR

* Mon Sep 7 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.2-3PGDG
- Re-enable debug* subpackages.

* Mon Aug 24 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.2-2PGDG
- Fix OpenSSL dependency for Amazon Linux 2023

* Thu Jun 4 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.2-1PGDG
- Update to 4.7.2 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-7-2.html

* Wed May 13 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.1-2PGDG
- Update download URL

* Thu Feb 26 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.1-1PGDG
- Update to 4.7.1 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-7-1.html

* Tue Dec 23 2025 Devrim Gündüz <devrim@gunduz.org> - 4.7.0-1PGDG
- Update to 4.7.0 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-7-0.html

* Tue Dec 16 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.5-1PGDG
- Update to 4.6.5 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-6-5.html

* Wed Dec 3 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.4-1PGDG
- Update to 4.6.4 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-6-4.html
- Remove GCC 15 patch, now in upstream.

* Wed Nov 5 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.3-5PGDG
- Rebuild against OpenSSL 3 on SLES 15

* Sat Nov 1 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.3-4PGDG
- Modernise openssl related dependencies.
- Remove obsoleted dependencies

* Thu Oct 30 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.3-3PGDG
- Rebuild because of a package signing issue on Fedora 43

* Tue Sep 2 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.3-2PGDG
- Add a patch to fix compilation against GCC 15, per:
  https://github.com/pgpool/pgpool2/issues/124

* Sat Aug 23 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.3-1PGDG
- Update to 4.6.3 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-6-3.html

* Wed Jun 4 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.2-1PGDG
- Update to 4.6.2 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-6-2.html

* Mon May 26 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.1-1PGDG
- Update to 4.6.1 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-6-1.html

* Mon Mar 3 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.0-1PGDG
- Update to 4.6.0 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-6-0.html

* Tue Feb 25 2025 Devrim Gündüz <devrim@gunduz.org> - 4.5.5-2PGDG
- Add missing BR

* Mon Dec 16 2024 Devrim Gündüz <devrim@gunduz.org> - 4.5.5-1PGDG
- Update to 4.5.5 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-5-5.html

* Mon Sep 9 2024 Devrim Gündüz <devrim@gunduz.org> - 4.5.4-1PGDG
- Update to 4.5.4 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-5-4.html
  Fixes CVE-2024-45624.

* Fri Aug 16 2024 Devrim Gündüz <devrim@gunduz.org> - 4.5.3-1PGDG
- Update to 4.5.3 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-5-3.html

* Wed May 29 2024 Devrim Gündüz <devrim@gunduz.org> - 4.5.2-1PGDG
- Update to 4.5.2 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-5-2.html

* Thu Feb 29 2024 Devrim Gündüz <devrim@gunduz.org> - 4.5.1-1PGDG
- Update to 4.5.1

* Fri Feb 23 2024 Devrim Gündüz <devrim@gunduz.org> - 4.5.0-2PGDG
- Enable -debug* subpackages

* Mon Jan 23 2023 Devrim Gündüz <devrim@gunduz.org> - 4.5.0-1PGDG
- Update to 4.5.0
- Add PGDG branding

* Mon Jan 23 2023 Devrim Gündüz <devrim@gunduz.org> - 4.4.2-1
- Update to 4.4.2

* Sun Dec 25 2022 Devrim Gündüz <devrim@gunduz.org> - 4.4.1-1
- Update to 4.4.1

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 4.3.3-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Fri Aug 19 2022 Devrim Gündüz <devrim@gunduz.org> - 4.3.3-1
- Update to 4.3.3
- Build with --with-ldap, per #7687 .

* Thu May 19 2022 Devrim Gündüz <devrim@gunduz.org> - 4.3.2-1
- Update to 4.3.2

* Mon Feb 21 2022 Devrim Gündüz <devrim@gunduz.org> - 4.3.1-1
- Update to 4.3.1

* Tue Dec 28 2021 Devrim Gündüz <devrim@gunduz.org> - 4.3.0-1
- Initial packaging for 4.3 series.

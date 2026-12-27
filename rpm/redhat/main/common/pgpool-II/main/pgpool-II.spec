%global	_build_id_links none
%global pgpoolinstdir /usr
%global sname pgpool-II
%{!?runselftest:%global runselftest 0}

# EL-10 and Fedora >= 44: ship a local SELinux policy module that lets
# sshd_session_t search/read the postgres user's home dir (postgresql_db_t),
# so that SSH pubkey auth via ~/.ssh/authorized_keys works:
%if 0%{?rhel} >= 10 || 0%{?fedora} >= 44
%global sshd_selinux 1
%else
%global sshd_selinux 0
%endif

# On RHEL 10, libmemcached comes from pgdg-libmemcached-awesome (EPEL is not
# needed), which does not provide its sonames; it is found through the rpath:
%if 0%{?rhel} == 10
%global __requires_exclude ^lib(hashkit|memcached|memcachedutil)\\.so
%global memcached_dir %{pgdg_libmemcachedinstdir}
%else
%global memcached_dir %{_includedir}/libmemcached
%endif

Summary:		Pgpool is a connection pooling/replication server for PostgreSQL
Name:			%{sname}
Version:		4.8.0
Release:		3PGDG%{?dist}
License:		BSD
URL:			https://pgpool.net
Source0:		https://www.pgpool.net/source/%{sname}-%{version}.tar.gz
Source1:		%{sname}.service
Source2:		%{sname}.sysconfig
Source6:		%{sname}-sysusers.conf
Source7:		%{sname}-tmpfiles.d
# Runs the regression suite in %%check
Source8:		%{sname}-check.sh
Source9:		%{sname}-sshd-selinux.te
Patch1:			%{sname}-conf.sample.patch

BuildRequires:		gcc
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
BuildRequires:		postgresql%{pgmajorversion}-devel pam-devel
%if 0%{?rhel} == 10
BuildRequires:	pgdg-srpm-macros >= 2.5.1 pgdg-libmemcached-awesome-devel
%else
BuildRequires:		libmemcached-devel
%endif
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server postgresql%{pgmajorversion}-contrib
BuildRequires:	pgdg-srpm-macros >= 2.0.0 openssl iputils
%if 0%{?suse_version}
BuildRequires:	procps
%else
BuildRequires:	procps-ng
%endif
# Several tests run a JDBC client or memcached, rewrite_timestamp uses ruby
BuildRequires:	java-devel postgresql-jdbc /usr/bin/ruby memcached
%if 0%{?rhel}
# ruby does not start without it on RHEL
BuildRequires:	rubygems
%endif
%endif
%if 0%{?rhel} == 10
Requires:	pgdg-libmemcached-awesome%{?_isa}
%else
Requires:		libmemcached
%endif

%if 0%{?suse_version} >= 1500
Requires:	libopenssl3
BuildRequires:	libopenssl-3-devel
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8 || 0%{?amzn}
Requires:	openssl-libs >= 1.1.1k
BuildRequires:	openssl-devel
%endif

BuildRequires:		systemd
%if %sshd_selinux
BuildRequires:	selinux-policy-devel
%endif
# We require this to be present for %%{_prefix}/lib/tmpfiles.d
Requires:		systemd
%if 0%{?suse_version} && 0%{?suse_version} >= 1500
BuildRequires:		openldap2-devel
%else
BuildRequires:		openldap-devel
%endif
Requires(post):		systemd
Requires(preun):	systemd
Requires(postun):	systemd

%description
Pgpool-II is a middleware that works between PostgreSQL servers and a
PostgreSQL database client. It provides the following features:
 * Connection Pooling
 * Replication
 * Load Balancing
 * Limiting Exceeding Connections
 * Watchdog
 * In Memory Query Cache

%package devel
Summary:	The development files for pgpool-II
Requires:	%{name} = %{version}-%{release}

%description devel
Development headers and libraries for pgpool-II.

%package -n %{sname}-pcp
Summary:	PCP (Pgpool Control Protocol) files of Pgpool.

%description -n %{sname}-pcp
PCP (Pgpool Control Protocol) files of Pgpool, shared across
multiple Pgpool installations.

%prep
%setup -q -n %{sname}-%{version}
%patch -P 1 -p0

%build

# We need this flag on SLES so that pgpool can find libmemched.
# Otherwise, we get "libmemcached.so: undefined reference to `pthread_once'" error.
%if 0%{?suse_version}
%if 0%{?suse_version} >= 1500
	export LDFLAGS='-lpthread'
%endif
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

%check
%if %runselftest
%pgdg_check_init
PGDG_PGINSTDIR=%{pginstdir}
PGPOOL_PREFIX=%{_prefix} PGPOOL_BINDIR=%{_bindir} PGPOOL_LIBDIR=%{_libdir}
PGPOOL_CONFDIR=%{_sysconfdir}/%{name}
. %{SOURCE8}
%endif

%install
export PATH=%{pginstdir}/bin/:$PATH
%{__make} %{?_smp_mflags} DESTDIR=%{buildroot} install
%{__make} %{?_smp_mflags} DESTDIR=%{buildroot} install -C src/sql/pgpool_adm
%{__make} %{?_smp_mflags} DESTDIR=%{buildroot} install -C src/sql/pgpool-recovery
%{__make} %{?_smp_mflags} DESTDIR=%{buildroot} install -C src/sql/pgpool-regclass

%{__install} -d %{buildroot}%{_unitdir}
%{__install} -m 755 %{SOURCE1} %{buildroot}%{_unitdir}/%{sname}.service

%{__install} -d %{buildroot}%{_sysconfdir}/sysconfig
%{__install} -m 644 %{SOURCE2} %{buildroot}%{_sysconfdir}/sysconfig/%{name}

%{__install} -m 0644 -D %{SOURCE6} %{buildroot}%{_sysusersdir}/%{name}-pgdg.conf

%{__mkdir} -p %{buildroot}/%{_tmpfilesdir}
%{__install} -m 0644 %{SOURCE7} %{buildroot}/%{_tmpfilesdir}/%{sname}.conf

%if %sshd_selinux
checkmodule -M -m -o pgpool_II_sshd_fix.mod %{SOURCE9}
semodule_package -o pgpool_II_sshd_fix.pp -m pgpool_II_sshd_fix.mod
%{__install} -d -m 755 %{buildroot}%{_datadir}/selinux/packages
%{__install} -m 644 pgpool_II_sshd_fix.pp %{buildroot}%{_datadir}/selinux/packages/
%endif

# nuke libtool archive and static lib
%{__rm} -f %{buildroot}%{_libdir}/libpgpoolpcp.{a,la}
# Remove bitcode files
%{__rm} -rf %{buildroot}%{pginstdir}/lib/bitcode/
# Remove extension subpackage files from main package.
# They are distributed as a separate rpm.
%{__rm} -f %{buildroot}%{pginstdir}/lib/pgpool*
%{__rm} -f %{buildroot}%{pginstdir}/share/extension/pgpool*

%pre
%sysusers_create_package %{name} %SOURCE6

%post
/sbin/ldconfig
%systemd_post %{sname}.service

# Create log directory
%{__mkdir} -p /var/log/%{name}
%{__chown} postgres: /var/log/%{name}
%if %sshd_selinux
%{_sbindir}/selinuxenabled 2>/dev/null && \
	%{_sbindir}/semodule -i %{_datadir}/selinux/packages/pgpool_II_sshd_fix.pp >/dev/null 2>&1 || :
%endif

%preun
%systemd_preun %{sname}.service

%postun
if [ "$1" -eq 0 ]
then
	/sbin/ldconfig
fi
/sbin/ldconfig

%systemd_postun_with_restart %{sname}.service

%if %sshd_selinux
if [ $1 -eq 0 ] ; then
	# Package removal, not upgrade
	%{_sbindir}/selinuxenabled 2>/dev/null && \
		%{_sbindir}/semodule -r pgpool_II_sshd_fix >/dev/null 2>&1 || :
fi
%endif

%files
%doc README TODO INSTALL AUTHORS ChangeLog NEWS
%license COPYING
%dir %{pgpoolinstdir}
%{_bindir}/pgpool
%{_bindir}/pg_enc
%{_bindir}/pgproto
%{_bindir}/pg_md5
%{_bindir}/pgpool_setup
%{_bindir}/watchdog_setup
%{_datadir}/pgpool-II/insert_lock.sql
%{_datadir}/pgpool-II/pgpool.pam
%{_sysconfdir}/%{name}/*.sample*
%{_sysusersdir}/%{name}-pgdg.conf
%{_tmpfilesdir}/%{name}.conf
%{_unitdir}/%{sname}.service
%if %sshd_selinux
%{_datadir}/selinux/packages/pgpool_II_sshd_fix.pp
%endif
%config(noreplace) %{_sysconfdir}/sysconfig/%{name}

%files devel
%{_includedir}/libpcp_ext.h
%{_includedir}/pcp.h
%{_includedir}/pool_process_reporting.h
%{_includedir}/pool_type.h

%files -n %{sname}-pcp
%{_bindir}/pcp_attach_node
%{_bindir}/pcp_detach_node
%{_bindir}/pcp_health_check_stats
%{_bindir}/pcp_invalidate_query_cache
%{_bindir}/pcp_log_rotate
%{_bindir}/pcp_node_count
%{_bindir}/pcp_node_info
%{_bindir}/pcp_pool_status
%{_bindir}/pcp_proc_count
%{_bindir}/pcp_proc_info
%{_bindir}/pcp_promote_node
%{_bindir}/pcp_recovery_node
%{_bindir}/pcp_reload_config
%{_bindir}/pcp_stop_pgpool
%{_bindir}/pcp_watchdog_info
%{_bindir}/wd_cli
%{_libdir}/libpgpoolpcp.so*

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

* Thu Dec 10 2026 Devrim Gunduz <devrim@gunduz.org> - 4.7.4-1PGDG
- Update to 4.7.4 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-7-4.html
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/864

* Wed Nov 4 2026 Devrim Gunduz <devrim@gunduz.org> - 4.7.3-5PGDG
- EL-10 and Fedora 44+: Ship a local SELinux policy module (loaded in %%post)
  that allows sshd_session_t to search/read postgresql_db_t, fixing SSH
  pubkey auth for the postgres user via ~/.ssh/authorized_keys (used by
  the failover and online recovery scripts) on pgpool-II hosts without a
  postgresqlNN-server package (which ships the same rules). Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/533

* Thu Oct 29 2026 Devrim Gunduz <devrim@gunduz.org> - 4.7.3-4PGDG
- Bump up release to avoid duplicate builds on RHEL 10.

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 4.7.3-3PGDG
- RHEL 10: Build against pgdg-libmemcached-awesome (installed under
  /usr/pgdg-libmemcached), so that pgpool-II does not need the EPEL
  libmemcached-awesome package anymore. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Sat Oct 3 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.3-2PGDG
- Add %%check, running upstream's regression suite (src/test/regression)
  against a scratch installation, except two watchdog tests that cannot
  work in a build environment. It is disabled by default; enable it with
  --define 'runselftest 1'. It uses fixed ports from 11000 up, so do not
  run two such builds on one host at a time.

* Fri Oct 2 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.3-1PGDG
- Update to 4.7.3 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-7-3.html
  Fixes CVE-2026-92867, CVE-2026-92868, CVE-2026-92869, CVE-2026-92870,
  CVE-2026-92871, CVE-2026-92872 and CVE-2026-92873.

* Thu Sep 10 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.2-4PGDG
- Add missing BR

* Fri Aug 28 2026 Devrim Gündüz <devrim@gunduz.org> - 4.7.2-3PGDG
- Add RestartSec and StartLimitIntervalSec/StartLimitBurst to the
  service file, so that Restart=on-failure cannot crash-loop
  indefinitely. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/191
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

* Wed Dec 24 2025 Devrim Gündüz <devrim@gunduz.org> - 4.7.0-2PGDG
- Add Restart=on-failure to unit file. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/127

* Tue Dec 23 2025 Devrim Gündüz <devrim@gunduz.org> - 4.7.0-1PGDG
- Update to 4.7.0 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-7-0.html

* Tue Dec 16 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.5-1PGDG
- Update to 4.6.5 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-6-5.html

* Wed Dec 3 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.4-1PGDG
- Update to 4.6.4 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-6-4.html

* Wed Nov 5 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.3-4PGDG
- Rebuild against OpenSSL 3 on SLES 15

* Sat Nov 1 2025 Devrim Gündüz <devrim@gunduz.org> - 4.6.3-3PGDG
- Add sysusers.d and tmpfiles.d config file to allow rpm to create
  users/groups automatically.
- Modernise openssl related dependencies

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

* Sat Jul 13 2024 Devrim Gündüz <devrim@gunduz.org> - 4.5.2-1PGDG
- Update to 4.5.2 per changes described at:
  https://www.pgpool.net/docs/latest/en/html/release-4-5-2.html

* Thu Feb 29 2024 Devrim Gündüz <devrim@gunduz.org> - 4.5.1-1PGDG
- Update to 4.5.1

* Mon Jan 29 2024 Devrim Gündüz <devrim@gunduz.org> - 4.5.0-1PGDG
- Update to 4.5.0
- Add PGDG branding
- Spec file cleanup
- Fix rpmlint warnings

* Mon Apr 24 2023 Devrim Gunduz <devrim@gunduz.org> - 4.4.2-1.1
- Modernise %%patch usage, which has been deprecated in Fedora 38

* Mon Jan 23 2023 Devrim Gündüz <devrim@gunduz.org> - 4.4.2-1
- Update to 4.4.2

* Sun Dec 25 2022 Devrim Gündüz <devrim@gunduz.org> - 4.4.1-1
- Update to 4.4.1

* Tue Dec 20 2022 Devrim Gündüz <devrim@gunduz.org> - 4.4.0-1
- Update to 4.4.0

* Tue Dec 6 2022 Devrim Gündüz <devrim@gunduz.org> - 4.3.3-2
- Remove Advance Toolchain support from RHEL 7 - ppc64le.

* Fri Sep 9 2022 Devrim Gündüz <devrim@gunduz.org> - 4.3.3-1
- Update to 4.3.3
- Build with --with-ldap, per #7687 .

* Thu May 19 2022 Devrim Gündüz <devrim@gunduz.org> - 4.3.2-1
- Updare to 4.3.2

* Mon Feb 21 2022 Devrim Gündüz <devrim@gunduz.org> - 4.3.1-1
- Updare to 4.3.1

* Tue Dec 7 2021 Devrim Gündüz <devrim@gunduz.org> - 4.3.0-1
- Initial packaging for 4.3 series.


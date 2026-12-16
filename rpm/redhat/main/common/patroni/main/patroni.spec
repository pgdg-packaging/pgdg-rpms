%pgdg_python3_setup

%{!?runselftest:%global runselftest 0}

%global python3_sitelib %(%{__python3} -Esc "import sysconfig; print(sysconfig.get_path('purelib', vars={'platbase': '/usr', 'base': '%{_prefix}'}))")

Summary:	A Template for PostgreSQL HA with ZooKeeper, etcd or Consul
Name:		patroni
Version:	5.0.0
Release:	1PGDG%{?dist}
License:	MIT
Source0:	https://github.com/patroni/%{name}/archive/v%{version}.tar.gz
Source1:	%{name}.service
URL:		https://github.com/patroni/%{name}

BuildArch:	noarch

BuildRequires:	python%{python3_pkgversion}-devel
BuildRequires:	python%{python3_pkgversion}-pip
BuildRequires:	python%{python3_pkgversion}-setuptools
%if 0%{?rhel} || 0%{?amzn} || 0%{?suse_version}
# Older setuptools have no bdist_wheel of their own
BuildRequires:	python%{python3_pkgversion}-wheel
%endif
%if 0%{?rhel} && 0%{?rhel} <= 9
# pyproject_save_files runs with the non-default Python here, and needs its
# packaging module, which pyproject-rpm-macros only pulls in for the OS Python.
BuildRequires:	python%{python3_pkgversion}-packaging
%endif
BuildRequires:	systemd-rpm-macros
%if 0%{?suse_version}
BuildRequires:	python-rpm-macros
%else
BuildRequires:	pyproject-rpm-macros
%endif
%if %runselftest
BuildRequires:	python3-ydiff py-consul
BuildRequires:	python%{python3_pkgversion}-etcd
%if 0%{?fedora} || 0%{?rhel} >= 10
BuildRequires:	python3-pytest python3-click python3-cryptography python3-psutil
BuildRequires:	python3-prettytable python3-pyyaml python3-urllib3
BuildRequires:	python3-psycopg2 python3-dateutil python3-requests
BuildRequires:	python3-boto3 python3-dns python3-kazoo
%endif
%if 0%{?rhel} && 0%{?rhel} <= 9
BuildRequires:	python%{python3_pkgversion}-pytest python%{python3_pkgversion}-click
BuildRequires:	python%{python3_pkgversion}-cryptography python%{python3_pkgversion}-psutil
BuildRequires:	python%{python3_pkgversion}-prettytable python%{python3_pkgversion}-pyyaml
BuildRequires:	python%{python3_pkgversion}-urllib3 python%{python3_pkgversion}-psycopg2
BuildRequires:	python%{python3_pkgversion}-dateutil python%{python3_pkgversion}-requests
BuildRequires:	python%{python3_pkgversion}-boto3 python%{python3_pkgversion}-dns
BuildRequires:	python%{python3_pkgversion}-kazoo python%{python3_pkgversion}-six
BuildRequires:	python%{python3_pkgversion}-wcwidth
%endif
%if 0%{?rhel} == 8
# botocore needs it, but does not pull it in
BuildRequires:	python%{python3_pkgversion}-jmespath
%endif
%endif

Requires:	python%{python3_pkgversion}-six python%{python3_pkgversion}-dateutil
Requires:	python%{python3_pkgversion}-systemd

# This package comes from PGDG repository:
Requires:	python3-ydiff < 1.5
Requires:	python3-ydiff >= 1.4.2

%if 0%{?fedora} && 0%{?fedora} <= 44
Requires:	python3-click python3-cryptography >= 1.4 python3-psutil
Requires:	python3-prettytable python%{python3_pkgversion}-pyyaml
Requires:	python3-urllib3 >= 1.19.1 python3-psycopg2 python3-wcwidth
%endif

%if 0%{?rhel} && 0%{?rhel} <= 9
Requires:	python%{python3_pkgversion}-click >= 8.1.7
Requires:	python%{python3_pkgversion}-cryptography >= 1.4
Requires:	python%{python3_pkgversion}-prettytable
Requires:	python%{python3_pkgversion}-psutil
Requires:	python%{python3_pkgversion}-psycopg2
Requires:	python%{python3_pkgversion}-pyyaml
Requires:	python%{python3_pkgversion}-urllib3 >= 1.19.1
Requires:	python%{python3_pkgversion}-wcwidth
%endif

%if 0%{?rhel} && 0%{?rhel} == 10
Requires:	python3-click python%{python3_pkgversion}-cryptography >= 1.4
Requires:	python3-prettytable python%{python3_pkgversion}-pyyaml python3-psutil
Requires:	python%{python3_pkgversion}-urllib3 >= 1.19.1 python3-psycopg2
Requires:	python3-wcwidth
%endif

%if 0%{?suse_version} >= 1500
Requires:	python%{python3_pkgversion}-click python%{python3_pkgversion}-cryptography >= 1.4
Requires:	python%{python3_pkgversion}-psycopg2
Requires:	python%{python3_pkgversion}-psutil python%{python3_pkgversion}-PyYAML
Requires:	python%{python3_pkgversion}-prettytable python%{python3_pkgversion}-urllib3 >= 1.19.1
Requires:	python%{python3_pkgversion}-wcwidth
%endif

%description
Patroni is a template for you to create your own customized,
high-availability solution using Python and - for maximum accessibility - a
distributed configuration store like ZooKeeper, etcd, Consul or Kubernetes.
Database engineers, DBAs, DevOps engineers, and SREs who are looking to
quickly deploy HA PostgreSQL in the datacenter-or anywhere else-will
hopefully find it useful.

We call Patroni a "template" because it is far from being a
one-size-fits-all or plug-and-play replication system. It will have its own
caveats. Use wisely.

%package -n %{name}-consul
Summary:	Related components to use patroni with Consul
Requires:	%{name} = %{version}-%{release}
Requires:	consul py-consul >= 1.6.0

%if 0%{?fedora} && 0%{?fedora} <= 44
Requires:	python3-requests
%endif
%if 0%{?rhel} && 0%{?rhel} < 10
Requires:	python%{python3_pkgversion}-requests
%endif
%if 0%{?rhel} && 0%{?rhel} == 10
Requires:	python3-requests
%endif
%if 0%{?suse_version} >= 1500
Requires:	python%{python3_pkgversion}-requests
%endif

%description -n %{name}-consul
Meta package to pull consul related dependencies for patroni

%package -n %{name}-etcd
Summary:	Related components to use patroni with etcd
Requires:	%{name} = %{version}-%{release}
# This package comes from PGDG repository:
Requires:	python%{python3_pkgversion}-etcd >= 0.4.3

%if 0%{?fedora} && 0%{?fedora} <= 44
Requires:	python3-dns
%endif
%if 0%{?rhel} && 0%{?rhel} < 10
Requires:	python%{python3_pkgversion}-dns
%endif
%if 0%{?rhel} && 0%{?rhel} == 10
Requires:	python3-dns
%endif
%if 0%{?suse_version} >= 1500
Requires:	python%{python3_pkgversion}-dnspython
%endif

%description -n %{name}-etcd
Meta package to pull etcd related dependencies for patroni

%package -n %{name}-aws
Summary:	Related components to use patroni on AWS
Requires:	%{name} = %{version}-%{release}

%if 0%{?fedora} && 0%{?fedora} <= 44
Requires:	python3-boto3
%endif
%if 0%{?rhel} && 0%{?rhel} < 10
Requires:	python%{python3_pkgversion}-boto3
%endif
%if 0%{?rhel} && 0%{?rhel} == 10
Requires:	python3-boto3
%endif
%if 0%{?suse_version} >= 1500
Requires:	python%{python3_pkgversion}-boto3
%endif

%description -n %{name}-aws
Meta package to pull AWS related dependencies for patroni

%package -n %{name}-zookeeper
Summary:	Related components to use patroni with Zookeeper
Requires:	%{name} = %{version}-%{release}

%if 0%{?fedora} && 0%{?fedora} <= 44
Requires:	python3-kazoo >= 1.3.1
%endif
%if 0%{?rhel} && 0%{?rhel} <= 10
Requires:	python%{python3_pkgversion}-kazoo >= 1.3.1
%endif
%if 0%{?rhel} && 0%{?rhel} == 10
Requires:	python3-kazoo >= 1.3.1
%endif
%if 0%{?suse_version} >= 1500
Requires:	python%{python3_pkgversion}-kazoo >= 1.3.1
%endif

%description -n %{name}-zookeeper
Meta package to pull zookeeper related dependencies for patroni

%prep
%setup -q
%build
%pyproject_wheel

%install
%pyproject_install

# Install sample yml files:
%{__mkdir} -p %{buildroot}%{docdir}/%{name}
%{__cp} postgres0.yml postgres1.yml %{buildroot}%{docdir}/%{name}

# Install unit file:
%{__install} -d %{buildroot}%{_unitdir}
%{__install} -m 644 %{SOURCE1} %{buildroot}%{_unitdir}/%{name}.service

# We don't need to ship this file, per upstream:
%{__rm} -f %{buildroot}%{_bindir}/patroni_wale_restore

%check
%if %runselftest
# The Raft tests need pysyncobj, which is not packaged.
ignore="--ignore=tests/test_raft.py --ignore=tests/test_raft_controller.py"
# The validator tests bind to ::1, so they cannot pass in a build environment
# without IPv6, such as a mock chroot.
if ! %{__python3} -c 'import socket; socket.socket(socket.AF_INET6).bind(("::1", 0))' 2>/dev/null; then
	ignore="$ignore --ignore=tests/test_validator.py"
fi
%if 0%{?rhel} == 9
# botocore cannot be imported on RHEL 9, as there is no jmespath for
# Python 3.12 there.
ignore="$ignore --ignore=tests/test_aws.py"
%endif
%{__python3} -m pytest tests -p no:cacheprovider $ignore
%endif

%post
%{__mkdir} -p /var/log/patroni
%{__mkdir} -p /etc/patroni/callbacks
touch /etc/patroni/callbacks/callbacks.sh
if [ $1 -eq 1 ] ; then
   /bin/systemctl daemon-reload >/dev/null 2>&1 || :
   %if 0%{?suse_version}
   %if 0%{?suse_version} >= 1500
   %service_add_pre %{name}.service
   %endif
   %else
   %systemd_post %{name}.service
   %endif
fi

%preun
if [ $1 -eq 0 ] ; then
	# Package removal, not upgrade
	/bin/systemctl --no-reload disable %{name}.service >/dev/null 2>&1 || :
	/bin/systemctl stop %{name}.service >/dev/null 2>&1 || :
fi

%postun
 /bin/systemctl daemon-reload >/dev/null 2>&1 || :
if [ $1 -ge 1 ] ; then
	# Package upgrade, not uninstall. Restarting Patroni restarts (or fails
	# over) the PostgreSQL instance it manages, so let the operator opt out
	# by creating /etc/patroni/no-restart-on-upgrade.
	if [ -e %{_sysconfdir}/%{name}/no-restart-on-upgrade ] ; then
		echo "%{name}: %{_sysconfdir}/%{name}/no-restart-on-upgrade exists, not restarting %{name}.service. Restart it yourself to run the new version."
	else
		/bin/systemctl try-restart %{name}.service >/dev/null 2>&1 || :
	fi
fi

%files
%defattr(644,root,root,755)
%license LICENSE
%doc docs README.rst postgres0.yml postgres1.yml
%attr (755,root,root) %{_bindir}/patroni
%attr (755,root,root) %{_bindir}/patronictl
%attr (755,root,root) %{_bindir}/patroni_barman
%attr (755,root,root) %{_bindir}/patroni_raft_controller
%{_unitdir}/%{name}.service
%{python3_sitelib}/%{name}-%{version}.dist-info
%dir %{python3_sitelib}/%{name}/
%{python3_sitelib}/%{name}/*

%files -n %{name}-aws
%attr (755,root,root) %{_bindir}/patroni_aws

%files -n %{name}-consul

%files -n %{name}-etcd

%files -n %{name}-zookeeper

%changelog
* Wed Dec 16 2026 Devrim Gunduz <devrim@gunduz.org> - 5.0.0-1PGDG
- Update to 5.0.0, per changes described at:
  https://github.com/patroni/patroni/blob/master/docs/releases.rst#version-500
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/923

* Tue Dec 15 2026 Devrim Gunduz <devrim@gunduz.org> - 4.1.6-1PGDG
- Update to 4.1.6, per changes described at:
  https://github.com/patroni/patroni/blob/master/docs/releases.rst#version-416
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/901

* Wed Nov 18 2026 Devrim Gunduz <devrim@gunduz.org> - 4.1.5-9PGDG
- Do not restart patroni.service on package upgrade when
  /etc/patroni/no-restart-on-upgrade exists. Restarting Patroni stops the
  PostgreSQL instance it manages, so a routine upgrade caused a failover
  or an outage at a point the operator does not control. The default
  behaviour is unchanged. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/630
- BuildRequire python3.12-packaging on RHEL 8 and 9: pyproject_save_files
  needs it, so clean builds failed in %%install.

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 4.1.5-8PGDG
- Use %%pgdg_python3_setup from pgdg-srpm-macros 2.5.0 instead of the
  per-distro Python block and the __ospython macro. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Sun Oct 11 2026 Devrim Gunduz <devrim@gunduz.org> - 4.1.5-7PGDG
- Build the python311 flavor on SLES 15. The SUSE pyproject macros built
  for the default python3 (3.6), so the build failed there. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/226

* Fri Oct 2 2026 Devrim Gündüz <devrim@gunduz.org> - 4.1.5-6PGDG
- Build and install with the %%pyproject_wheel and %%pyproject_install
  macros instead of "setup.py install", which is deprecated (rpmlint's
  python-setup-install warning). Use %%{__python3} for the interpreter
  on every distro, as these macros do, instead of our own %%{__ospython}.

* Fri Oct 2 2026 Devrim Gündüz <devrim@gunduz.org> - 4.1.5-5PGDG
- Add %%check, running the upstream tests with pytest. It is disabled by
  default; enable it with --define 'runselftest 1'.

* Thu Sep 10 2026 Devrim Gündüz <devrim@gunduz.org> - 4.1.5-4PGDG
- Add missing BR

* Fri Aug 28 2026 Devrim Gündüz <devrim@gunduz.org> - 4.1.5-3PGDG
- Drop the dead Restart=on-failure line from the service file: it was
  immediately overridden by the later, intentional Restart=no, which
  made the earlier directive misleading and gave the false
  impression the service could crash-loop. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/191

* Tue Aug 25 2026 Devrim Gündüz <devrim@gunduz.org> - 4.1.5-2PGDG
- Build against the python3.13 alt-stack on Amazon Linux 2023, to keep
  the Python stack consistent across all packages in the repo. Note:
  the per-distro Requires blocks (click, cryptography, psutil, etc.)
  still don't cover amzn and need a follow-up.

* Wed Aug 12 2026 Devrim Gündüz <devrim@gunduz.org> - 4.1.5-1PGDG
- Update to 4.1.5, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-415

* Tue Jul 7 2026 Devrim Gündüz <devrim@gunduz.org> - 4.1.4-1PGDG
- Update to 4.1.4, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-414

* Tue May 5 2026 Devrim Gündüz <devrim@gunduz.org> - 4.1.3-1PGDG
- Update to 4.1.3, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-413

* Tue Apr 28 2026 Devrim Gündüz <devrim@gunduz.org> - 4.1.2-3PGDG
- Use Python 3.14 on Fedora 44. Many BRs and Requires are not ready
  for 3.15.

* Thu Apr 23 2026 Devrim Gündüz <devrim@gunduz.org> - 4.1.2-2PGDG
- Add python3-systemd dependency. Per:
  https://github.com/patroni/patroni/issues/3591

* Wed Apr 22 2026 Devrim Gündüz <devrim@gunduz.org> - 4.1.2-1PGDG
- Update to 4.1.2, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-412

* Thu Apr 9 2026 Devrim Gündüz <devrim@gunduz.org> - 4.1.1-1PGDG
- Update to 4.1.1, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-411
- Update unit file per :
  https://github.com/patroni/patroni/commit/ff4db0ae71fa956ede7b2400d04a202d8468d616
  and per https://github.com/patroni/patroni/issues/3481
  Fixes: https://github.com/pgdg-packaging/pgdg-rpms/issues/178
- Add Fedora 44 support

* Wed Dec 24 2025 Devrim Gündüz <devrim@gunduz.org> - 4.1.0-4PGDG
- Add Restart=on-failure to unit file. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/127

* Tue Oct 28 2025 Devrim Gündüz <devrim@gunduz.org> - 4.1.0-3PGDG
- Add Fedora 43 support

* Sun Oct 5 2025 Devrim Gündüz <devrim@gunduz.org> - 4.1.0-2PGDG
- Add SLES 16 support

* Tue Sep 23 2025 Devrim Gündüz <devrim@gunduz.org> - 4.1.0-1PGDG
- Update to 4.1.0, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-410

* Tue Sep 23 2025 Devrim Gündüz <devrim@gunduz.org> - 4.0.7-1PGDG
- Update to 4.0.7, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-407

* Mon Sep 22 2025 Devrim Gunduz <devrim@gunduz.org> - 4.0.6-2PGDG.1
- Add Fedora 43 support

* Mon Aug 18 2025 Devrim Gündüz <devrim@gunduz.org> - 4.0.6-2PGDG
- Make sure that OS picks up the latest python3-ydiff package.
  Otherwise many patronictl commands will fail.

* Fri Jun 6 2025 Devrim Gündüz <devrim@gunduz.org> - 4.0.6-1PGDG
- Update to 4.0.6, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-406

* Wed May 21 2025 Devrim Gündüz <devrim@gunduz.org> - 4.0.5-6PGDG
- Fix -etcd subpackage dependencies.

* Tue May 20 2025 Devrim Gündüz <devrim@gunduz.org> - 4.0.5-5PGDG
- Add missing psycopg2 and wcwidth dependencies.

* Tue May 20 2025 Devrim Gündüz <devrim@gunduz.org> - 4.0.5-4PGDG
- Build Patroni with Python 3.12 on RHEL 8 and 9 and with Python 3.11
  on SLES 15. Also adjust dependencies for new Python versions.

* Sat Apr 19 2025 Devrim Gündüz <devrim@gunduz.org> - 4.0.5-3PGDG
- Rebuild on RHEL 8 because of an issue on the build instance

* Thu Apr 17 2025 Devrim Gündüz <devrim@gunduz.org> - 4.0.5-2PGDG
- Update/fix versions of some dependencies
- Switch from python-consul to py-consul

* Thu Feb 20 2025 Devrim Gündüz <devrim@gunduz.org> - 4.0.5-1PGDG
- Update to 4.0.5, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-405

* Mon Dec 16 2024 Devrim Gündüz <devrim@gunduz.org> - 4.0.4-2PGDG
- Update URL

* Fri Nov 22 2024 Devrim Gündüz <devrim@gunduz.org> - 4.0.4-1PGDG
- Update to 4.0.4, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-404

* Sat Oct 19 2024 Devrim Gündüz <devrim@gunduz.org> - 4.0.3-1PGDG
- Update to 4.0.3, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-403

* Tue Sep 17 2024 Devrim Gündüz <devrim@gunduz.org> - 4.0.2-1PGDG
- Update to 4.0.2, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-402

* Fri Aug 30 2024 Devrim Gündüz <devrim@gunduz.org> - 4.0.1-1PGDG
- Update to 4.0.1, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-401
- Fix boto3 dependency for the aws subpackage.

* Fri Aug 30 2024 Devrim Gündüz <devrim@gunduz.org> - 4.0.0-1PGDG
- Update to 4.0.0, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-400

* Fri Jul 12 2024 Devrim Gündüz <devrim@gunduz.org> - 3.3.2-1PGDG
- Update to 3.3.2, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-332

* Tue Jun 25 2024 Devrim Gündüz <devrim@gunduz.org> - 3.3.1-1PGDG
- Update to 3.3.1, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-331

* Fri Apr 5 2024 Devrim Gündüz <devrim@gunduz.org> - 3.3.0-1PGDG
- Update to 3.3.0, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-330

* Fri Jan 19 2024 Devrim Gündüz <devrim@gunduz.org> - 3.2.2-1PGDG
- Update to 3.2.2, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-322

* Mon Dec 4 2023 Devrim Gündüz <devrim@gunduz.org> - 3.2.1-1PGDG
- Update to 3.2.1, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-321

* Thu Oct 26 2023 Devrim Gündüz <devrim@gunduz.org> - 3.2.0-1PGDG
- Update to 3.2.0, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-320

* Wed Oct 4 2023 Devrim Gündüz <devrim@gunduz.org> - 3.1.2-1PGDG
- Update to 3.1.2, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-312

* Wed Sep 20 2023 Devrim Gündüz <devrim@gunduz.org> - 3.1.1-1PGDG
- Update to 3.1.1, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-311

* Fri Aug 4 2023 Devrim Gündüz <devrim@gunduz.org> - 3.1.0-1PGDG
- Update to 3.1.0, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-310
- Build package as noarch, per request and patch from Matt Baker:
  https://redmine.postgresql.org/issues/7833

* Thu Jul 20 2023 Devrim Gündüz <devrim@gunduz.org> - 3.0.4-1PGDG
- Update to 3.0.4, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-304

* Fri Jun 30 2023 Devrim Gündüz <devrim@gunduz.org> - 3.0.3-2PGDG
- Go back to psycopg2. There are some issues with psycopg3 (could be
  our package). Per report from Magnus Hagander.

* Tue Jun 27 2023 Devrim Gündüz <devrim@gunduz.org> - 3.0.3-1PGDG
- Update to 3.0.3, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-303
- Switch to psycopg3
- Add PGDG branding

* Fri Mar 31 2023 Devrim Gündüz <devrim@gunduz.org> - 3.0.2-1
- Update to 3.0.2, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-302

* Fri Mar 24 2023 Devrim Gündüz <devrim@gunduz.org> - 3.0.1-2
- Move urllib3 dependency to main package, per report from Matt Baker.
  Fixes https://redmine.postgresql.org/issues/7782 .

* Tue Feb 28 2023 Devrim Gündüz <devrim@gunduz.org> - 3.0.1-1
- Update to 3.0.1, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-301

* Wed Feb 15 2023 Devrim Gündüz <devrim@gunduz.org> - 3.0.0-2
- Fix post section, use actual directory names.

* Thu Feb 9 2023 Devrim Gündüz <devrim@gunduz.org> - 3.0.0-1
- Update to 3.0.0, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-300

* Thu Jan 5 2023 Devrim Gündüz <devrim@gunduz.org> - 2.1.7-2
- Add SLES 15 support

* Wed Jan 4 2023 Devrim Gündüz <devrim@gunduz.org> - 2.1.7-1
- Update to 2.1.7, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-217
- Remove etcd dependency from patroni-etcd subpackage, per:
  https://github.com/zalando/patroni/issues/2477

* Wed Nov 30 2022 Devrim Gündüz <devrim@gunduz.org> - 2.1.5-1
- Update to 2.1.5, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-215

* Sun Sep 4 2022 Devrim Gündüz <devrim@gunduz.org> - 2.1.4-2
- Now that we have etcd package in PGDG RHEL extras repo, patroni-etcd
  subpackage will pull it.

* Wed Jun 1 2022 Devrim Gündüz <devrim@gunduz.org> - 2.1.4-1
- Update to 2.1.4, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-214

* Mon Feb 28 2022 Devrim Gündüz <devrim@gunduz.org> - 2.1.3-1
- Update to 2.1.3, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-213

* Mon Dec 6 2021 Devrim Gündüz <devrim@gunduz.org> - 2.1.2-1
- Update to 2.1.2, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-212

* Fri Oct 1 2021 Devrim Gündüz <devrim@gunduz.org> - 2.1.1-2
- Create log directory, per Seda Halaçlı.

* Wed Sep 1 2021 Devrim Gündüz <devrim@gunduz.org> - 2.1.1-1
- Update to 2.1.1, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-211

* Tue Jul 6 2021 Devrim Gündüz <devrim@gunduz.org> - 2.1.0-1
- Update to 2.1.0, per changes described at:
  https://github.com/zalando/patroni/blob/master/docs/releases.rst#version-210

* Wed May 26 2021 Devrim Gündüz <devrim@gunduz.org> - 2.0.2-2
- Specify absolute path in WorkingDirectory in the unit file, per:
  https://github.com/zalando/patroni/issues/1688
  https://redmine.postgresql.org/issues/6490

* Mon Feb 22 2021 Devrim Gündüz <devrim@gunduz.org> - 2.0.2-1
- Update to 2.0.2

* Mon Oct 12 2020 Devrim Gündüz <devrim@gunduz.org> - 2.0.1-4
- Add python3-requests dependency, per Julian Markwort

* Thu Oct 1 2020 Devrim Gündüz <devrim@gunduz.org> - 2.0.1-3
- Make sure that we require ydiff >= 1.2.

* Thu Oct 1 2020 Devrim Gündüz <devrim@gunduz.org> - 2.0.1-2
- Add another missing dependency

* Thu Oct 1 2020 Devrim Gündüz <devrim@gunduz.org> - 2.0.1-1
- Update to 2.0.1

* Mon Sep 7 2020 Devrim Gündüz <devrim@gunduz.org> - 2.0.0-2
- Fix another missing dependency (needed by urllib3)

* Mon Sep 7 2020 Devrim Gündüz <devrim@gunduz.org> - 2.0.0-1
- Update to 2.0.0
- Fix missing dependencies, per Alexandre Pereira

* Thu Aug 6 2020 Devrim Gündüz <devrim@gunduz.org> - 1.6.5-4
- Fix RHEL 7 dependencies

* Thu Aug 6 2020 Devrim Gündüz <devrim@gunduz.org> - 1.6.5-3
- Add unit file, per Hüseyin.
- Install sample config files, per Hüseyin.
- Fix BR and Requires, per Alexander.

* Thu Aug 6 2020 Devrim Gündüz <devrim@gunduz.org> - 1.6.5-2
- Add missing requires, per Hüseyin Sönmez.
- Create (meta) subpacakges for consul, etcd, aws and zookeeper,
  per discussion with Hüseyin.

* Wed Aug 5 2020 Devrim Gündüz <devrim@gunduz.org> - 1.6.5-1
- Initial packaging for PostgreSQL RPM repository

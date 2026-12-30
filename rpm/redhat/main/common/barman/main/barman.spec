%pgdg_python3_setup

%{!?runselftest:%global runselftest 0}

%{expand: %%global pybasever %(echo `%{__python3} -c "import sys; sys.stdout.write(sys.version[:4])"`)}

%global python_sitelib %(%{__python3} -c "import sysconfig; print(sysconfig.get_path('purelib', vars={'platbase': '%{_prefix}', 'base': '%{_prefix}'}))")

Summary:	Backup and Recovery Manager for PostgreSQL
Name:		barman
Version:	3.21.1
Release:	42PGDG%{?dist}
License:	GPLv3
Url:		https://www.pgbarman.org/
Source0:	https://github.com/EnterpriseDB/%{name}/archive/refs/tags/release/%{version}.tar.gz
Source1:	%{name}.logrotate
Source2:	%{name}.cron
Source3:	%{name}-sysusers.conf
Source4:	%{name}-tmpfiles.d
Patch0:		barman-use-setuptools-build-backend.patch
# Only applied on RHEL and AL 2023, where setuptools is older than 77 and does not know the
# SPDX license expression and license-files of pyproject.toml. It is listed on
# every distro, so that the SRPM always carries it.
Patch1:		barman-use-legacy-license-metadata.patch
BuildArch:	noarch

BuildRequires:	python%{python3_pkgversion}-devel
BuildRequires:	python%{python3_pkgversion}-pip
BuildRequires:	python%{python3_pkgversion}-setuptools
%if 0%{?rhel} || 0%{?amzn}
# setuptools before 70.1 (68 on RHEL 8/9, 69 on RHEL 10 and AL 2023) has no bdist_wheel of its own
BuildRequires:	python%{python3_pkgversion}-wheel
%endif
%if 0%{?rhel} && 0%{?rhel} <= 9
# pyproject_save_files runs with the non-default Python here, and needs its
# packaging module, which pyproject-rpm-macros only pulls in for the OS Python.
BuildRequires:	python%{python3_pkgversion}-packaging
%endif
BuildRequires:	systemd-rpm-macros
%if 0%{?suse_version} >= 1600
BuildRequires:	python-rpm-macros
%else
BuildRequires:	pyproject-rpm-macros
%endif

%if %runselftest
%if 0%{?fedora} || 0%{?rhel} >= 10
BuildRequires:	python3-pytest python3-psycopg2 python3-dateutil
BuildRequires:	python3-argcomplete python3-lz4 python3-zstandard
BuildRequires:	python3-snappy python3-cramjam python3-boto3
BuildRequires:	python3-azure-identity python3-azure-storage-blob
BuildRequires:	python3-azure-mgmt-compute python3-google-cloud-storage
%endif
# Fedora 45 does not have python3-mock, %%check uses unittest.mock there:
%if 0%{?fedora} && 0%{?fedora} <= 44
BuildRequires:	python3-mock
%endif
%if 0%{?rhel} && 0%{?rhel} <= 9
BuildRequires:	python%{python3_pkgversion}-pytest python%{python3_pkgversion}-psycopg2
BuildRequires:	python%{python3_pkgversion}-dateutil python%{python3_pkgversion}-lz4
BuildRequires:	python%{python3_pkgversion}-zstandard python%{python3_pkgversion}-boto3
BuildRequires:	python%{python3_pkgversion}-six
%endif
%endif

Requires:	rsync >= 3.0.4 file systemd
Requires:	python3-barman = %{version}
%if 0%{?suse_version}
# SUSE's rpm does not generate these from the sysusers.d file, unlike
# Fedora and RHEL. Without them, the user(barman) and group(barman)
# Requires of the files owned by barman cannot be resolved.
Provides:	user(barman) group(barman)
%endif

%description
Barman (Backup and Recovery Manager) is an open-source administration tool for
disaster recovery of PostgreSQL servers written in Python. It allows your
organization to perform remote backups of multiple servers in business
critical environments to reduce risk and help DBAs during the recovery phase.

Barman is distributed under GNU GPL 3 and maintained by EnterpriseDB.

%package -n barman-cli
Summary:	Client Utilities for Barman, Backup and Recovery Manager for PostgreSQL
Requires:	python3-barman = %{version}
%description -n barman-cli
Client utilities for the integration of Barman in PostgreSQL clusters.

%package -n python3-barman
Summary:	The shared libraries required for Barman family components
Requires:	python%{python3_pkgversion}-setuptools

%if 0%{?rhel} && 0%{?rhel} <= 9
Requires:	python%{python3_pkgversion}-dateutil
Requires:	python%{python3_pkgversion}-lz4
Requires:	python%{python3_pkgversion}-psycopg2 >= 2.9.9
Requires:	python%{python3_pkgversion}-six
Requires:	python%{python3_pkgversion}-zstandard
%endif

%if 0%{?amzn}
Requires:	python%{python3_pkgversion}-dateutil
Requires:	python%{python3_pkgversion}-lz4
Requires:	python%{python3_pkgversion}-psycopg2 >= 2.9.9
Requires:	python%{python3_pkgversion}-six
Requires:	python%{python3_pkgversion}-zstandard
%endif

%if 0%{?fedora} && 0%{?fedora} >= 43
Requires:	python3-argcomplete python3-dateutil
Requires:	python3-psycopg2 >= 2.9.9 python3-six
Requires:	python3-lz4 python3-zstandard
%endif

%if 0%{?rhel} && 0%{?rhel} >= 10
Requires:	python3-argcomplete python3-dateutil
Requires:	python3-psycopg2 >= 2.9.9 python3-six
Requires:	python3-lz4 python3-zstandard
%endif

%if 0%{?suse_version} >= 1600
Requires:	python%{python3_pkgversion}-argcomplete
Requires:	python%{python3_pkgversion}-lz4
Requires:	python%{python3_pkgversion}-python-dateutil
Requires:	python%{python3_pkgversion}-psycopg2 >= 2.9.9
Requires:	python%{python3_pkgversion}-six
Requires:	python%{python3_pkgversion}-zstandard
%endif

%description -n python3-barman
Python libraries used by Barman.

%prep
%setup -q -n barman-release-%{version}
%patch -P0 -p0
%if 0%{?rhel} || 0%{?amzn}
%patch -P1 -p0
%endif

%build
%pyproject_wheel

%install
%pyproject_install
%{__mkdir} -p %{buildroot}%{_sysconfdir}/bash_completion.d
%{__mkdir} -p %{buildroot}%{_sysconfdir}/cron.d/
%{__mkdir} -p %{buildroot}%{_sysconfdir}/logrotate.d/
%{__mkdir} -p %{buildroot}%{_sysconfdir}/barman.d/
%{__mkdir} -p %{buildroot}/var/lib/barman
%{__mkdir} -p %{buildroot}/var/log/barman
%{__install} -pm 644 docs/barman.conf %{buildroot}%{_sysconfdir}/barman.conf
%{__install} -pm 644 docs/barman.d/* %{buildroot}%{_sysconfdir}/barman.d/
%{__install} -pm 644 scripts/barman.bash_completion %{buildroot}%{_sysconfdir}/bash_completion.d/barman
%{__install} -pm 644 %{SOURCE1} %{buildroot}%{_sysconfdir}/logrotate.d/barman
%{__install} -pm 644 %{SOURCE2} %{buildroot}%{_sysconfdir}/cron.d/barman
touch %{buildroot}/var/log/barman/barman.log

# Install sysusers.d config file to allow rpm to create users/groups automatically.
%{__install} -m 0644 -D %{SOURCE3} %{buildroot}%{_sysusersdir}/%{name}-pgdg.conf

%{__mkdir} -p %{buildroot}/%{_tmpfilesdir}
%{__install} -m 0644 %{SOURCE4} %{buildroot}/%{_tmpfilesdir}/%{name}.conf

%check
%if %runselftest
# The tests use the mock module, which is not available for every Python
# stack we build with. It is a backport of unittest.mock, so use that under
# its name where it is missing.
if ! %{__python3} -c 'import mock' 2>/dev/null; then
	%{__mkdir} -p mock-shim/mock
	cat > mock-shim/mock/__init__.py <<SHIM
import sys
import unittest.mock

unittest.mock.mock = unittest.mock
sys.modules["mock"] = sys.modules["mock.mock"] = unittest.mock
SHIM
	export PYTHONPATH=$PWD/mock-shim
fi
# Run pytest by its executable: one test compares the program name in a help
# output, which is different with "python -m pytest" as of Python 3.14.
# RHEL 8 and 9 have no SDKs of Azure and Google Cloud, snappy and cramjam for
# Python 3.12, and botocore cannot be imported there (no jmespath on RHEL 9),
# so the tests of the cloud support are skipped there.
PYTHONPATH=%{buildroot}%{python_sitelib}${PYTHONPATH:+:$PYTHONPATH} pytest-%{pybasever} tests \
%if 0%{?rhel} && 0%{?rhel} <= 9
	--ignore-glob='tests/test_*cloud*.py' \
	--ignore=tests/test_compressor.py \
	--ignore=tests/test_infofile.py \
	--ignore=tests/test_output.py \
	-k 'not cloud_backup_data_check_object_lock and not (TestSnapshotBackupExecutor and test_check_skipped_if_server_disabled)' \
%endif
	-p no:cacheprovider
%endif

%pre
%sysusers_create_package %{name} %SOURCE3

%files
%defattr(-,root,root)
%doc RELNOTES.md README.rst
%{_bindir}/%{name}
%config(noreplace) %{_sysconfdir}/bash_completion.d/
%config(noreplace) %{_sysconfdir}/%{name}.conf
%config(noreplace) %{_sysconfdir}/cron.d/%{name}
%config(noreplace) %{_sysconfdir}/logrotate.d/%{name}
%config(noreplace) %{_sysconfdir}/barman.d/
%{_tmpfilesdir}/%{name}.conf
%{_sysusersdir}/%{name}-pgdg.conf
%attr(700,barman,barman) %dir /var/lib/%{name}
%attr(755,barman,barman) %dir /var/log/%{name}
%attr(600,barman,barman) %ghost /var/log/%{name}/%{name}.log

%files -n barman-cli
%defattr(-,root,root)
%doc RELNOTES.md README.rst
%{_bindir}/barman-cloud-backup
%{_bindir}/barman-cloud-backup-delete
%{_bindir}/barman-cloud-backup-keep
%{_bindir}/barman-cloud-backup-list
%{_bindir}/barman-cloud-backup-show
%{_bindir}/barman-cloud-check-wal-archive
%{_bindir}/barman-cloud-restore
%{_bindir}/barman-cloud-wal-archive
%{_bindir}/barman-cloud-wal-restore
%{_bindir}/barman-wal-archive
%{_bindir}/barman-wal-restore

%files -n python3-barman
%defattr(-,root,root)
%doc RELNOTES.md README.rst
%{python_sitelib}/%{name}-%{version}.dist-info
%{python_sitelib}/%{name}/

%changelog
* Wed Dec 30 2026 Devrim Gunduz <devrim@gunduz.org> - 3.21.1-42PGDG
- Update to 3.21.1 per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%%2F3.21.1
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/1003
- Do not BuildRequire python3-mock for the tests on Fedora 45, which does
  not have it. %%check already falls back to unittest.mock.

* Wed Nov 18 2026 Devrim Gündüz <devrim@gunduz.org> - 3.21.0-43PGDG
- Provide user(barman) and group(barman) on SUSE, where rpm does not
  generate them from the sysusers.d file, so that barman can be installed.

* Wed Nov 18 2026 Devrim Gündüz <devrim@gunduz.org> - 3.21.0-42PGDG
- Update to 3.21.0 per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%%2F3.21.0
- Refresh the setuptools build backend patch: upstream raised the uv_build
  upper bound.
- BuildRequire python3.12-packaging on RHEL 8 and 9: pyproject_save_files
  needs it.

* Wed Oct 28 2026 Devrim Gündüz <devrim@gunduz.org> - 3.20.1-44PGDG
- Use %%pgdg_python3_setup from pgdg-srpm-macros 2.5.0 instead of the
  per-distro Python block and the __ospython macro. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Fri Oct 2 2026 Devrim Gündüz <devrim@gunduz.org> - 3.20.1-43PGDG
- Add %%check, running the upstream tests with pytest. It is disabled by
  default; enable it with --define 'runselftest 1'.

* Tue Sep 29 2026 Devrim Gündüz <devrim@gunduz.org> - 3.20.1-42PGDG
- Update to 3.20.1, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.20.1
  This release fixes CVE-2026-93853: Barman trusted the snapshot
  identifiers in the backup catalog, so anyone able to overwrite it could
  make Barman delete unrelated cloud snapshots with its own credentials.
- Drop the FreeBSD classifier fix from the build backend patch, as
  upstream fixed it.
- Refresh the legacy license metadata patch for 3.20.1, with less
  context, so that it no longer includes the version line.

* Thu Sep 10 2026 Devrim Gündüz <devrim@gunduz.org> - 3.20.0-43PGDG
- Add missing BR
- Build with setuptools instead of uv_build, using a patch that switches the
  build backend in pyproject.toml, so that python3-uv-build is not needed as a
  BR on any distro. The same patch fixes the "Operating System :: BSD ::
  FreeBSD" classifier (the valid one is "Operating System :: POSIX :: BSD ::
  FreeBSD"), which setuptools rejects when python3-trove-classifiers is
  installed, while uv_build did not check it.
- On RHEL and AL 2023, use the older license metadata form of pyproject.toml with a second
  patch, as the setuptools there (68 on RHEL 8/9, 69 on RHEL 10) is older than
  77 and rejects the SPDX license expression. Also add the wheel BR there, as
  those setuptools versions cannot build a wheel without it.
- Find the site-packages directory with sysconfig instead of distutils, which
  Python 3.12+ does not have (it only worked through the setuptools shim).
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/231

* Fri Aug 28 2026 Devrim Gündüz <devrim@gunduz.org> - 3.20.0-42PGDG
- Update to 3.20.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.20.0
- Drop SLES 15 support, as this version requires Python 3.12+

* Tue Aug 25 2026 Devrim Gündüz <devrim@gunduz.org> - 3.19.1-43PGDG
- Build against the python3.13 alt-stack on Amazon Linux 2023, to keep
  the Python stack consistent across all packages in the repo.

* Wed May 27 2026 Devrim Gündüz <devrim@gunduz.org> - 3.19.1-42PGDG
- Update to 3.19.1, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.19.1

* Wed May 20 2026 Devrim Gündüz <devrim@gunduz.org> - 3.19.0-42PGDG
- Update to 3.19.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.19.0

* Tue Apr 28 2026 Devrim Gündüz <devrim@gunduz.org> - 3.18.0-43PGDG
- Use Python 3.14 on Fedora 44. Many BRs and Requires are not ready
  for 3.15.

* Fri Mar 13 2026 Devrim Gündüz <devrim@gunduz.org> - 3.18.0-42PGDG
- Update to 3.18.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.18.0

* Tue Feb 10 2026 Devrim Gündüz <devrim@gunduz.org> - 3.17.0-43PGDG
- Add Fedora 44 support

* Wed Jan 7 2026 Devrim Gündüz <devrim@gunduz.org> - 3.17.0-42PGDG
- Update to 3.17.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.17.0

* Wed Nov 5 2025 Devrim Gündüz <devrim@gunduz.org> - 3.16.2-42PGDG
- Update to 3.16.2, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.16.2

* Wed Oct 15 2025 Devrim Gündüz <devrim@gunduz.org> - 3.16.1-42PGDG
- Update to 3.16.1, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.16.1

* Fri Oct 3 2025 Devrim Gündüz <devrim@gunduz.org> - 3.16.0-42PGDG
- Update to 3.16.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.16.0

* Tue Sep 23 2025 Devrim Gündüz <devrim@gunduz.org> - 3.15.0-44PGDG
- Add sysusers.d and tmpfiles.d config file to allow rpm to create
  users/groups automatically.

* Sun Sep 21 2025 Devrim Gündüz <devrim@gunduz.org> - 3.15.0-43PGDG
- Add Fedora 43 support

* Thu Aug 7 2025 Devrim Gündüz <devrim@gunduz.org> - 3.15.0-42PGDG
- Update to 3.15.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.15.0

* Thu Jun 19 2025 Devrim Gündüz <devrim@gunduz.org> - 3.14.1-42PGDG
- Update to 3.14.1, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.14.1

* Fri Jun 13 2025 Devrim Gündüz <devrim@gunduz.org> - 3.14.0-45PGDG
- Add file to Requires per:
  https://github.com/pgdg-packaging/pgdg-rpms/issues/44

* Tue May 27 2025 Devrim Gündüz <devrim@gunduz.org> - 3.14.0-44PGDG
- Add lz4 and zstandard dependencies per:
  https://github.com/pgdg-packaging/pgdg-rpms/issues/33

* Wed May 21 2025 Devrim Gündüz <devrim@gunduz.org> - 3.14.0-43PGDG
- Fix setuptools dependency of python3-barman package. Per report from
  Matthew Gwillam-Kelly

* Fri May 16 2025 Devrim Gündüz <devrim@gunduz.org> - 3.14.0-42PGDG
- Update to 3.14.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.14.0
- Build with Python 3.12 on RHEL 9 & 8 and Python 3.11 on SLES 15.

* Mon May 5 2025 Devrim Gündüz <devrim@gunduz.org> - 3.13.3-43PGDG
- Rebuild on RHEL 8 per:
  https://github.com/EnterpriseDB/barman/issues/1084
  https://github.com/pgdg-packaging/pgdg-rpms/issues/5

* Thu Apr 24 2025 Devrim Gündüz <devrim@gunduz.org> - 3.13.3-42PGDG
- Update to 3.13.3, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.13.3

* Fri Mar 28 2025 Devrim Gündüz <devrim@gunduz.org> - 3.13.2-42PGDG
- Update to 3.13.2, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.13.2

* Sat Mar 22 2025 Devrim Gündüz <devrim@gunduz.org> - 3.13.1-42PGDG
- Update to 3.13.1, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.13.1

* Thu Feb 20 2025 Devrim Gündüz <devrim@gunduz.org> - 3.13.0-42PGDG
- Update to 3.13.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.13.0

* Sun Jan 5 2025 Devrim Gündüz <devrim@gunduz.org> - 3.12.1-43PGDG
- Add RHEL 10 support

* Mon Dec 9 2024 Devrim Gündüz <devrim@gunduz.org> - 3.12.1-42PGDG
- Update to 3.12.1, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.12.1

* Fri Nov 22 2024 Devrim Gündüz <devrim@gunduz.org> - 3.12.0-42PGDG
- Update to 3.12.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.12.0
- Remove RHEL 7 and SLES 12 bits

* Fri Aug 23 2024 Devrim Gündüz <devrim@gunduz.org> - 3.11.1-1PGDG
- Update to 3.11.1, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.11.1
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.11.0

* Mon Jun 17 2024 Devrim Gündüz <devrim@gunduz.org> - 3.10.1-1PGDG
- Update to 3.10.1, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.10.1

* Fri Feb 9 2024 Devrim Gündüz <devrim@gunduz.org> - 3.10.0-42PGDG
- Bump up release number to override OS packages.

* Mon Jan 29 2024 Devrim Gündüz <devrim@gunduz.org> - 3.10.0-1PGDG
- Update to 3.10.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.10.0
- Fix rpmlint warning

* Thu Oct 5 2023 Devrim Gündüz <devrim@gunduz.org> - 3.9.0-1PGDG
- Update to 3.9.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.9.0

* Wed Sep 13 2023 Devrim Gündüz <devrim@gunduz.org> - 3.8.0-1PGDG
- Update to 3.8.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.8.0

,* Wed Jul 26 2023 Devrim Gündüz <devrim@gunduz.org> - 3.7.0-1PGDG
- Update to 3.7.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.7.0
- Add PGDG branding

* Thu Jun 15 2023 Devrim Gündüz <devrim@gunduz.org> - 3.6.0-1
- Update to 3.6.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.6.0

* Thu May 25 2023 Devrim Gündüz <devrim@gunduz.org> - 3.5.0-3
- Fix RHEL 7 dependency

* Fri Mar 31 2023 Devrim Gündüz <devrim@gunduz.org> - 3.5.0-2
- Fix psycopg2 dependency version.

* Thu Mar 30 2023 Devrim Gündüz <devrim@gunduz.org> - 3.5.0-1
- Update to 3.5.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.5.0
- Remove Python2 support from the spec file. Upstream now supports
  Python 3.6+.

* Fri Jan 27 2023 Devrim Gündüz <devrim@gunduz.org> - 3.4.0-1
- Update to 3.4.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.4.0

* Wed Dec 14 2022 Devrim Gündüz <devrim@gunduz.org> - 3.3.0-1
- Update to 3.3.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.3.0

* Fri Oct 21 2022 Devrim Gündüz <devrim@gunduz.org> - 3.2.0-1
- Update to 3.2.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.2.0

* Fri Sep 16 2022 Devrim Gündüz <devrim@gunduz.org> - 3.1.0-1
- Update to 3.1.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.1.0

* Wed Jun 29 2022 Devrim Gündüz <devrim@gunduz.org> - 3.0.1-1
- Update to 3.0.1, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.0.1

* Fri Jun 24 2022 Devrim Gündüz <devrim@gunduz.org> - 3.0.0-1
- Update to 3.0.0, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F3.0.0

* Thu Mar 10 2022 Devrim Gündüz <devrim@gunduz.org> - 2.19-1
- Update to 2.19, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F2.19

* Mon Feb 21 2022 Devrim Gündüz <devrim@gunduz.org> - 2.18-2
- Remove argh dependency, per report from Michael Wallace.

* Mon Jan 24 2022 Devrim Gündüz <devrim@gunduz.org> - 2.18-1
- Update to 2.18, per changes described at:
  https://github.com/EnterpriseDB/barman/releases/tag/release%2F2.18

* Mon Dec 13 2021 Devrim Gündüz <devrim@gunduz.org> - 2.17-2
- Add argcomplete dependency to SLES 15, per report from
  Tiago ANASTACIO.

* Wed Dec 1 2021 Devrim Gündüz <devrim@gunduz.org> - 2.17-1
- Update to 2.17

* Mon Nov 29 2021 Devrim Gündüz <devrim@gunduz.org> - 2.16-2
- Un-break RHEL-7 upgrades.

* Mon Nov 29 2021 Devrim Gündüz <devrim@gunduz.org> - 2.16-1
- Update to 2.16

* Thu Nov 25 2021 Devrim Gündüz <devrim@gunduz.org> - 2.15-4
- Add RHEL 9 support

* Thu Nov 25 2021 Devrim Gündüz <devrim@gunduz.org> - 2.15-3
- Fix useradd for SLES

* Thu Nov 25 2021 Devrim Gündüz <devrim@gunduz.org> - 2.15-2
- Fix SLES 15 dependency

* Sat Oct 16 2021 Devrim Gündüz <devrim@gunduz.org> - 2.15-1
- Update to 2.15

* Thu Sep 23 2021 Devrim Gündüz <devrim@gunduz.org> - 2.14-1
- Update to 2.14

* Sun Aug 1 2021 Devrim Gündüz <devrim@gunduz.org> - 2.13-2
- Remove duplicate binaries from main package, per report from
  Abhijit Menon-Sen.

* Mon Jul 26 2021 Devrim Gündüz <devrim@gunduz.org> - 2.13-1
- Update to 2.13

* Thu Jul 1 2021 Devrim Gündüz <devrim@gunduz.org> - 2.12.1-1
- Update to 2.12.1
- Update Source URL

* Mon Nov 9 2020 Devrim Gündüz <devrim@gunduz.org> - 2.12-1
- Update to 2.12

* Fri Jul 10 2020 Devrim Gündüz <devrim@gunduz.org> - 2.11-1
- Update to 2.11

* Tue Dec 10 2019 Devrim Gündüz <devrim@gunduz.org> - 2.10-2
- Fix SLES 12 dependency.

* Tue Dec 10 2019 Devrim Gündüz <devrim@gunduz.org> - 2.10-1
- Update to 2.10, per changes described at:
  https://www.pgbarman.org/barman-2-10-released/#release-notes
- Add a temp patch, per https://redmine.postgresql.org/issues/4992#note-2
- Relax SLES 12 dependencies. Per #4910

* Mon Aug 5 2019 Devrim Gündüz <devrim@gunduz.org> - 2.9-2
- Un-break RHEL 6 packages. Per https://redmine.postgresql.org/issues/4767

* Mon Aug 5 2019 Devrim Gündüz <devrim@gunduz.org> - 2.9-1
- Update to 2.9

* Wed May 15 2019 Marco Nenciarini <marco.nenciarini@2ndquadrant.it> 2.8-1
- New upstream version 2.8
- Add python3-barman and barman-cli binaries
- Build with python3 on FC > 27 and RHEL >= 8

* Sun Mar 24 2019 Devrim Gündüz <devrim@gunduz.org> - 2.7-1
- Update to 2.7

* Tue Feb 5 2019 Devrim Gündüz <devrim@gunduz.org> - 2.6-1
- Update to 2.6

* Sat Dec 1 2018 Devrim Gündüz <devrim@gunduz.org> - 2.5-2
- Fix RHEL 6 builds

* Fri Nov 16 2018 Devrim Gündüz <devrim@gunduz.org> - 2.5-1
- Update to 2.5

* Mon Oct 15 2018 Devrim Gündüz <devrim@gunduz.org> - 2.4-1.1
- Rebuild against PostgreSQL 11.0

* Wed Jun 6 2018 - Devrim Gündüz <devrim@gunduz.org> 2.4-1
- Update to 2.4, per #3402
- Perform a cleanup in th spec file, use macros for some binaries, remove

* Wed Sep 13 2017 - Devrim Gündüz <devrim@gunduz.org> 2.3-1
- Update to 2.3, per #2682.
- Perform a cleanup in th spec file, use macros for some binaries, remove
  RHEL 5 references, and remove excessive macro usage in version and release
  number.
- Use separate sources for logrotate and cron files.

* Tue Jul 18 2017 - Devrim Gündüz <devrim@gunduz.org> 2.2-1
- Update to 2.2

* Fri Jan 6 2017 - Devrim Gündüz <devrim@gunduz.org> 2.1-1
- Update to 2.1

* Tue Sep 27 2016 - Gabriele Bartolini <gabriele.bartolini@2ndquadrant.it> 2.0-1
- New release 2.0-1
- Trim changelog for releases 1.X

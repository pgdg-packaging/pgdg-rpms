%pgdg_python3_setup

%global modname boto3

%{expand: %%global pybasever %(echo `%{__python3} -c "import sys; sys.stdout.write(sys.version[:4])"`)}
%global python3_sitelib %(%{__python3} -Esc "import sysconfig; print(sysconfig.get_path('purelib', vars={'platbase': '/usr', 'base': '%{_prefix}'}))")

%if 0%{?suse_version}
# SUSE only generates runtime Requires from the Python metadata when asked
# to; Fedora and RHEL do it by default.
%{?python_enable_dependency_generator}
%endif

Name:		python%{python3_pkgversion}-%{modname}
Version:	1.45.11
Release:	42PGDG%{?dist}
Summary:	The AWS SDK for Python

License:	Apache-2.0
URL:		https://github.com/boto/%{modname}
Source:		%{url}/archive/%{version}/%{modname}-%{version}.tar.gz
BuildArch:	noarch

BuildRequires:	python%{python3_pkgversion}-devel
BuildRequires:	python%{python3_pkgversion}-setuptools
%if 0%{?suse_version} >= 1500
BuildRequires:	python-rpm-macros
%endif
%if 0%{?suse_version} >= 1600
# SUSE's Python dependency generators. python3-devel pulls this in, but
# python%%{python3_pkgversion}-devel does not.
BuildRequires:	python-rpm-packaging
%endif

# Save space by hardlinking duplicate JSON resource files
BuildRequires:	hardlink

Requires:	python%{python3_pkgversion}-botocore
# The Python dependency generator of RHEL 8 does not run for python3.12,
# so add the runtime dependencies explicitly there.
%if 0%{?rhel} == 8
Requires:	python%{python3_pkgversion}-jmespath >= 0.7.1
Requires:	python%{python3_pkgversion}-s3transfer >= 0.19.0
%endif

%if 0%{?rhel} == 10
# Replace the EPEL package of the same module, which has the same files:
Obsoletes:	python3-boto3 < %{version}-%{release}
%endif

%description
Boto3 is the Amazon Web Services (AWS) Software Development Kit (SDK) for
Python, which allows Python developers to write software that makes use of
services like Amazon S3 and Amazon EC2.}

%prep
%setup -q -n %{modname}-%{version}

%build
%{__python3} setup.py build

%install
%{__python3} setup.py install --no-compile --root %{buildroot}
# Create __pycache__ directories and their contents in SLES *too*:
%if 0%{?suse_version}
%{expand:%%python%{python3_pkgversion}_compile}
%endif
%if 0%{?amzn} == 2023
# AL2023's brp-python-bytecompile doesn't auto-discover the python3.13
# alt-stack site-packages dir the way Fedora/RHEL's does, so __pycache__
# never gets populated. Bytecompile explicitly instead.
%py_byte_compile %{__python3} %{buildroot}%{python3_sitelib}/%{modname}
%endif


# This saves, as of this writing, roughly 300kB in duplicate JSON resource
# files. Note that rpmlint will complain about cross-directory hardlinks, but
# that these are not a problem because the contents of a directory owned by
# this package are guaranteed to be on a single filesystem.
hardlink -c '%{buildroot}%{python3_sitelib}/%{modname}'

%files
%doc CHANGELOG.rst
%doc README.rst
%license LICENSE
%{python3_sitelib}/%{modname}-%{version}-py%{pybasever}.egg-info/
%{python3_sitelib}/%{modname}/*.py*
%{python3_sitelib}/%{modname}/__pycache__/*.py*
%{python3_sitelib}/%{modname}/data/*
%{python3_sitelib}/%{modname}/examples/*
%{python3_sitelib}/%{modname}/docs/*.py*
%{python3_sitelib}/%{modname}/docs/__pycache__/*
%{python3_sitelib}/%{modname}/dynamodb/*.py*
%{python3_sitelib}/%{modname}/dynamodb/__pycache__/*
%{python3_sitelib}/%{modname}/ec2/*.py*
%{python3_sitelib}/%{modname}/ec2/__pycache__/*
%{python3_sitelib}/%{modname}/resources/*.py*
%{python3_sitelib}/%{modname}/resources/__pycache__/*
%{python3_sitelib}/%{modname}/s3/*.py*
%{python3_sitelib}/%{modname}/s3/__pycache__/*

%changelog
* Thu Dec 31 2026 Devrim Gunduz <devrim@gunduz.org> - 1.45.11-42PGDG
- Update to 1.45.11 per changes described at:
  https://pypi.org/project/boto3/1.45.11/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/1006

* Tue Dec 29 2026 Devrim Gunduz <devrim@gunduz.org> - 1.45.10-42PGDG
- Update to 1.45.10 per changes described at:
  https://pypi.org/project/boto3/1.45.10/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/996

* Mon Dec 28 2026 Devrim Gunduz <devrim@gunduz.org> - 1.45.9-42PGDG
- Update to 1.45.9 per changes described at:
  https://pypi.org/project/boto3/1.45.9/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/996

* Thu Dec 24 2026 Devrim Gunduz <devrim@gunduz.org> - 1.45.8-42PGDG
- Update to 1.45.8 per changes described at:
  https://pypi.org/project/boto3/1.45.8/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/947

* Wed Dec 23 2026 Devrim Gunduz <devrim@gunduz.org> - 1.45.7-42PGDG
- Update to 1.45.7 per changes described at:
  https://pypi.org/project/boto3/1.45.4/
  https://pypi.org/project/boto3/1.45.5/
  https://pypi.org/project/boto3/1.45.6/
  https://pypi.org/project/boto3/1.45.7/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/947

* Fri Dec 18 2026 Devrim Gunduz <devrim@gunduz.org> - 1.45.3-42PGDG
- Update to 1.45.3 per changes described at:
  https://pypi.org/project/boto3/1.45.3/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/947

* Thu Dec 17 2026 Devrim Gunduz <devrim@gunduz.org> - 1.45.2-42PGDG
- Update to 1.45.2 per changes described at:
  https://pypi.org/project/boto3/1.45.2/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/927

* Wed Dec 16 2026 Devrim Gunduz <devrim@gunduz.org> - 1.45.1-42PGDG
- Update to 1.45.1 per changes described at:
  https://pypi.org/project/boto3/1.45.1/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/918

* Tue Dec 15 2026 Devrim Gunduz <devrim@gunduz.org> - 1.45.0-42PGDG
- Update to 1.45.0 per changes described at:
  https://pypi.org/project/boto3/1.45.0/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/903

* Fri Dec 11 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.23-42PGDG
- Update to 1.44.23 per changes described at:
  https://pypi.org/project/boto3/1.44.23/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/875

* Thu Dec 10 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.22-42PGDG
- Update to 1.44.22 per changes described at:
  https://pypi.org/project/boto3/1.44.22/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/862

* Tue Dec 8 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.20-42PGDG
- Update to 1.44.20 per changes described at:
  https://pypi.org/project/boto3/1.44.20/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/836

* Sun Dec 6 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.19-42PGDG
- Update to 1.44.19 per changes described at:
  https://pypi.org/project/boto3/1.44.19/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/824

* Thu Dec 3 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.18-42PGDG
- Update to 1.44.18 per changes described at:
  https://pypi.org/project/boto3/1.44.18/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/793

* Tue Dec 1 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.17-42PGDG
- Update to 1.44.17 per changes described at:
  https://pypi.org/project/boto3/1.44.17/

* Tue Dec 1 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.16-42PGDG
- Update to 1.44.16 per changes described at:
  https://pypi.org/project/boto3/1.44.16/

* Mon Nov 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.15-42PGDG
- Update to 1.44.15 per changes described at:
  https://pypi.org/project/boto3/1.44.15/

* Sun Nov 29 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.13-42PGDG
- Update to 1.44.13 per changes described at:
  https://pypi.org/project/boto3/1.44.13/

* Thu Nov 26 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.12-42PGDG
- Update to 1.44.12 per changes described at:
  https://pypi.org/project/boto3/1.44.12/

* Wed Nov 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.11-42PGDG
- Update to 1.44.11 per changes described at:
  https://pypi.org/project/boto3/1.44.11/

* Mon Nov 23 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.10-42PGDG
- Update to 1.44.10 per changes described at:
  https://pypi.org/project/boto3/1.44.10/

* Sun Nov 22 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.9-42PGDG
- Update to 1.44.9 per changes described at:
  https://pypi.org/project/boto3/1.44.7/
  https://pypi.org/project/boto3/1.44.8/
  https://pypi.org/project/boto3/1.44.9/

* Thu Nov 19 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.6-42PGDG
- Update to 1.44.6 per changes described at:
  https://pypi.org/project/boto3/1.44.6/

* Tue Nov 17 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.5-42PGDG
- Update to 1.44.5 per changes described at:
  https://pypi.org/project/boto3/1.44.5/

* Tue Nov 17 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.4-42PGDG
- Update to 1.44.4 per changes described at:
  https://pypi.org/project/boto3/1.44.4/

* Sun Nov 15 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.3-42PGDG
- Update to 1.44.3 per changes described at:
  https://pypi.org/project/boto3/1.44.3/

* Fri Nov 13 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.2-42PGDG
- Update to 1.44.2 per changes described at:
  https://pypi.org/project/boto3/1.44.2/

* Wed Nov 11 2026 Devrim Gunduz <devrim@gunduz.org> - 1.44.0-42PGDG
- Update to 1.44.0 per changes described at:
  https://pypi.org/project/boto3/1.44.0/

* Tue Nov 10 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.127-42PGDG
- Update to 1.43.127 per changes described at:
  https://pypi.org/project/boto3/1.43.127/

* Sat Nov 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.126-42PGDG
- Update to 1.43.126 per changes described at:
  https://pypi.org/project/boto3/1.43.126/

* Fri Nov 6 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.125-42PGDG
- Update to 1.43.125 per changes described at:
  https://pypi.org/project/boto3/1.43.125/

* Thu Nov 5 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.124-42PGDG
- Update to 1.43.124 per changes described at:
  https://pypi.org/project/boto3/1.43.124/

* Sun Nov 1 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.123-42PGDG
- Update to 1.43.123 per changes described at:
  https://pypi.org/project/boto3/1.43.123/

* Fri Oct 30 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.122-42PGDG
- Update to 1.43.122 per changes described at:
  https://pypi.org/project/boto3/1.43.122/

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.120-43PGDG
- Use %%pgdg_python3_setup from pgdg-srpm-macros 2.5.0 instead of the
  per-distro Python block and the __ospython macro. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.120-42PGDG
- Update to 1.43.120 per changes described at:
  https://pypi.org/project/boto3/1.43.120/

* Tue Oct 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.119-42PGDG
- Update to 1.43.119 per changes described at:
  https://pypi.org/project/boto3/1.43.119/

* Sat Oct 24 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.118-42PGDG
- Add RHEL 10 support, without EPEL, and obsolete the EPEL python3-boto3
  package there. Start the release from 42, so that our packages win over
  EPEL's. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/422
- SLES 16: Generate the runtime Requires from the Python metadata, and
  BuildRequire python-rpm-packaging for the Python dependency generators.
  The package did not require s3transfer and jmespath there, so it could not be
  imported. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/427

* Fri Oct 23 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.118-1PGDG
- Update to 1.43.118 per changes described at:
  https://pypi.org/project/boto3/1.43.118/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/433

* Mon Oct 19 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.115-1PGDG
- Update to 1.43.115 per changes described at:
  https://pypi.org/project/boto3/1.43.115/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/405
- Add explicit runtime dependencies on RHEL 8, where the Python
  dependency generator does not run for python3.12.

* Wed Oct 14 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.114-1PGDG
- Update to 1.43.114 per changes described at:
  https://pypi.org/project/boto3/1.43.114/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/382

* Wed Oct 14 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.113-1PGDG
- Update to 1.43.113 per changes described at:
  https://pypi.org/project/boto3/1.43.113/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/374

* Mon Oct 12 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.112-1PGDG
- Update to 1.43.112 per changes described at:
  https://pypi.org/project/boto3/1.43.112/
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/365

* Fri Oct 9 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.111-1PGDG
- Update to 1.43.111 per changes described at:
  https://pypi.org/project/boto3/1.43.111/
- Bytecompile on SLES, too. The SLES 16 build never worked, because
  no __pycache__ files were created there.

* Fri Sep 11 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.83-2PGDG
- Remove Fedora <= 42 support
- Fix Fedora 44 mapped to python3.15 instead of python3.14
- Add missing BR (python3-setuptools)

* Mon Aug 31 2026 Devrim Gunduz <devrim@gunduz.org> - 1.43.83-1PGDG
- Update to 1.43.83 per changes described at:
  https://pypi.org/project/boto3/1.43.83/

* Fri Aug 28 2026 Devrim Gunduz <devrim@gunduz.org> - 1.38.19-6PGDG
- Package the .egg-info directory itself instead of globbing only its
  contents (egg-info/*), so RHEL/Fedora's pythondist.attr generator
  (which is anchored on the .egg-info directory entry) actually fires
  and emits the correct runtime Requires. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/226

* Tue Aug 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.38.19-5PGDG
- Explicitly bytecompile with %%py_byte_compile on Amazon Linux 2023.
  AL2023's brp-python-bytecompile doesn't auto-discover the python3.13
  alt-stack site-packages dir, so __pycache__ was never populated and
  the build failed with a missing-file error.

* Tue Aug 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.38.19-4PGDG
- Build against the python3.13 alt-stack on Amazon Linux 2023, to keep
  the Python stack consistent across all packages in the repo.

* Mon Feb 23 2026 Devrim Gunduz <devrim@gunduz.org> - 1.38.19-3PGDG
- Add Fedora 44 and SLES 16 support. Need it for an internal sync script
  on SLES 16.

* Mon Sep 22 2025 Devrim Gunduz <devrim@gunduz.org> - 1.38.19-2PGDG.1
- Add Fedora 43 support

* Sat May 31 2025 Devrim Gunduz <devrim@gunduz.org> - 1.38.19-2PGDG
- Add missing botocore dependency, per:
  https://github.com/pgdg-packaging/pgdg-rpms/issues/36

* Tue May 20 2025 Devrim Gunduz <devrim@gunduz.org> - 1.38.19-1PGDG
- Initial packaging for the PostgreSQL RPM repository to support Patroni
  on RHEL 9 and 8.

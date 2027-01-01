%global pypi_name cli_helpers

%if 0%{?fedora} && 0%{?fedora} == 45
%global python3_pkgversion 3.15
%global pybasever 3.15
%endif
%if 0%{?fedora} && 0%{?fedora} <= 44
%global python3_pkgversion 3.14
%global pybasever 3.14
%endif
%if 0%{?rhel} && 0%{?rhel} <= 10
%global python3_pkgversion 3.12
%global pybasever 3.12
%endif
%if 0%{?amzn} == 2023
%global __python3 %{_bindir}/python3.13
%global python3_pkgversion 3.13
%global pybasever 3.13
%endif
%if 0%{?suse_version} == 1500
%global python3_pkgversion 311
%global pybasever 3.11
# Build the python311 flavor with the SUSE pyproject macros, instead of
# the default python3 (3.6):
%global	pythons python311
%global	python3_sitelib %{_prefix}/lib/python3.11/site-packages
%endif
%if 0%{?suse_version} >= 1600
%global python3_pkgversion 313
%global pybasever 3.13
%endif

Summary:	Python helpers for common CLI tasks
Name:		python%{python3_pkgversion}-cli-helpers
%pgdg_python3_obsoletes_prev
%pgdg_python3_obsoletes_prev python%{python3_pkgversion}-cli-helpers+styles
Version:	3.2.0
Release:	1PGDG%{?dist}
License:	BSD-3-Clause
URL:		https://github.com/dbcli/cli_helpers
Source0:	https://github.com/dbcli/cli_helpers/archive/refs/tags/v%{version}.tar.gz
# RHEL 10 has wcwidth 0.2.13 in BaseOS, and cli-helpers 3.2.0 needs functions
# which were added in 0.3.0. Applied on RHEL 10 only:
Patch0:		pgdg-python3-cli-helpers-rhel10-old-wcwidth.patch
BuildArch:	noarch

%if 0%{?fedora} || 0%{?rhel} == 10 || 0%{?suse_version} >= 1600
# Up to 2.15.1-2 this package was named python3-cli-helpers. On these
# platforms python3 is the same Python as above, so the old package installs
# the same files; replace it on upgrade.
Obsoletes:	python3-cli-helpers < 2.15.1-3
Obsoletes:	python3-cli-helpers+styles < 2.15.1-3
%endif

%if 0%{?suse_version} >= 1500
BuildRequires:	python-rpm-macros
# SUSE's Python dependency generators. python3-devel pulls this in, but
# python%%{python3_pkgversion}-devel does not.
BuildRequires:	python-rpm-packaging
%else
BuildRequires:	pyproject-rpm-macros
%endif
BuildRequires:	python%{python3_pkgversion}-devel
BuildRequires:	python%{python3_pkgversion}-pip
BuildRequires:	python%{python3_pkgversion}-setuptools
BuildRequires:	python%{python3_pkgversion}-wheel
%if 0%{?rhel} && 0%{?rhel} <= 9
# pyproject_save_files runs with the non-default Python here, and needs its
# packaging module, which pyproject-rpm-macros only pulls in for the OS Python.
BuildRequires:	python%{python3_pkgversion}-packaging
%endif

Requires:	python%{python3_pkgversion}-configobj >= 5.0.5
# Our python3-tabulate is not renamed, as SUSE ships its own (older)
# python313-tabulate, so require it through the dist() name.
Requires:	python%{pybasever}dist(tabulate) >= 0.10
# Require wcwidth by name: on SLES 16 PGDG and SUSE both ship a
# python313-wcwidth, and only SUSE's provides python3-wcwidth.
%if 0%{?rhel} == 10
Requires:	python%{python3_pkgversion}-wcwidth
%else
Requires:	python%{python3_pkgversion}-wcwidth >= 0.3.0
%endif

%description
CLI Helpers is a Python package that makes it easy to perform common
tasks when building command-line apps. It is a helper library for
command-line interfaces.

%{?python_extras_subpkg:%python_extras_subpkg -n python%{python3_pkgversion}-cli-helpers -i %{python3_sitelib}/%{pypi_name}-%{version}.dist-info styles}

%prep
%setup -q -n %{pypi_name}-%{version}
%if 0%{?rhel} == 10
%patch -P 0 -p1
%endif
# Upstream uses setuptools-scm for the version. RHEL 8 has no
# python3.12-setuptools_scm, and the tarball has no git metadata anyway, so
# write the version directly:
%{__sed} -i -e 's/^dynamic = \["version"\]$/version = "%{version}"/' \
	-e 's/^requires = \["setuptools>=77", "setuptools-scm>=8", "wheel"\]$/requires = ["setuptools", "wheel"]/' \
	-e '/^\[tool.setuptools_scm\]$/d' -e '/^version_file = /d' pyproject.toml
grep -q '^version = "%{version}"$' pyproject.toml
if grep -qE 'setuptools.scm|setuptools>=|^version_file' pyproject.toml; then exit 1; fi
# The PEP 639 license metadata needs setuptools >= 77. Use the older license
# table only where setuptools is older than that, as newer versions deprecate
# it. setuptools picks up LICENSE and AUTHORS by default there:
setuptools_major=$(%{_bindir}/python%{pybasever} -c 'import setuptools; print(setuptools.__version__.split(".")[0])')
if [ "$setuptools_major" -lt 77 ]; then
	%{__sed} -i -e 's/^license = "BSD-3-Clause"$/license = {text = "BSD-3-Clause"}/' \
		-e '/^license-files = /d' pyproject.toml
	grep -q '^license = {text = "BSD-3-Clause"}$' pyproject.toml
	if grep -q '^license-files' pyproject.toml; then exit 1; fi
fi
# The trove-classifiers module of SLES 16 and Amazon Linux 2023 does not know
# Python 3.15 yet, and setuptools rejects pyproject.toml when it is installed:
%{__sed} -i '/"Programming Language :: Python :: 3\.15",/d' pyproject.toml
# setuptools-scm would generate this file, which cli_helpers/__init__.py imports:
echo '__version__ = version = "%{version}"' > cli_helpers/_version.py

%build
%pyproject_wheel

%install
%pyproject_install

%files -n python%{python3_pkgversion}-cli-helpers
%license LICENSE
%doc AUTHORS CHANGELOG README.rst
%{python3_sitelib}/%{pypi_name}/
%{python3_sitelib}/%{pypi_name}-%{version}.dist-info/

%changelog
* Fri Jan 1 2027 Devrim Gunduz <devrim@gunduz.org> - 3.2.0-1PGDG
- Update to 3.2.0 per changes described at:
  https://github.com/dbcli/cli_helpers/releases/tag/v3.2.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/1011
- Require wcwidth >= 0.3.0, like upstream does. RHEL 10 has 0.2.13, so add a
  patch to support older versions there.

* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 3.1.0-1PGDG
- Update to 3.1.0 per changes described at:
  https://github.com/dbcli/cli_helpers/blob/v3.1.0/CHANGELOG
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/982

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 3.0.1-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Thu Dec 24 2026 Devrim Gunduz <devrim@gunduz.org> - 3.0.1-1PGDG
- Update to 3.0.1 per changes described at:
  https://github.com/dbcli/cli_helpers/blob/v3.0.1/CHANGELOG
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/952
- Write the version in %%prep, as upstream now needs setuptools-scm, which is
  not available on all platforms. Also use the older license metadata where
  setuptools is older than 77.
- Remove the Python 3.15 classifier, which the trove-classifiers module on
  SLES 16 and Amazon Linux 2023 does not know yet.

* Sun Dec 20 2026 Devrim Gunduz <devrim@gunduz.org> - 2.16.0-1PGDG
- Update to 2.16.0 per changes described at:
  https://github.com/dbcli/cli_helpers/blob/v2.16.0/CHANGELOG
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/952

* Thu Dec 10 2026 Devrim Gunduz <devrim@gunduz.org> - 2.15.7-1PGDG
- Update to 2.15.7 per changes described at:
  https://github.com/dbcli/cli_helpers/blob/v2.15.7/CHANGELOG
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/855

* Tue Dec 1 2026 Devrim Gunduz <devrim@gunduz.org> - 2.15.6-1PGDG
- Update to 2.15.6 per changes described at:
  https://github.com/dbcli/cli_helpers/blob/v2.15.6/CHANGELOG
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/785

* Wed Nov 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.15.5-1PGDG
- Update to 2.15.5 per changes described at:
  https://github.com/dbcli/cli_helpers/releases/tag/v2.15.5

* Mon Nov 23 2026 Devrim Gunduz <devrim@gunduz.org> - 2.15.4-1PGDG
- Update to 2.15.4 per changes described at:
  https://github.com/dbcli/cli_helpers/releases/tag/v2.15.4
- BuildRequire python3.12-packaging on RHEL 8 and 9: pyproject_save_files
  needs it.

* Wed Nov 04 2026 Devrim Gunduz <devrim@gunduz.org> - 2.15.3-2PGDG
- Fedora 45: Obsolete the Fedora 44 packages, python3.14-cli-helpers and
  python3.14-cli-helpers+styles, with %%pgdg_python3_obsoletes_prev from
  pgdg-srpm-macros 2.6.0. They were not replaced on upgrades, and their
  python(abi) = 3.14 dependency blocked dnf system-upgrade.

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 2.15.3-1PGDG
- Update to 2.15.3 per changes described at:
  https://github.com/dbcli/cli_helpers/releases/tag/v2.15.3

* Sat Oct 17 2026 Devrim Gündüz <devrim@gunduz.org> - 2.15.2-1
- Update to 2.15.2 per changes described at:
  https://github.com/dbcli/cli_helpers/releases/tag/v2.15.2

* Sun Oct 11 2026 Devrim Gunduz <devrim@gunduz.org> - 2.15.1-5PGDG
- Build the python311 flavor on SLES 15. The SUSE pyproject macros built
  for the default python3 (3.6), so the build failed there. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/226
- Set python3_sitelib to the python3.11 one on SLES 15, too: the SUSE macro
  points to the default python3 (3.6).

* Wed Sep 23 2026 Devrim Gündüz <devrim@gunduz.org> - 2.15.1-4PGDG
- BuildRequire python-rpm-packaging on SUSE, which python313-devel does
  not pull in, so that the Python dependency generators run there.

* Wed Sep 23 2026 Devrim Gündüz <devrim@gunduz.org> - 2.15.1-3PGDG
- Rename package to python%%{python3_pkgversion}-cli-helpers, using the same
  Python version mapping as pgcli, and obsolete python3-cli-helpers where
  that is the same Python.
- Require wcwidth by its python%%{python3_pkgversion}- name. On SLES 16 the
  PGDG python313-wcwidth does not provide python3-wcwidth, so zypper could
  not install pgcli without a vendor change.
- Require tabulate through its dist() name.

* Sat Sep 19 2026 Devrim Gündüz <devrim@gunduz.org> - 2.15.1-2PGDG
- Modernise the spec file and switch to pyproject builds
- Drop obsoleted BRs
- Require python3-tabulate >= 0.10, matching upstream's ~= 0.10.0 pin.
- Fix the License tag to use the SPDX identifier, and stop the
  %%description text from ending in stray backslashes.
- Remove the unneeded egg-info cleanup in %%prep, and use %%autosetup.
- Add PGDG branding

* Mon Aug 31 2026 Devrim Gündüz <devrim@gunduz.org> - 2.15.1-1
- Update to 2.15.1 per changes described at:
  https://github.com/dbcli/cli_helpers/releases/tag/v2.15.1

* Mon May 8 2023 Devrim Gündüz <devrim@gunduz.org> - 2.2.1-2
- Spec file cleanup: Remove non-python3 portions.

* Tue Feb 8 2022 Devrim Gündüz <devrim@gunduz.org> - 2.2.1-1
- Initial packaging for the PostgreSQL RPM repository to satisfy pgcli dependency.

%pgdg_python3_setup

%global modname py_consul

%if 0%{?suse_version} >= 1600
# SUSE only generates runtime Requires from the Python metadata when asked
# to; Fedora and RHEL do it by default.
%{?python_enable_dependency_generator}
%endif

Name:		py-consul
Version:	1.9.0
Release:	42PGDG%{?dist}
Summary:	Python client for Consul
License:	MIT
URL:		https://github.com/criteo/%{name}
Source0:	https://github.com/criteo/%{name}/archive/refs/tags/v%{version}.tar.gz

%if 0%{?suse_version} >= 1500
BuildRequires:	python-rpm-macros
BuildRequires:	python%{python3_pkgversion}-devel
BuildRequires:	python%{python3_pkgversion}-pip
BuildRequires:	python%{python3_pkgversion}-setuptools
BuildRequires:	python%{python3_pkgversion}-setuptools_scm
BuildRequires:	python%{python3_pkgversion}-wheel
%if 0%{?suse_version} >= 1600
# SUSE's Python dependency generators. python3-devel pulls this in, but
# python%%{python3_pkgversion}-devel does not.
BuildRequires:	python-rpm-packaging
%endif
%else
BuildRequires:	pyproject-rpm-macros
# python%%{python3_pkgversion}-devel is what pulls python3-rpm-generators
# into the buildroot on RHEL/Fedora; pyproject-rpm-macros alone does not.
# Without it, neither python(abi) nor python%%{python3_pkgversion}dist(...)
# get generated. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/228
BuildRequires:	python%{python3_pkgversion}-devel
BuildRequires:	python%{python3_pkgversion}-pip
BuildRequires:	python%{python3_pkgversion}-setuptools
BuildRequires:	python%{python3_pkgversion}-setuptools_scm
BuildRequires:	python%{python3_pkgversion}-wheel
%endif

BuildArch:	noarch

Obsoletes:	python3-consul <= 1.1.0-42
Provides:	python%{python3_pkgversion}dist(%{name}) = %{version}-%{release}
# The python3.12 packages of RHEL 8 get no automatic python3.12dist()
# requires:
%if 0%{?rhel} == 8
Requires:	python3.12-requests >= 2.0
%endif
# SLES 15 does not generate the Requires from the Python metadata:
%if 0%{?suse_version} == 1500
Requires:	python311-requests >= 2.0
%endif

%description
Python client for Consul

%prep
%setup -q -n %{name}-%{version}

# The trove-classifiers of SLES 16 and Amazon Linux 2023 do not know Python
# 3.15 yet, and setuptools refuses to build then:
sed -i -e '/"Programming Language :: Python :: 3\.15",/d' pyproject.toml

%if ! 0%{?fedora} || 0%{?amzn}
# setuptools older than 77 cannot read the PEP 639 license metadata:
sed -i -e 's/^license = "MIT"$/license = {text = "MIT"}/' -e '/^license-files =/d' pyproject.toml
%endif

%build
# The version comes from git, which the GitHub tarball does not have:
export SETUPTOOLS_SCM_PRETEND_VERSION=%{version}
%pyproject_wheel

%install
%pyproject_install

%{__rm} -rf %{buildroot}%{python3_sitelib}/docs
%{__rm} -f %{buildroot}/usr/*requirements*

%files
%defattr(-,root,root,-)
%doc README.md
%license LICENSE
%{python3_sitelib}/%{modname}-%{version}.dist-info/
%{python3_sitelib}/consul/

%changelog
* Tue Dec 8 2026 Devrim Gunduz <devrim@gunduz.org> - 1.9.0-42PGDG
- Update to 1.9.0 per changes described at:
  https://github.com/criteo/py-consul/releases/tag/v1.9.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/840
- Use the older license metadata format where setuptools is older than
  77, which cannot read the new one.
- Remove the Python 3.15 classifier, which SLES 16 and Amazon Linux 2023
  do not know yet, so the build failed there.

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 1.8.0-43PGDG
- Use %%pgdg_python3_setup from pgdg-srpm-macros 2.5.0 instead of the
  per-distro Python block and the __ospython macro. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Mon Oct 26 2026 Devrim Gunduz <devrim@gunduz.org> - 1.8.0-42PGDG
- Update to 1.8.0 per changes described at:
  https://github.com/criteo/py-consul/releases/tag/v1.8.0
- BuildRequire setuptools_scm, which 1.8.0 takes its version from, and
  pass the version to it, as the GitHub tarball has no git metadata.
- SLES 15: Require python311-requests, which the module imports: the
  Requires are not generated from the Python metadata there.

* Mon Oct 26 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.1-49PGDG
- SLES 16: Generate the runtime Requires from the Python metadata, and
  BuildRequire python-rpm-packaging for the Python dependency generators.
  The package did not require requests there, so it could not be
  imported. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/427
- SUSE: BuildRequire python-devel, pip, setuptools and wheel, which the
  build needs, so that it builds in a clean build root, too.

* Fri Oct 23 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.1-48PGDG
- Add the missing python%%{python3_pkgversion}-wheel BR: setuptools on RHEL 8
  (68) cannot build wheels without it.
- RHEL 8: require python3.12-requests, which the module imports: the
  python3.12 packages there get no automatic requires. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Sun Oct 11 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.1-47PGDG
- Package the consul directory itself, so that the __pycache__ files
  that SLES 16 creates are packaged, too. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/226
- Build the python311 flavor on SLES 15. The SUSE pyproject macros built
  for the default python3 (3.6), so the build failed there. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/226
- Set python3_sitelib to the python3.11 one on SLES 15, too: the SUSE macro
  points to the default python3 (3.6).
- Do not list the docs directory on SLES 15: %%install removes it on all
  platforms.

* Thu Sep 10 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.1-46PGDG
- Add missing BR

* Fri Aug 28 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.1-45PGDG
- Add back python%{python3_pkgversion}-devel as a BuildRequires on the
  non-SLES branch. The switch to pyproject builds in 1.7.1-42PGDG dropped
  it (and python3-setuptools) in favor of pyproject-rpm-macros alone, but
  pyproject-rpm-macros does not pull in python3-rpm-generators the way
  -devel does, so the build was about to silently lose python(abi) and
  the python3Xdist(...) auto-Requires. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/228

* Tue Aug 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.1-44PGDG
- Also set __python3 (not just __ospython) for Amazon Linux 2023, so
  %pyproject_wheel/%pyproject_install actually build against python3.13
  instead of silently falling back to the system default python3
  (__ospython only affects this repo's own macro computations, not
  RPM's own pyproject/site-packages macros).

* Tue Aug 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.1-43PGDG
- Build against the python3.13 alt-stack on Amazon Linux 2023, to keep
  the Python stack consistent across all packages in the repo.

* Wed Aug 12 2026 Devrim Gunduz <devrim@gunduz.org> - 1.7.1-42PGDG
- Update to 1.7.1 per changes described at:
  https://github.com/criteo/py-consul/releases/tag/v1.7.1
  https://github.com/criteo/py-consul/releases/tag/v1.7.0
  https://github.com/criteo/py-consul/releases/tag/v1.6.1
- Switch to pyproject builds
- Add Fedora 45 support

* Mon Sep 22 2025 Devrim Gunduz <devrim@gunduz.org> - 1.6.0-44PGDG.1
- Add Fedora 43 support

* Sat Jun 7 2025 Devrim Gündüz <devrim@gunduz.org> - 1.6.0-44PGDG
- Provide the correct Provides for python3Xdist(py-consul)

* Fri Jun 6 2025 Devrim Gündüz <devrim@gunduz.org> - 1.6.0-43PGDG
- Provide python3Xdist(py-consul) to satisfy patroni dependency
  introduced in 4.0.6

* Tue May 20 2025 Devrim Gündüz <devrim@gunduz.org> - 1.6.0-42PGDG
- Rebuild on RHEL 8

* Mon May 19 2025 Devrim Gündüz <devrim@gunduz.org> - 1.6.0-3PGDG
- Build the package with Python 3.12 on RHEL 9 & 8 and Python 3.11 on SLES
  15. For the other distros (Fedora and RHEL 10) use OS'd default Python
  version.
  https://github.com/pgdg-packaging/pgdg-rpms/issues/16

* Thu May 15 2025 Devrim Gündüz <devrim@gunduz.org> - 1.6.0-2PGDG
- Rebuild on RHEL 8 against Python 3.6 . Apparently previous release was built
  against Python 3.9 accidentally, breaking new installs.
  Per report from Seda Yavuz.

* Thu Apr 17 2025 Devrim Gündüz <devrim@gunduz.org> - 1.6.0-1PGDG
- Initial packaging for the PostgreSQL RPM repository

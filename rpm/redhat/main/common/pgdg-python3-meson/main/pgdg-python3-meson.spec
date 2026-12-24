%pgdg_python3_setup

%global	modname meson

Name:		python%{python3_pkgversion}-%{modname}
Version:	1.13.1
Release:	1PGDG%{?dist}
Summary:	High productivity build system

License:	Apache-2.0
URL:		https://mesonbuild.com/
Source0:	https://github.com/mesonbuild/%{modname}/releases/download/%{version}/%{modname}-%{version}.tar.gz
BuildArch:	noarch

BuildRequires:	python%{python3_pkgversion}-devel
%if ! 0%{?suse_version}
BuildRequires:	pyproject-rpm-macros
%endif
%if 0%{?rhel} && 0%{?rhel} <= 9
# pyproject_install runs with the non-default Python here, and needs its
# packaging module, which pyproject-rpm-macros only pulls in for the OS Python.
BuildRequires:	python%{python3_pkgversion}-packaging
%endif
BuildRequires:	python%{python3_pkgversion}-pip
BuildRequires:	python%{python3_pkgversion}-setuptools
BuildRequires:	python%{python3_pkgversion}-wheel

Requires:	ninja-build

%description
Meson is a build system designed to optimize programmer productivity. It
aims to do this by providing simple, out-of-the-box support for modern
software development tools and practices, such as unit tests, coverage
reports, Valgrind, Ccache and the like.

This package installs Meson for Python %{python3_pkgversion} as
%{_bindir}/meson-%{python3_pkgversion}, so that it does not conflict with
the meson package of the OS. It is used to build the meson-python based
packages in the PostgreSQL RPM repository.

%prep
%autosetup -n %{modname}-%{version}

%build
%pyproject_wheel

%install
%pyproject_install
%{__mv} %{buildroot}%{_bindir}/%{modname} %{buildroot}%{_bindir}/%{modname}-%{python3_pkgversion}
# Remove the man page and the polkit policy, they conflict with the
# meson package of the OS:
%{__rm} -rf %{buildroot}%{_datadir}

%files
%license COPYING
%doc README.md
%{_bindir}/%{modname}-%{python3_pkgversion}
%{python3_sitelib}/mesonbuild/
%{python3_sitelib}/%{modname}-%{version}.dist-info/

%changelog
* Thu Dec 24 2026 Devrim Gunduz <devrim@gunduz.org> - 1.13.1-1PGDG
- Update to 1.13.1 per changes described at
  https://github.com/mesonbuild/meson/releases/tag/1.13.1
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/953
- RHEL 9: BuildRequire python3.12-packaging: %%pyproject_install needs it,
  so clean builds failed in %%install.

* Mon Dec 21 2026 Devrim Gündüz <devrim@gunduz.org> - 1.13.0-1PGDG
- Update to 1.13.0 per changes described at
  https://github.com/mesonbuild/meson/releases/tag/1.13.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/953

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 1.12.1-2PGDG
- Use %%pgdg_python3_setup from pgdg-srpm-macros 2.5.0 instead of the
  per-distro Python block and the __ospython macro. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Tue Oct 06 2026 Devrim Gunduz <devrim@gunduz.org> - 1.12.1-1PGDG
- Initial packaging for the PostgreSQL RPM repository, to satisfy
  pg_statviz dependency on Amazon Linux 2023.
- Add RHEL 9 support (python3.12), for pg_statviz. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/249

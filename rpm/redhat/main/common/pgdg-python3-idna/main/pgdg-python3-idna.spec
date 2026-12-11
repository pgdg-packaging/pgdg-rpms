%pgdg_python3_setup

%global	modname idna
%global	pymodname idna

Name:		python%{python3_pkgversion}-%{modname}
Version:	3.22
Release:	1PGDG%{?dist}
Summary:	Internationalized Domain Names in Applications (IDNA)

License:	BSD-3-Clause
URL:		https://github.com/kjd/%{modname}
Source0:	https://files.pythonhosted.org/packages/source/i/%{pymodname}/%{pymodname}-%{version}.tar.gz
BuildArch:	noarch

BuildRequires:	python%{python3_pkgversion}-devel
BuildRequires:	python%{python3_pkgversion}-pip
BuildRequires:	python%{python3_pkgversion}-flit-core

%description
Support for the Internationalized Domain Names in Applications (IDNA)
protocol as specified in RFC 5891.

%prep
%autosetup -n %{pymodname}-%{version}
# flit-core of Amazon Linux 2023 is 3.9, which does not support PEP 639
# license metadata:
%{__sed} -i -e 's/flit_core >=3.11,<5/flit_core >=3.9,<5/' \
	-e 's/^license = "BSD-3-Clause"$/license = {text = "BSD-3-Clause"}/' \
	-e '/^license-files = /d' pyproject.toml

%build
%pyproject_wheel

%install
%pyproject_install

%files
%license LICENSE.md
%doc README.md HISTORY.md
%{_bindir}/idna
%{python3_sitelib}/%{pymodname}/
%{python3_sitelib}/%{pymodname}-%{version}.dist-info/

%changelog
* Fri Dec 11 2026 Devrim Gunduz <devrim@gunduz.org> - 3.22-1PGDG
- Update to 3.22 per changes described at:
  https://github.com/kjd/idna/releases/tag/v3.22
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/882

* Fri Dec 4 2026 Devrim Gunduz <devrim@gunduz.org> - 3.21-1PGDG
- Update to 3.21 per changes described at:
  https://github.com/kjd/idna/releases/tag/v3.21
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/814

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 3.10-2PGDG
- Use %%pgdg_python3_setup from pgdg-srpm-macros 2.5.0 instead of the
  per-distro Python block and the __ospython macro. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Wed Oct 07 2026 Devrim Gunduz <devrim@gunduz.org> - 3.10-1PGDG
- Initial packaging for the PostgreSQL RPM repository, to satisfy
  httpx and requests dependency (for pg_statviz) on Amazon Linux 2023. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/249

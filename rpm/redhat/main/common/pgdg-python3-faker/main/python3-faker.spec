%global sname faker
%if 0%{?rhel} == 8
# postgresql_faker runs in plpython3, which uses Python 3.6 on RHEL 8. 14.2.1
# is the last Faker release that supports it. The Epoch is needed because
# 40.37.0, built with Python 3.12 by mistake, reached the RHEL 8 repos:
%global __python3 /usr/bin/python3.6
%endif
%global _description\
Faker is a Python package that generates fake data for you. Whether you need\
to bootstrap your database, create good-looking XML documents, fill-in your\
persistence to stress test it, or anonymize data taken from a production\
service, Faker is for you.

Name:		python3-%{sname}
%if 0%{?rhel} == 8
Epoch:		1
Version:	14.2.1
%else
Version:	40.83.0
%endif
Release:	1PGDG%{?dist}
Summary:	Faker is a Python package that generates fake data for you

License:	MIT
URL:		https://faker.readthedocs.io
Source:		https://github.com/joke2k/%{sname}/archive/v%{version}/%{sname}-%{version}.tar.gz

BuildArch:	noarch
BuildRequires:	python3-devel
BuildRequires:	python3-setuptools
%if 0%{?rhel} == 8
Requires:	python3-dateutil python3-typing-extensions
%endif

%description %_description

%package doc
Summary:	Documentation for %{name}

%description doc %_description

%prep
%autosetup -p1 -n %{sname}-%{version}

%build
%py3_build

%install
%py3_install

%files -n python3-%{sname}
%license LICENSE.txt
%{_bindir}/faker
%{python3_sitelib}/%{sname}
%{python3_sitelib}/Faker-%{version}-py*.egg-info

%files doc
%license LICENSE.txt
%doc README.rst CHANGELOG.md CONTRIBUTING.rst RELEASE_PROCESS.rst docs/*.rst

%changelog
* Fri Dec 18 2026 Devrim Gunduz <devrim@gunduz.org> - 40.83.0-1PGDG
- Update to 40.83.0 per changes described at:
  https://github.com/joke2k/faker/releases/tag/v40.70.0
  https://github.com/joke2k/faker/releases/tag/v40.71.0
  https://github.com/joke2k/faker/releases/tag/v40.72.0
  https://github.com/joke2k/faker/releases/tag/v40.73.0
  https://github.com/joke2k/faker/releases/tag/v40.74.0
  https://github.com/joke2k/faker/releases/tag/v40.75.0
  https://github.com/joke2k/faker/releases/tag/v40.76.0
  https://github.com/joke2k/faker/releases/tag/v40.77.0
  https://github.com/joke2k/faker/releases/tag/v40.78.0
  https://github.com/joke2k/faker/releases/tag/v40.79.0
  https://github.com/joke2k/faker/releases/tag/v40.80.0
  https://github.com/joke2k/faker/releases/tag/v40.81.0
  https://github.com/joke2k/faker/releases/tag/v40.82.0
  https://github.com/joke2k/faker/releases/tag/v40.83.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/943
  RHEL 8 stays on 14.2.1.

* Thu Dec 3 2026 Devrim Gunduz <devrim@gunduz.org> - 40.69.0-1PGDG
- Update to 40.69.0 per changes described at:
  https://github.com/joke2k/faker/releases/tag/v40.64.0
  https://github.com/joke2k/faker/releases/tag/v40.65.0
  https://github.com/joke2k/faker/releases/tag/v40.66.0
  https://github.com/joke2k/faker/releases/tag/v40.67.0
  https://github.com/joke2k/faker/releases/tag/v40.68.0
  https://github.com/joke2k/faker/releases/tag/v40.69.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/798
  RHEL 8 stays on 14.2.1.

* Sun Nov 22 2026 Devrim Gunduz <devrim@gunduz.org> - 40.63.0-1PGDG
- Update to 40.63.0 per changes described at:
  https://github.com/joke2k/faker/releases/tag/v40.55.0
  https://github.com/joke2k/faker/releases/tag/v40.56.0
  https://github.com/joke2k/faker/releases/tag/v40.57.0
  https://github.com/joke2k/faker/releases/tag/v40.58.0
  https://github.com/joke2k/faker/releases/tag/v40.59.0
  https://github.com/joke2k/faker/releases/tag/v40.60.0
  https://github.com/joke2k/faker/releases/tag/v40.61.0
  https://github.com/joke2k/faker/releases/tag/v40.62.0
  https://github.com/joke2k/faker/releases/tag/v40.63.0
  RHEL 8 stays on 14.2.1.

* Wed Nov 11 2026 Devrim Gunduz <devrim@gunduz.org> - 40.54.0-1PGDG
- Update to 40.54.0 per changes described at:
  https://github.com/joke2k/faker/releases/tag/v40.54.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/590
  RHEL 8 stays on 14.2.1.

* Tue Nov 10 2026 Devrim Gunduz <devrim@gunduz.org> - 40.52.0-1PGDG
- Update to 40.52.0 per changes described at:
  https://github.com/joke2k/faker/releases/tag/v40.52.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/573
  RHEL 8 stays on 14.2.1.

* Fri Oct 30 2026 Devrim Gunduz <devrim@gunduz.org> - 40.44.0-1PGDG
- Update to 40.44.0 per changes described at:
  https://github.com/joke2k/faker/releases/tag/v40.44.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/478
- RHEL 8: Use 14.2.1 and Python 3.6, with Epoch 1. postgresql_faker could not
  import 40.37.0, which was built with Python 3.12, from plpython3.

* Mon Aug 31 2026 Devrim Gunduz <devrim@gunduz.org> - 40.37.0-1
- Update to 40.37.0 per changes described at:
  https://github.com/joke2k/faker/releases/tag/v40.37.0

* Wed Feb 10 2021 Juan Orti Alcaine <jortialc@redhat.com> - 6.1.1-1
- Initial packaging for the PostgreSQL RPM repository, to satisfy
  postgresql_faker extension dependency on RHEL 7 and 8.

%pgdg_python3_setup

# Newer releases need typing-extensions >= 4.10 (RHEL 10 has 4.9.0, AL2023 has
# 4.12.2 for python3.13; 0.86 and later need >= 4.14, SLES 16 has 4.13.2) and
# httpx2, which are not available there. pg_statviz only uses the Messages
# API, which 0.40.0 supports.
%if 0%{?rhel} == 9 || 0%{?rhel} == 10 || 0%{?amzn} == 2023 || 0%{?suse_version} >= 1600
%global	oldsdk 1
%else
%global	oldsdk 0
%endif

%if 0%{?suse_version}
# SUSE only generates runtime Requires from the Python metadata when asked
# to; Fedora and RHEL do it by default.
%{?python_enable_dependency_generator}
%endif

Name:		python%{python3_pkgversion}-anthropic
%pgdg_python3_obsoletes_prev
%if %{oldsdk}
Version:	0.40.0
Release:	5PGDG%{?dist}
%else
Version:	2.25.0
Release:	2PGDG%{?dist}
%endif
Summary:	The official Python library for the anthropic API

# 2.0.0 and later are Apache-2.0; code from before the change stays MIT:
%if %{oldsdk}
License:	MIT
%else
License:	Apache-2.0 AND MIT
%endif
URL:		https://github.com/anthropics/anthropic-sdk-python
Source:		https://files.pythonhosted.org/packages/source/a/anthropic/anthropic-%{version}.tar.gz
%if ! %{oldsdk}
Patch:		python3-anthropic-relax-hatchling.patch
%endif

BuildArch:	noarch
BuildRequires:	python%{python3_pkgversion}-devel

%if %{oldsdk}
%if 0%{?suse_version}
# The SUSE macros have no dynamic BuildRequires:
BuildRequires:	python-rpm-macros python%{python3_pkgversion}-pip python%{python3_pkgversion}-wheel
BuildRequires:	python%{python3_pkgversion}-hatchling python%{python3_pkgversion}-hatch-fancy-pypi-readme
%if 0%{?suse_version} >= 1600
# SUSE's Python dependency generators. python3-devel pulls this in, but
# python%%{python3_pkgversion}-devel does not.
BuildRequires:	python-rpm-packaging
%endif
%else
BuildRequires:	pyproject-rpm-macros
%endif
%else
BuildRequires:	python3-hatch-fancy-pypi-readme python3-mcp
BuildRequires:	python3-docstring-parser python3-google-auth+requests
BuildRequires:	python3-httpx2 python3-jiter python3-sniffio
BuildRequires:	python3-aiohttp python3-boto3 python3-botocore
BuildRequires:	python3-opentelemetry-api
%endif

%if 0%{?rhel} == 10 || 0%{?fedora}
# %%pgdg_python3_setup renamed python3-anthropic to python%%{python3_pkgversion}-anthropic:
Provides:	python3-anthropic = %{version}-%{release}
Obsoletes:	python3-anthropic < %{version}-%{release}
%endif

%description
The Claude SDK for Python provides access to the Claude API from Python applications.

%prep
%autosetup -p0 -n anthropic-%{version}

%if ! 0%{?suse_version}
%generate_buildrequires
%if %{oldsdk}
%pyproject_buildrequires
%else
%pyproject_buildrequires -x aiohttp,bedrock,mcp,vertex
%endif
%endif

%build
%pyproject_wheel

%install
%pyproject_install
%if ! 0%{?suse_version}
%pyproject_save_files -l anthropic

%check
%if %{oldsdk}
# Without the bedrock and vertex extras, only check the top-level modules:
%pyproject_check_import -t
%else
%pyproject_check_import
%endif
%endif

%if 0%{?suse_version}
%files -n python%{python3_pkgversion}-anthropic
%{python3_sitelib}/anthropic/
%{python3_sitelib}/anthropic-%{version}.dist-info/
%else
%files -n python%{python3_pkgversion}-anthropic -f %{pyproject_files}
%endif
%if %{oldsdk}
%doc README.md CHANGELOG.md CONTRIBUTING.md SECURITY.md api.md helpers.md
%else
%doc README.md CHANGELOG.md CONTRIBUTING.md SECURITY.md api.md helpers.md tools.md examples/
%endif
%license LICENSE
%if ! %{oldsdk}
%license LICENSE-MIT
%endif

%changelog
* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.25.0-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Thu Dec 24 2026 Devrim Gunduz <devrim@gunduz.org> - 2.25.0-1PGDG
- Update to 2.25.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.25.0
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.24.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/949

* Sun Dec 20 2026 Devrim Gunduz <devrim@gunduz.org> - 2.23.0-1PGDG
- Update to 2.23.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.23.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/949

* Wed Dec 16 2026 Devrim Gunduz <devrim@gunduz.org> - 2.22.0-1PGDG
- Update to 2.22.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.22.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/924

* Tue Dec 15 2026 Devrim Gunduz <devrim@gunduz.org> - 2.21.0-1PGDG
- Update to 2.21.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.21.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/899

* Fri Dec 11 2026 Devrim Gunduz <devrim@gunduz.org> - 2.20.0-1PGDG
- Update to 2.20.0 on Fedora per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.20.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/874

* Thu Dec 10 2026 Devrim Gunduz <devrim@gunduz.org> - 2.19.0-1PGDG
- Update to 2.19.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.19.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/858

* Tue Dec 8 2026 Devrim Gunduz <devrim@gunduz.org> - 2.18.0-1PGDG
- Update to 2.18.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.18.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/832

* Fri Dec 4 2026 Devrim Gunduz <devrim@gunduz.org> - 2.17.0-1PGDG
- Update to 2.17.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.17.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/809

* Tue Dec 1 2026 Devrim Gunduz <devrim@gunduz.org> - 2.16.0-1PGDG
- Update to 2.16.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.16.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/783

* Tue Dec 1 2026 Devrim Gunduz <devrim@gunduz.org> - 2.15.0-1PGDG
- Update to 2.15.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.15.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/774

* Wed Nov 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.14.0-1PGDG
- Update to 2.14.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.14.0

* Mon Nov 23 2026 Devrim Gunduz <devrim@gunduz.org> - 2.13.0-1PGDG
- Update to 2.13.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.13.0

* Sun Nov 22 2026 Devrim Gunduz <devrim@gunduz.org> - 2.12.0-1PGDG
- Update to 2.12.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.12.0

* Thu Nov 19 2026 Devrim Gunduz <devrim@gunduz.org> - 2.11.0-1PGDG
- Update to 2.11.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.11.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/679

* Tue Nov 17 2026 Devrim Gunduz <devrim@gunduz.org> - 2.10.0-1PGDG
- Update to 2.10.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.10.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/645

* Tue Nov 17 2026 Devrim Gunduz <devrim@gunduz.org> - 2.9.0-1PGDG
- Update to 2.9.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.9.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/624

* Tue Nov 10 2026 Devrim Gunduz <devrim@gunduz.org> - 2.8.0-1PGDG
- Update to 2.8.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.8.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/585

* Tue Nov 10 2026 Devrim Gunduz <devrim@gunduz.org> - 2.7.0-1PGDG
- Update to 2.7.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.7.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/576

* Fri Nov 6 2026 Devrim Gunduz <devrim@gunduz.org> - 2.6.0-1PGDG
- Update to 2.6.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.6.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/550

* Thu Nov 5 2026 Devrim Gunduz <devrim@gunduz.org> - 2.5.0-1PGDG
- Update to 2.5.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.5.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/539

* Wed Nov 04 2026 Devrim Gunduz <devrim@gunduz.org> - 2.4.0-2PGDG
- Fedora 45: Obsolete the Fedora 44 package, python3.14-anthropic, with
  %%pgdg_python3_obsoletes_prev from pgdg-srpm-macros 2.6.0. It was not
  replaced on upgrades, and its python(abi) = 3.14 dependency blocked
  dnf system-upgrade.

* Tue Nov 03 2026 Devrim Gunduz <devrim@gunduz.org> - 2.4.0-1PGDG
- Update to 2.4.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.4.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/517

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 0.40.0-4PGDG
- Use %%pgdg_python3_setup from pgdg-srpm-macros 2.5.0 instead of the
  per-distro Python block and the __ospython macro. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462
- On RHEL 10 and Fedora, the package is now python3.12-anthropic,
  python3.14-anthropic or python3.15-anthropic, which provides and
  obsoletes python3-anthropic.

* Mon Oct 26 2026 Devrim Gunduz <devrim@gunduz.org> - 0.40.0-3PGDG
- SLES 16: Generate the runtime Requires from the Python metadata, and
  BuildRequire python-rpm-packaging for the Python dependency generators.
  The package did not require anyio, distro, httpx, jiter, pydantic, sniffio and typing-extensions there, so it could not be
  imported. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/427

* Sat Oct 24 2026 Devrim Gunduz <devrim@gunduz.org> - 2.3.0-1PGDG
- Update to 2.3.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.3.0
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.2.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/445

* Thu Oct 22 2026 Devrim Gunduz <devrim@gunduz.org> - 2.1.0-1PGDG
- Update to 2.1.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.1.0
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v2.0.0
  2.0.0 switched to API version 2026-10-21 and sends the API key in the
  Authorization header; pg_statviz only calls messages.create() with a
  top-level system prompt and one user message, which 2.x still accepts. The license is now Apache-2.0, with the code from
  before the change under MIT (LICENSE-MIT).
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/426

* Wed Oct 21 2026 Devrim Gunduz <devrim@gunduz.org> - 1.17.0-1PGDG
- Update to 1.17.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v1.17.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/417

* Fri Oct 16 2026 Devrim Gunduz <devrim@gunduz.org> - 1.15.0-1PGDG
- Update to 1.15.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v1.15.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/394

* Wed Oct 14 2026 Devrim Gunduz <devrim@gunduz.org> - 1.14.0-1PGDG
- Update to 1.14.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v1.14.0
  It needs python3-opentelemetry-api, which Fedora provides.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/381

* Fri Oct 09 2026 Devrim Gunduz <devrim@gunduz.org> - 1.13.0-1PGDG
- Update to 1.13.0 on Fedora, per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases/tag/v1.13.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/350

* Thu Oct 08 2026 Devrim Gunduz <devrim@gunduz.org> - 1.12.1-2PGDG
- Update package name so that it matches our other Python packages.

* Thu Oct 08 2026 Devrim Gunduz <devrim@gunduz.org> - 1.12.1-1PGDG
- Update to 1.12.1 per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases#release-v1.12.1
  RHEL 9, RHEL 10, Amazon Linux 2023 and SLES 16 stay on 0.40.0.

* Wed Oct 07 2026 Devrim Gunduz <devrim@gunduz.org> - 1.12.0-1PGDG
- Update to 1.12.0 per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases#release-v1.12.0
  RHEL 9, RHEL 10, Amazon Linux 2023 and SLES 16 stay on 0.40.0.

* Wed Oct 07 2026 Devrim Gunduz <devrim@gunduz.org> - 1.11.0-1PGDG
- Add RHEL 9, RHEL 10, Amazon Linux 2023 and SLES 16 support for pg_statviz. Use
  0.40.0 there, without the extras: newer releases need typing-extensions >= 4.10
  and httpx2. Fedora stays on 1.11.0. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/249

* Fri Oct 2 2026 Devrim Gündüz <devrim@gunduz.org> - 1.11.0-1PGDG
- Update to 1.11.0 per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases#release-v1.11.0
  https://github.com/anthropics/anthropic-sdk-python/releases#release-v1.10.0
  https://github.com/anthropics/anthropic-sdk-python/releases#release-v1.9.0
  https://github.com/anthropics/anthropic-sdk-python/releases#release-v1.8.0

* Sun Sep 20 2026 Devrim Gündüz <devrim@gunduz.org> - 1.7.0-1PGDG
- Update to 1.7.0 per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases#release-v1.7.0
  https://github.com/anthropics/anthropic-sdk-python/releases#release-v1.6.0
  https://github.com/anthropics/anthropic-sdk-python/releases#release-v1.5.0

* Sat Sep 5 2026 Devrim Gündüz <devrim@gunduz.org> - 1.4.0-1PGDG
- Update to 1.4.0 per changes described at:
  https://github.com/anthropics/anthropic-sdk-python/releases#release-v1.4.0
  https://github.com/anthropics/anthropic-sdk-python/releases#release-v1.3.0

* Mon Aug 31 2026 Devrim Gündüz <devrim@gunduz.org> - 1.2.0-1PGDG
- Update to 1.2.0 per changes described at:
  https://pypi.org/project/anthropic/1.2.0/

* Fri Aug 21 2026 Devrim Gündüz <devrim@gunduz.org> - 1.0.0-1PGDG
- Initial packaging for PGDG RPM repository to support pg_statviz package, per:
  https://github.com/anthropics/anthropic-sdk-python/releases


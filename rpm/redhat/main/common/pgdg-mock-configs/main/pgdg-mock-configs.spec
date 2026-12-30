Name:		pgdg-mock-configs
Version:	2.0.17
Release:	1PGDG%{?dist}
Summary:	PGDG RPM mock core config files basic chroots
License:	PostgreSQL
URL:		https://yum.postgresql.org
Source0:	https://github.com/pgdg-packaging/%{name}/archive/refs/tags/%{name}-v%{version}.tar.gz
BuildArch:	noarch

# distribution-gpg-keys contains GPG keys used by mock configs
Requires:	distribution-gpg-keys >= 1.105 mock-core-configs
# specify minimal compatible version of mock
Requires:	mock >= 5.4.post1
Requires:	mock-filesystem

Requires(post):	coreutils
# to detect correct default.cfg
Requires(post):	python3-dnf
Requires(post):	python3-hawkey
Requires(post):	system-release
Requires(post):	python3
Requires(post):	sed

%description
PGDG mock configuration files which allow you to create chroots for Fedora and RHEL

%prep
%setup -q -n %{name}-%{name}-v%{version}

%build

%install
%{__mkdir} -p %{buildroot}%{_sysconfdir}/mock/templates
%{__install} cfg/* %{buildroot}%{_sysconfdir}/mock
%{__install} templates/* %{buildroot}%{_sysconfdir}/mock/templates

%{__mkdir} -p %{buildroot}%{_docdir}/%{name}
%{__mkdir} -p %{buildroot}%{_licensedir}/%{name}
%{__cp} LICENSE.txt %{buildroot}%{_licensedir}/%{name}
%{__cp} README.txt %{buildroot}%{_docdir}/%{name}/

%files
%defattr(644,root,root)
%license LICENSE.txt
%doc README.txt
%{_sysconfdir}/mock/pgdg-amazonlinux-*.cfg
%{_sysconfdir}/mock/pgdg-fedora-*.cfg
%{_sysconfdir}/mock/pgdg-opensuse-leap-*.cfg
%{_sysconfdir}/mock/pgdg-rocky-*.cfg
%{_sysconfdir}/mock/templates/pgdg-*.tpl

%changelog
* Wed Dec 30 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.17-1PGDG
- Update to 2.0.17 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.17
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/981

* Thu Dec 24 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.16-1PGDG
- Update to 2.0.16 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.16

* Mon Nov 23 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.15-1PGDG
- Update to 2.0.15 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.15

* Thu Nov 12 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.14-1PGDG
- Update to 2.0.14 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.14

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.13-1PGDG
- Update to 2.0.13 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.13

* Mon Oct 5 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.12-1PGDG
- Update to 2.0.12 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.12

* Mon Oct 5 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.11-1PGDG
- Update to 2.0.11 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.11

* Thu Oct 1 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.10-1PGDG
- Update to 2.0.10 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.10

* Sun Sep 27 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.9-1PGDG
- Update to 2.0.9 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.9

* Sun Sep 20 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.8-1PGDG
- Update to 2.0.8 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.8

* Sat Sep 19 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.7-1PGDG
- Update to 2.0.7 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.7

* Wed Sep 16 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.6-1PGDG
- Update to 2.0.6 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.6

* Tue Sep 15 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.5-1PGDG
- Update to 2.0.5 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.5

* Mon Sep 14 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.4-1PGDG
- Update to 2.0.4 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.4

* Wed Aug 5 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.3-1PGDG
- Update to 2.0.3 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.3

* Wed Mar 25 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.2-1PGDG
- Update to 2.0.2 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.2

* Tue Oct 28 2025 Devrim Gündüz <devrim@gunduz.org> 2.0.1-1PGDG
- Update to 2.0.1 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0.1

* Mon Oct 27 2025 Devrim Gündüz <devrim@gunduz.org> 2.0-1PGDG
- Update to 2.0 per changes described at:
  https://github.com/pgdg-packaging/pgdg-mock-configs/releases/tag/pgdg-mock-configs-v2.0

* Wed Feb 26 2025 Devrim Gündüz <devrim@gunduz.org> 1.0-1PGDG
- Initial packaging for the PostgreSQL RPM repository

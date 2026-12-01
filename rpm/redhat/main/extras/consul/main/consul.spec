%if 0%{?fedora} >= 43 || 0%{?rhel} >= 8  || 0%{?amzn}
%global		debug_package %{nil}
%global		_missing_build_ids_terminate_build 0
%endif

# Consul does not provide tarballs for ppc64le:
ExcludeArch:	ppc64le

%ifarch x86_64
%global		tarballarch amd64
%endif
%ifarch aarch64
%global		tarballarch arm64
%endif

Name:		consul
Version:	2.1.1
Release:	1PGDG%{?dist}
Summary:	Consul is a tool for service discovery and configuration. Consul is distributed, highly available, and extremely scalable.

License:	MPLv2.0
URL:		http://www.consul.io
Source0:	https://releases.hashicorp.com/%{name}/%{version}/%{name}_%{version}_linux_%{tarballarch}.zip
Source1:	%{name}.sysconfig
Source2:	%{name}.service
Source4:	%{name}.json
Source5:	%{name}.logrotate
Source6:	%{name}-sysusers.conf
Source7:	%{name}-tmpfiles.d

BuildRequires:	systemd-rpm-macros

Requires:	systemd

Provides:	user(consul) group(consul)

%description
Consul is a tool for service discovery and configuration. Consul is
distributed, highly available, and extremely scalable.

Consul provides several key features:
 - Service Discovery - Consul makes it simple for services to register
themselves and to discover other services via a DNS or HTTP interface.
External services such as SaaS providers can be registered as well.
 - Health Checking - Health Checking enables Consul to quickly alert
operators about any issues in a cluster. The integration with service
discovery prevents routing traffic to unhealthy hosts and enables service
level circuit breakers.
 - Key/Value Storage - A flexible key/value store enables storing dynamic
configuration, feature flagging, coordination, leader election and more.
The simple HTTP API makes it easy to use anywhere.
 - Multi-Datacenter - Consul is built to be datacenter aware, and can support
any number of regions without complex configuration.

%prep
%setup -q -c

%build

%install
%{__mkdir} -p %{buildroot}/%{_bindir}
%{__cp} consul %{buildroot}/%{_bindir}
%{__mkdir} -p %{buildroot}/%{_sysconfdir}/%{name}.d
%{__cp} %{SOURCE4} %{buildroot}/%{_sysconfdir}/%{name}.d/consul.json-dist.hcl
%{__mkdir} -p %{buildroot}/%{_sysconfdir}/sysconfig
%{__cp} %{SOURCE1} %{buildroot}/%{_sysconfdir}/sysconfig/%{name}
%{__mkdir} -p %{buildroot}/%{_sharedstatedir}/%{name}

%{__mkdir} -p %{buildroot}/%{_unitdir}
%{__cp} %{SOURCE2} %{buildroot}/%{_unitdir}/

%{__install} -m 0644 -D %{SOURCE6} %{buildroot}%{_sysusersdir}/%{name}-pgdg.conf

%{__mkdir} -p %{buildroot}/%{_tmpfilesdir}
%{__install} -m 0644 %{SOURCE7} %{buildroot}/%{_tmpfilesdir}/%{name}.conf

%pre
%sysusers_create_package %{name} %SOURCE6

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files
%defattr(-,root,root,-)
%dir %attr(750, root, consul) %{_sysconfdir}/%{name}.d
%config(noreplace) %attr(640, root, consul) %{_sysconfdir}/%{name}.d/consul.json-dist.hcl
%dir %attr(750, consul, consul) %{_sharedstatedir}/%{name}
%config(noreplace) %{_sysconfdir}/sysconfig/%{name}
%{_unitdir}/%{name}.service
%attr(755, root, root) %{_bindir}/consul
%{_sysusersdir}/%{name}-pgdg.conf
%{_tmpfilesdir}/%{name}.conf
%doc

%changelog
* Tue Dec 1 2026 Devrim Gündüz <devrim@gunduz.org> 2.1.1-1PGDG
- Update to 2.1.1 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v2.1.1
  This release includes security fixes.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/782

* Wed Nov 11 2026 Devrim Gündüz <devrim@gunduz.org> 2.1.0-2PGDG
- Mark /etc/consul.d/consul.json-dist.hcl as %%config(noreplace). Consul
  loads every file in /etc/consul.d, so package updates overwrote local
  changes to it and consul started as a server again. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/594

* Fri Oct 23 2026 Devrim Gündüz <devrim@gunduz.org> 2.1.0-1PGDG
- Update to 2.1.0 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v2.1.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/431

* Thu Sep 10 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.4-2PGDG
- Add missing BR

* Thu Sep 10 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.4-1PGDG
- Update to 2.0.4 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v2.0.4

* Fri Aug 28 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.3-3PGDG
- Add RestartSec and StartLimitIntervalSec/StartLimitBurst to the
  service file, so that Restart=on-failure cannot crash-loop
  indefinitely. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/191
* Thu Aug 27 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.3-2PGDG
- Add Amazon Linux 2023 support

* Sun Aug 9 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.3-1PGDG
- Update to 2.0.3 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v2.0.3

* Thu Jul 9 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.2-1PGDG
- Update to 2.0.2 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v2.0.2

* Mon Jun 22 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.1-1PGDG
- Update to 2.0.1 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v2.0.1

* Mon May 25 2026 Devrim Gündüz <devrim@gunduz.org> 2.0.0-1PGDG
- Update to 2.0.0 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v2.0.0

* Mon Apr 27 2026 Devrim Gündüz <devrim@gunduz.org> 1.22.7-1PGDG
- Update to 1.22.7 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.22.7

* Thu Mar 26 2026 Devrim Gündüz <devrim@gunduz.org> 1.22.6-1PGDG
- Update to 1.22.6 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.22.6

* Sat Feb 28 2026 Devrim Gündüz <devrim@gunduz.org> 1.22.5-1PGDG
- Update to 1.22.5 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.22.5

* Thu Feb 19 2026 Devrim Gündüz <devrim@gunduz.org> 1.22.4-1PGDG
- Update to 1.22.4 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.22.4

* Fri Jan 23 2026 Devrim Gündüz <devrim@gunduz.org> 1.22.3-1PGDG
- Update to 1.22.3 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.22.3

* Wed Dec 17 2025 Devrim Gündüz <devrim@gunduz.org> 1.22.2-1PGDG
- Update to 1.22.2 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.22.2

* Wed Nov 26 2025 Devrim Gündüz <devrim@gunduz.org> 1.22.1-1PGDG
- Update to 1.22.1 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.22.1

* Mon Nov 10 2025 Devrim Gündüz <devrim@gunduz.org> 1.22.0-2PGDG
- Provide user and group consul to fix SLES-16 installations

* Mon Oct 27 2025 Devrim Gündüz <devrim@gunduz.org> 1.22.0-1PGDG
- Update to 1.22.0 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.22.0

* Thu Sep 25 2025 Devrim Gündüz <devrim@gunduz.org> 1.21.5-2PGDG
- Add sysusers.d and tmpfiles.d config file to allow rpm to create
  users/groups automatically.

* Tue Sep 23 2025 Devrim Gündüz <devrim@gunduz.org> 1.21.5-1PGDG
- Update to 1.21.5 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.21.5

* Wed Aug 13 2025 Devrim Gündüz <devrim@gunduz.org> 1.21.4-1PGDG
- Update to 1.21.4 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.21.4

* Thu Jul 24 2025 Devrim Gündüz <devrim@gunduz.org> 1.21.3-1PGDG
- Update to 1.21.3 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.21.3

* Tue Jun 24 2025 Devrim Gündüz <devrim@gunduz.org> 1.21.2-1PGDG
- Update to 1.21.2 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.21.2

* Wed Jun 18 2025 Devrim Gündüz <devrim@gunduz.org> 1.21.1-2PGDG
- Rebuild on some platforms because of a signature issue.

* Mon Jun 16 2025 Devrim Gündüz <devrim@gunduz.org> 1.21.1-1PGDG
- Update to 1.21.1 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.21.1

* Wed May 7 2025 Devrim Gündüz <devrim@gunduz.org> 1.21.0-1PGDG
- Update to 1.21.0 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.21.0

* Mon Apr 28 2025 Devrim Gündüz <devrim@gunduz.org> 1.20.6-1PGDG
- Update to 1.20.6 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.20.6

* Thu Mar 13 2025 Devrim Gündüz <devrim@gunduz.org> 1.20.5-1PGDG
- Update to 1.20.5 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.20.5

* Thu Feb 20 2025 Devrim Gündüz <devrim@gunduz.org> 1.20.4-1PGDG
- Update to 1.20.4 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.20.4

* Sun Feb 16 2025 Devrim Gündüz <devrim@gunduz.org> 1.20.3-1PGDG
- Update to 1.20.3 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.20.3

* Mon Jan 6 2025 Devrim Gündüz <devrim@gunduz.org> 1.20.2-1PGDG
- Update to 1.20.2 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.20.2

* Fri Nov 1 2024 Devrim Gündüz <devrim@gunduz.org> 1.20.1-1PGDG
- Update to 1.20.1 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.20.1

* Tue Oct 15 2024 Devrim Gündüz <devrim@gunduz.org> 1.20.0-1PGDG
- Update to 1.20.0 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.20.0

* Thu Aug 29 2024 Devrim Gündüz <devrim@gunduz.org> 1.19.2-1PGDG
- Update to 1.19.2 per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.19.2

* Fri Jul 12 2024 Devrim Gündüz <devrim@gunduz.org> 1.19.1-1PGDG
- Update to 1.19.1, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.19.1

* Fri Jun 14 2024 Devrim Gündüz <devrim@gunduz.org> 1.19.0-1PGDG
- Update to 1.19.0, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.19.0

* Mon May 20 2024 Devrim Gündüz <devrim@gunduz.org> 1.18.2-1PGDG
- Update to 1.18.2, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.18.2

* Fri Mar 29 2024 Devrim Gündüz <devrim@gunduz.org> 1.18.1-1PGDG
- Update to 1.18.1, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.18.1

* Thu Feb 29 2024 Devrim Gündüz <devrim@gunduz.org> 1.18.0-1PGDG
- Update to 1.18.0, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.18.0

* Wed Feb 21 2024 Devrim Gündüz <devrim@gunduz.org> 1.17.3-1PGDG
- Update to 1.17.3, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.17.3
- Enable builds on SLES-15.

* Tue Jan 23 2024 Devrim Gündüz <devrim@gunduz.org> 1.17.2-1PGDG
- Update to 1.17.2, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.17.2

* Fri Dec 15 2023 Devrim Gündüz <devrim@gunduz.org> 1.17.1-1PGDG
- Update to 1.17.1, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.17.1

* Thu Nov 9 2023 Devrim Gündüz <devrim@gunduz.org> 1.17.0-1PGDG
- Update to 1.17.0, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.17.0

* Thu Nov 2 2023 Devrim Gündüz <devrim@gunduz.org> 1.16.3-1PGDG
- Update to 1.16.3, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.16.3

* Wed Sep 20 2023 Devrim Gündüz <devrim@gunduz.org> 1.16.2-1PGDG
- Update to 1.16.2, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.16.2

* Wed Aug 9 2023 Devrim Gündüz <devrim@gunduz.org> 1.16.1-1PGDG
- Update to 1.16.1, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.16.1

* Mon Jul 3 2023 Devrim Gündüz <devrim@gunduz.org> 1.16.0-1
- Update to 1.16.0, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.16.0
- Add PGDG branding

* Fri Jun 2 2023 Devrim Gündüz <devrim@gunduz.org> 1.15.3-1
- Update to 1.15.3, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.15.3
- Add SLES 15 support.

* Mon Apr 10 2023 Devrim Gündüz <devrim@gunduz.org> 1.15.2-1
- Update to 1.15.2, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.15.2

* Sun Mar 12 2023 Devrim Gündüz <devrim@gunduz.org> 1.15.1-1
- Update to 1.15.1, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.15.1

* Mon Feb 27 2023 Devrim Gündüz <devrim@gunduz.org> 1.15.0-1
- Update to 1.15.0, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.15.0

* Mon Jan 30 2023 Devrim Gündüz <devrim@gunduz.org> 1.14.4-1
- Update to 1.14.4, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.14.4

* Thu Dec 15 2022 Devrim Gündüz <devrim@gunduz.org> 1.14.3-1
- Update to 1.14.3, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.14.3

* Wed Nov 23 2022 Devrim Gündüz <devrim@gunduz.org> 1.14.1-1
- Update to 1.14.1, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.14.1

* Wed Nov 16 2022 Devrim Gündüz <devrim@gunduz.org> 1.14.0-1
- Update to 1.14.0, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.14.0
- Remove RHEL 6 bits
- Enable builds on aarch64, and make sure that the package is
  not built on ppc64le.

* Fri Oct 21 2022 Devrim Gündüz <devrim@gunduz.org> 1.13.3-1
- Update to 1.13.3, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.13.3

* Fri Sep 23 2022 Devrim Gündüz <devrim@gunduz.org> 1.13.2-1
- Update to 1.13.2, per changes described at:
  https://github.com/hashicorp/consul/releases/tag/v1.13.2

* Fri Aug 19 2022 Devrim Gündüz <devrim@gunduz.org> 1.13.1-1
- Update to 1.13.1

* Wed Jul 20 2022 Devrim Gündüz <devrim@gunduz.org> 1.12.3-1
- Update to 1.12.3

* Tue May 31 2022 Devrim Gündüz <devrim@gunduz.org> 1.12.1-1
- Update to 1.12.1

* Wed May 11 2022 Devrim Gündüz <devrim@gunduz.org> 1.12.0-1
- Update to 1.12.0

* Wed Apr 20 2022 Devrim Gündüz <devrim@gunduz.org> 1.11.5-1
- Update to 1.11.5

* Fri Mar 11 2022 Devrim Gündüz <devrim@gunduz.org> 1.11.4-1
- Update to 1.11.4

* Fri Oct 1 2021 Devrim Gündüz <devrim@gunduz.org> 1.30.3-1
- Update to 1.10.3

* Fri Oct 2 2020 Devrim Gündüz <devrim@gunduz.org> 1.8.4-1
- Update to 1.8.4

* Thu Aug 6 2020 Devrim Gündüz <devrim@gunduz.org> 1.8.1-1
- Update to 1.8.1
- Disable telemetry.
- Fix config file extension, per Hüseyin Sönmez
- Make sure that consul will restart after a failure, per gripe
  from Hüseyin Sönmez.

* Fri Mar 27 2020 Devrim Gündüz <devrim@gunduz.org> 1.7.2-1
- Update to 1.7.2

* Tue Sep 3 2019 Devrim Gündüz <devrim@gunduz.org> 1.6.0
- Initial packaging for PostgreSQL RPM Repository

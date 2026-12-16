%define		_build_id_links none
%global		debug_package %{nil}
%global		_missing_build_ids_terminate_build 0

%ifarch x86_64
%global		tarballarch amd64
%endif
%ifarch ppc64le
%global		tarballarch ppc64le
%endif
%ifarch aarch64
%global		tarballarch arm64
%endif

Name:		etcd
Version:	3.7.5
Release:	1PGDG%{?dist}
Summary:	Distributed reliable key-value store
License:	ASL 2.0
URL:		https://github.com/%{name}-io/%{name}
Source0:	https://github.com/%{name}-io/%{name}/releases/download/v%{version}/%{name}-v%{version}-linux-%{tarballarch}.tar.gz
Source1:	%{name}.service
Source2:	%{name}.conf
Source6:	%{name}-sysusers.conf
Source7:	%{name}-tmpfiles.d

BuildRequires:	python3-devel
BuildRequires:	systemd-rpm-macros systemd
Requires:	systemd

Provides:	user(etcd) group(etcd)

%description
etcd is a distributed reliable key-value store for the most critical data
of a distributed system, with a focus on being:
- Simple: well-defined, user-facing API (gRPC)
- Secure: automatic TLS with optional client cert authentication
- Fast: benchmarked 10,000 writes/sec
- Reliable: properly distributed using Raft

%prep
%setup -q -n %{name}-v%{version}-linux-%{tarballarch}

%build

%install
%{__mkdir} -p %{buildroot}/%{_bindir}
%{__cp} etcd etcdctl etcdutl %{buildroot}/%{_bindir}

%{__mkdir} -p %{buildroot}/%{_sysconfdir}/%{name}
%{__cp} %{SOURCE2} %{buildroot}/%{_sysconfdir}/%{name}/%{name}.conf

%{__mkdir} -p %{buildroot}/%{_unitdir}
%{__cp} %{SOURCE1} %{buildroot}/%{_unitdir}/

%{__mkdir} -p %{buildroot}/%{_var}/lib/%{name}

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
%systemd_postun %{name}.service

%files
%defattr(-,root,root,-)
%doc README*
%dir %attr(750, etcd, etcd) %{_sysconfdir}/%{name}
%dir %attr(750, etcd, etcd) %{_var}/lib/%{name}
%config(noreplace) %{_sysconfdir}/%{name}/%{name}.conf
%attr(755, root, root) %{_bindir}/etcd
%attr(755, root, root) %{_bindir}/etcdctl
%attr(755, root, root) %{_bindir}/etcdutl
%{_sysusersdir}/%{name}-pgdg.conf
%{_tmpfilesdir}/%{name}.conf
%{_unitdir}/%{name}.service

%changelog
* Wed Dec 16 2026 Devrim Gündüz <devrim@gunduz.org> - 3.7.5-1PGDG
- Update to 3.7.5 per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.7.5
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/921

* Thu Nov 19 2026 Devrim Gündüz <devrim@gunduz.org> - 3.7.4-1PGDG
- Update to 3.7.4, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.7.4
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/669

* Fri Oct 23 2026 Devrim Gündüz <devrim@gunduz.org> - 3.7.3-1PGDG
- Update to 3.7.3, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.7.3
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/435

* Tue Sep 22 2026 Devrim Gündüz <devrim@gunduz.org> - 3.7.2-1PGDG
- Update to 3.7.2, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.7.2

* Fri Aug 28 2026 Devrim Gündüz <devrim@gunduz.org> - 3.7.1-2PGDG
- Add RestartSec and StartLimitIntervalSec/StartLimitBurst to the
  service file, so that Restart=on-failure cannot crash-loop
  indefinitely. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/191

* Tue Aug 18 2026 Devrim Gündüz <devrim@gunduz.org> - 3.7.1-1PGDG
- Update to 3.7.1, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.7.1

* Tue Aug 18 2026 Devrim Gündüz <devrim@gunduz.org> - 3.5.33-1PGDG
- Roll out 3.5.33 in order to be upgrade to 3.6.X from an existing 3.5
  cluster. Per https://etcd.io/docs/v3.7/upgrades/upgrade_3_6/

* Mon Jul 20 2026 Devrim Gündüz <devrim@gunduz.org> - 3.7.0-1PGDG
- Update to 3.7.0, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.7.0

* Sun May 3 2026 Devrim Gündüz <devrim@gunduz.org> - 3.6.11-1PGDG
- Update to 3.6.11, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.6.11

* Thu Apr 2 2026 Devrim Gündüz <devrim@gunduz.org> - 3.6.10-1PGDG
- Update to 3.6.10, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.6.10

* Sun Mar 22 2026 Devrim Gündüz <devrim@gunduz.org> - 3.6.9-1PGDG
- Update to 3.6.9, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.6.9

* Sat Feb 14 2026 Devrim Gündüz <devrim@gunduz.org> 3.6.8-2PGDG
- Provide user and group etcd to fix SLES-16 installations

* Sat Feb 14 2026 Devrim Gündüz <devrim@gunduz.org> - 3.6.8-1PGDG
- Update to 3.6.8, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.6.8
- Change ownership of /etc/etcd to etcd user. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/147

* Tue Dec 23 2025 Devrim Gündüz <devrim@gunduz.org> - 3.6.7-1PGDG
- Update to 3.6.7, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.6.7

* Wed Nov 12 2025 Devrim Gündüz <devrim@gunduz.org> - 3.6.6-1PGDG
- Update to 3.6.6, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.6.6

* Sat Sep 27 2025 Devrim Gündüz <devrim@gunduz.org> 3.6.5-2PGDG
- Add sysusers.d and tmpfiles.d config file to allow rpm to create
  users/groups automatically.

* Sun Sep 21 2025 Devrim Gündüz <devrim@gunduz.org> - 3.6.5-1PGDG
- Update to 3.6.5, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.6.5

* Sun Sep 21 2025 Devrim Gündüz <devrim@gunduz.org> - 3.6.5-1PGDG
- Update to 3.6.5, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.6.5

* Mon Jul 28 2025 Devrim Gündüz <devrim@gunduz.org> - 3.6.4-1PGDG
- Update to 3.6.4, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.6.4

* Wed Jul 23 2025 Devrim Gündüz <devrim@gunduz.org> - 3.6.3-1PGDG
- Update to 3.6.3, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.6.3

* Thu Jul 10 2025 Devrim Gündüz <devrim@gunduz.org> - 3.6.2-1PGDG
- Update to 3.6.2, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.6.2

* Fri Jun 6 2025 Devrim Gündüz <devrim@gunduz.org> - 3.6.1-1PGDG
- Update to 3.6.1, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.6.1

* Sun May 18 2025 Devrim Gündüz <devrim@gunduz.org> - 3.6.0-1PGDG
- Update to 3.6.0, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.6.0

* Wed Apr 16 2025 Devrim Gündüz <devrim@gunduz.org> - 3.5.21-1PGDG
- Update to 3.5.21, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.5.21

* Sat Mar 22 2025 Devrim Gündüz <devrim@gunduz.org> - 3.5.20-1PGDG
- Update to 3.5.20, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.5.20

* Fri Mar 7 2025 Devrim Gündüz <devrim@gunduz.org> - 3.5.19-1PGDG
- Update to 3.5.19, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.5.19

* Sun Jan 26 2025 Devrim Gündüz <devrim@gunduz.org> - 3.5.18-1PGDG
- Update to 3.5.18, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.5.18

* Wed Nov 13 2024 Devrim Gündüz <devrim@gunduz.org> - 3.5.17-1PGDG
- Update to 3.5.17, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.5.17
- Remove RHEL 7 bits

* Mon Sep 16 2024 Devrim Gündüz <devrim@gunduz.org> - 3.5.16-1PGDG
- Update to 3.5.16, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.5.16

* Wed Sep 4 2024 Devrim Gündüz <devrim@gunduz.org> - 3.5.15-3PGDG
- Revert 461e14935 and bd22ff818 per various complaints from users.

* Fri Jul 26 2024 Devrim Gündüz <devrim@gunduz.org> - 3.5.15-1PGDG
- Update to 3.5.15, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.5.15

* Sat Jun 1 2024 Devrim Gündüz <devrim@gunduz.org> - 3.5.14-1PGDG
- Update to 3.5.14, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.5.14

* Mon Apr 1 2024 Devrim Gündüz <devrim@gunduz.org> - 3.5.13-1PGDG
- Update to 3.5.13, per changes described at:
  https://github.com/etcd-io/etcd/releases/tag/v3.5.13

* Thu Feb 1 2024 Devrim Gündüz <devrim@gunduz.org> - 3.5.12-1PGDG
- Update to 3.5.12, per changes described at:
  https://github.com/etcd-io/etcd/blob/main/CHANGELOG/CHANGELOG-3.5.md#v3512-2024-01-31

* Fri Dec 8 2023 Devrim Gündüz <devrim@gunduz.org> - 3.5.11-1PGDG
- Update to 3.5.11, per changes described at:
  https://github.com/etcd-io/etcd/blob/main/CHANGELOG/CHANGELOG-3.5.md#v3511-tbd

* Tue Oct 31 2023 Devrim Gündüz <devrim@gunduz.org> - 3.5.10-1PGDG
- Update to 3.5.10, per changes described at:
  https://github.com/etcd-io/etcd/blob/main/CHANGELOG/CHANGELOG-3.5.md#v3510-2023-10-27

* Thu Aug 10 2023 Devrim Gündüz <devrim@gunduz.org> - 3.5.9-2PGDG
- Fix dependency on SLES 15, per report from Matt Baker:
  https://redmine.postgresql.org/issues/7847
- Add PGDG branding

* Mon May 15 2023 Devrim Gündüz <devrim@gunduz.org> - 3.5.9-1
- Update to 3.5.9, per changes described at:
  https://github.com/etcd-io/etcd/blob/main/CHANGELOG/CHANGELOG-3.5.md#v359-2023-05-11

* Thu May 4 2023 Devrim Gündüz <devrim@gunduz.org> - 3.5.8-1
- Update to 3.5.8, per changes described at:
  https://github.com/etcd-io/etcd/blob/main/CHANGELOG/CHANGELOG-3.5.md#v358-2023-04-13

* Fri Mar 17 2023 Devrim Gündüz <devrim@gunduz.org> - 3.5.7-2
- Enable builds on RHEL 7

* Mon Jan 30 2023 Devrim Gündüz <devrim@gunduz.org> - 3.5.7-1
- Update to 3.5.7, per changes described at:
  https://github.com/etcd-io/etcd/blob/main/CHANGELOG/CHANGELOG-3.5.md#v357-2023-01-20

* Wed Nov 23 2022 Devrim Gündüz <devrim@gunduz.org> - 3.5.6-1
- Update to 3.5.6

* Wed Nov 16 2022 Devrim Gündüz <devrim@gunduz.org> - 3.5.5-2
- Make sure that we pick up the correct tarball for all supported
  architectures, not a single one.

* Mon Oct 24 2022 Devrim Gündüz <devrim@gunduz.org> - 3.5.5-1
- Update to 3.5.5
- Enable v2 protocol by default,  per Alexandre Pereira:
  https://redmine.postgresql.org/issues/7704

* Wed Sep 14 2022 Devrim Gündüz <devrim@gunduz.org> - 3.5.4-2
- Make sure that we don't override the config file, per report and
  fix from Matt Baker.
- Create working directory, so that the daemon can start out of the box.

* Thu Aug 18 2022 Devrim Gündüz <devrim@gunduz.org> - 3.5.4-1
- Initial packaging for PostgreSQL RPM repository.

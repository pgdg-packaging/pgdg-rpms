Name:		pgdg-redhat-nonfree-repo
Version:	42.0
Release:	25PGDG
Summary:	PostgreSQL PGDG RPMs - DNF Repository Configuration for RHEL / Rocky Linux / AlmaLinux NonFree
License:	PostgreSQL
URL:		https://yum.postgresql.org
Source0:	https://yum.postgresql.org/keys/PGDG-RPM-GPG-KEY-RHEL-nonfree
# PostgreSQL 19 and later are not supported on RHEL 8:
%if 0%{?rhel} == 8
Source2:	pgdg-redhat-nonfree-all-rhel8.repo
%else
Source2:	pgdg-redhat-nonfree-all.repo
%endif
BuildArch:	noarch
Requires:	/etc/redhat-release

%description
This package contains dnf configuration for Red Hat Enterprise Linux, Rocky Linux,
AlmaLinux non-free repository, and also the GPG key for PGDG RPMs.

%prep
%setup -q -c -T

%build

%install
%{__rm} -rf %{buildroot}

%{__mkdir} -p %{buildroot}%{_sysconfdir}/pki/rpm-gpg

%{__install} -Dpm 644 %{SOURCE0} \
	%{buildroot}%{_sysconfdir}/pki/rpm-gpg/

%{__install} -dm 755 %{buildroot}%{_sysconfdir}/yum.repos.d

%{__install} -pm 644 %{SOURCE2} \
	%{buildroot}%{_sysconfdir}/yum.repos.d/pgdg-redhat-nonfree-all.repo

%post
# 42.0-21 and older shipped a repo file with rhel-$releasever-$basearch. If the
# admin changed that file, rpm kept it (%%config(noreplace)), so point it to the
# dnf variables, keeping the other changes. The new file is still available as
# pgdg-redhat-nonfree-all.repo.rpmnew.
if [ $1 -gt 1 ] && [ -f %{_sysconfdir}/yum.repos.d/pgdg-redhat-nonfree-all.repo ] && \
	grep -q 'rhel-\$releasever-\$basearch' %{_sysconfdir}/yum.repos.d/pgdg-redhat-nonfree-all.repo; then
	sed -i \
		-e 's#rhel-\$releasever-\$basearch#rhel-$releasever_major.$releasever_minor-$basearch#g' \
		-e 's#AlmaLinux \$releasever #AlmaLinux $releasever_major.$releasever_minor #g' \
		%{_sysconfdir}/yum.repos.d/pgdg-redhat-nonfree-all.repo
fi

# dnf in EL 8 and EL 9.6 does not set $releasever_major and $releasever_minor,
# so the repo file URLs are not expanded and return 404. For such dnf versions,
# set them from the OS release. dnf in EL 9.7 and later (and in all EL 10
# releases) detects them itself and ignores these files, so the repos still
# follow later OS minor version updates.
. /etc/os-release
case "${VERSION_ID}" in
	*[!0-9.]*|"") ;;
	*.*)
		if ! /usr/libexec/platform-python -c 'import dnf.rpm; dnf.rpm.detect_releasevers' >/dev/null 2>&1; then
			%{__mkdir} -p %{_sysconfdir}/dnf/vars
			[ -e %{_sysconfdir}/dnf/vars/releasever_major ] || \
				echo "${VERSION_ID%%%%.*}" > %{_sysconfdir}/dnf/vars/releasever_major
			[ -e %{_sysconfdir}/dnf/vars/releasever_minor ] || \
				echo "${VERSION_ID#*.}" > %{_sysconfdir}/dnf/vars/releasever_minor
		fi
		;;
esac
exit 0

%files
%defattr(-,root,root,-)
%config(noreplace) %{_sysconfdir}/yum.repos.d/*
%dir %{_sysconfdir}/pki/rpm-gpg
%{_sysconfdir}/pki/rpm-gpg/*

%changelog
* Fri Dec 25 2026 Devrim Gündüz <devrim@gunduz.org> - 42.0-25PGDG
- Remove v19 and v20 repos from RHEL 8, as v18 is the last major release
  for that distro. Use a separate repo file for RHEL 8.

* Mon Dec 14 2026 Devrim Gündüz <devrim@gunduz.org> - 42.0-24PGDG
- Remove v14 repos

* Thu Nov 19 2026 Devrim Gündüz <devrim@gunduz.org> - 42.0-23PGDG
- Add v19 stable repo.

* Thu Jul 16 2026 Devrim Gündüz <devrim@gunduz.org> - 42.0-22PGDG
- Add v19 and v20 testing repos
- Use $releasever_major.$releasever_minor in the repo file, so that the repos
  follow the OS minor version, like the main repository RPM. Set them in
  /etc/dnf/vars from the OS release when the installed dnf cannot detect them
  (EL 8 and 9.6), and update locally modified repo files. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/215

* Fri Jan 9 2026 Devrim Gündüz <devrim@gunduz.org> - 42.0-21PGDG
- Remove v13 repos

* Sun Sep 28 2025 Devrim Gündüz <devrim@gunduz.org> - 42.0-20PGDG
- Rebuild because of a missing signature

* Sat Sep 27 2025 Devrim Gündüz <devrim@gunduz.org> - 42.0-19PGDG
- Add v18 repositories

* Mon Jun 2 2025 Devrim Gündüz <devrim@gunduz.org> - 42.0-18PGDG
- Fix debuginfo URLs

* Wed Apr 30 2025 Devrim Gündüz <devrim@gunduz.org> - 42.0-17PGDG
- Use new URLs for SRPMs

* Tue Mar 25 2025 Devrim Gündüz <devrim@gunduz.org> - 42.0-16PGDG
- Remove v12 repos
- Add -debuginfo repos
- Fix/update srpm repo names so that they have -source at the end
  and move them to the new URL.

* Wed Sep 25 2024 Devrim Gündüz <devrim@gunduz.org> - 42.0-15PGDG
- Add v17 repositories
- Remove RHEL 7 bits

* Tue Dec 26 2023 Devrim Gündüz <devrim@gunduz.org> - 42.0-14PGDG
- Update GPG keys

* Wed Nov 29 2023 Devrim Gündüz <devrim@gunduz.org> - 42.0-13PGDG
- Remove v16 repos from RHEL 7

* Wed Sep 13 2023 Devrim Gündüz <devrim@gunduz.org> - 42.0-12PGDG
- Add v16 repos

* Sat Oct 22 2022 Devrim Gündüz <devrim@gunduz.org> - 42.0-11
- Add v15 repo

* Fri Dec 17 2021 Devrim Gündüz <devrim@gunduz.org> - 42.0-10
- Add v14 repo
- Remove 9.6 and 10 repos
- Remove failovermethod parameter from repo file.

* Sat May 8 2021 Devrim Gündüz <devrim@gunduz.org> - 42.0-9
- Sign repository metadata to fix CVE-2021-20271, per
  https://access.redhat.com/security/cve/cve-2021-20271
- Rename GPG key, so that it does not conflict with primary repo.

* Sun Sep 27 2020 Devrim Gündüz <devrim@gunduz.org> - 42.0-8
- Add missing repos, remove obsoleted repos.

* Thu Sep 17 2020 Devrim Gündüz <devrim@gunduz.org> - 42.0-7
- Add v13 stable repo.

* Fri Nov 15 2019 Devrim Gündüz <devrim@gunduz.org> - 42.0-6
- Initial configuration for non-free repo
- Do not replace repo config file after each update. Per #4905

* Wed Sep 25 2019 Devrim Gündüz <devrim@gunduz.org> - 42.0-5
- Enable v12 stable repo, and improve description of repo names.
- Drop support for Scientific Linux (project discontinued)
- Add v13 testing repo, and make repo files more consistent with RHEL ones.

* Wed Apr 17 2019 Devrim Gündüz <devrim@gunduz.org> - 42.0-4
- Remove major version from GPG file name in the repo file as well.

* Tue Apr 16 2019 Devrim Gündüz <devrim@gunduz.org> - 42.0-3
- Remove major version from GPG file name, per various reports.

* Thu Apr 11 2019 Devrim Gündüz <devrim@gunduz.org> - 42.0-2
- Disable v12 testing repo, it is still in development phase. Per Dave Page.

* Wed Apr 10 2019 Devrim Gündüz <devrim@gunduz.org> - 42.0
- The new repo package, that contains all supported distros.

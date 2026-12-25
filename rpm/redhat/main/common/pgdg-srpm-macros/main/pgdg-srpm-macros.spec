
%if 0%{?fedora} || 0%{?rhel}
%global macros_dir %{_rpmconfigdir}/macros.d
%else
%global macros_dir %{_sysconfdir}/rpm
%endif

Name:		pgdg-srpm-macros
Version:	2.6.1
Release:	1PGDG%{?dist}
Summary:	SRPM macros for building PostgreSQL PGDG Packages

License:	PostgreSQL
URL:		https://github.com/pgdg-packaging/%{name}
Source0:	https://github.com/pgdg-packaging/%{name}/archive/refs/tags/%{version}.tar.gz
BuildArch:	noarch

%description
A set of macros for building PostgreSQL PGDG packages. 3rd party packagers can
override these macros and use their own.

%prep
%setup -q

%build
echo no build stage needed

%install
%{__install} -p -D -m 0644 macros.pgdg-postgresql %{buildroot}/%{macros_dir}/macros.pgdg-postgresql
%{__install} -p -D -m 0644 pgdg-check-functions.sh %{buildroot}%{_rpmconfigdir}/pgdg-check-functions.sh

%files
%doc README.md
%license LICENSE.txt
%{macros_dir}/macros.pgdg-postgresql
%{_rpmconfigdir}/pgdg-check-functions.sh

%changelog
* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.6.1-1PGDG
- Update to 2.6.1 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/2.6.1
- Adds SLES 16.1 support to %%pgdg_python3_setup. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Wed Nov 04 2026 Devrim Gündüz <devrim@gunduz.org> - 2.6.0-1PGDG
- Update to 2.6.0 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/2.6.0
- Adds %%pgdg_python3_obsoletes_prev, which obsoletes the python3.14-*
  names of the Fedora 44 packages on Fedora 45, so that they are replaced
  on upgrades instead of blocking dnf system-upgrade.

* Wed Oct 28 2026 Devrim Gündüz <devrim@gunduz.org> - 2.5.1-1PGDG
- Update to 2.5.1 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/2.5.1
- Adds %%pgdg_libmemcachedinstdir (/usr/pgdg-libmemcached), for
  pgdg-libmemcached-awesome on RHEL 10. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Wed Oct 28 2026 Devrim Gündüz <devrim@gunduz.org> - 2.5.0-1PGDG
- Update to 2.5.0 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/2.5.0
- Adds %%pgdg_python3_setup, which replaces the per-distro Python block
  and the __ospython macro in the PGDG Python packages. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Sun Oct 25 2026 Devrim Gündüz <devrim@gunduz.org> - 2.4.0-1PGDG
- Update to 2.4.0 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/2.4.0

* Fri Oct 23 2026 Devrim Gündüz <devrim@gunduz.org> - 2.3.0-1PGDG
- Update to 2.3.0 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/2.3.0
- Adds the install prefixes of pgdg-libargon2, pgdg-libmongoc,
  pgdg-libscrypt and pgdg-libsodium, which replace EPEL packages for
  pg_pwhash, mongo_fdw, postgresbson and pgsodium on RHEL. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Fri Oct 23 2026 Devrim Gündüz <devrim@gunduz.org> - 2.2.0-1PGDG
- Update to 2.2.0 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/2.2.0
- Adds the install prefix of pgdg-libssh2, which replaces the EPEL libssh2
  package for pgBackRest on RHEL. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/422
- Removes the OGDI macros, as the ogdi41 package is obsolete.

* Thu Oct 22 2026 Devrim Gündüz <devrim@gunduz.org> - 2.1.0-1PGDG
- Update to 2.1.0 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/2.1.0
- Adds the versionless install prefixes of the new pgdg-* packages, which
  replace the EPEL packages of the GIS stack on RHEL. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Mon Sep 28 2026 Devrim Gündüz <devrim@gunduz.org> - 2.0.0-1PGDG
- Update to 2.0.0 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/2.0.0
- Install pgdg-check-functions.sh, the shell functions behind the new
  %%pgdg_check_init and %%pgdg_check_installcheck macros.

* Wed Sep 23 2026 Devrim Gündüz <devrim@gunduz.org> - 1.0.56-1PGDG
- Update to 1.0.56 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/1.0.56
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/1.0.55

* Tue Aug 18 2026 Devrim Gündüz <devrim@gunduz.org> - 1.0.54-1PGDG
- Update to 1.0.54 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/1.0.54

* Tue Mar 10 2026 Devrim Gündüz <devrim@gunduz.org> - 1.0.53-1PGDG
- Update to 1.0.53 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/1.0.53

* Thu Nov 13 2025 Devrim Gündüz <devrim@gunduz.org> - 1.0.52-2PGDG
- Rebuild because of package signing issue

* Mon Nov 10 2025 Devrim Gündüz <devrim@gunduz.org> - 1.0.52-1PGDG
- Update to 1.0.52 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/1.0.52

* Thu Sep 18 2025 Devrim Gündüz <devrim@gunduz.org> - 1.0.51-1PGDG
- Update to 1.0.51 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/1.0.51

* Tue Aug 26 2025 Devrim Gündüz <devrim@gunduz.org> - 1.0.50-1PGDG
- Update to 1.0.50 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/1.0.50

* Fri May 23 2025 Devrim Gündüz <devrim@gunduz.org> - 1.0.49-1PGDG
- Update to 1.0.49 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/1.0.49

* Wed Apr 2 2025 Devrim Gündüz <devrim@gunduz.org> - 1.0.48-1PGDG
- Update to 1.0.48 per changes described at:
  https://github.com/pgdg-packaging/pgdg-srpm-macros/releases/tag/1.0.48

* Thu Feb 27 2025 Devrim Gündüz <devrim@gunduz.org> - 1.0.47-1PGDG
- Switch to the new repository.

* Thu Feb 27 2025 Devrim Gündüz <devrim@gunduz.org> - 1.0.46-1PGDG
- Remove obsoleted entries from the macros file.

* Mon Dec 23 2024 Devrim Gündüz <devrim@gunduz.org> - 1.0.45-1PGDG
- Add GeOS 3.10 and update PROJ to 9.5.1

* Mon Sep 16 2024 Devrim Gündüz <devrim@gunduz.org> - 1.0.44-1PGDG
- Add PROJ 9.5

* Tue Sep 10 2024 Devrim Gündüz <devrim@gunduz.org> - 1.0.43-1PGDG
- Add GeOS 3.13

* Thu Aug 22 2024 Devrim Gündüz <devrim@gunduz.org> - 1.0.42-1PGDG
- Update GDAL39 to 3.9.2

* Fri Jul 5 2024 Devrim Gündüz <devrim@gunduz.org> - 1.0.41-1PGDG
- Update GDAL39 to 3.9.1, GeOS to 3.12.2 and PROJ to 9.4.1.

* Mon May 13 2024 Devrim Gündüz <devrim@gunduz.org> - 1.0.40-1PGDG
- Add GDAL 3.9.0

* Mon Apr 1 2024 Devrim Gündüz <devrim@gunduz.org> - 1.0.39-1PGDG
- Remove libgeotiff16

* Fri Mar 22 2024 Devrim Gündüz <devrim@gunduz.org> - 1.0.38-1PGDG
- Add PROJ 9.4.X

* Sun Feb 18 2024 Devrim Gündüz <devrim@gunduz.org> - 1.0.37-1PGDG
- Update GeOS 3.12, 3.11 and 3.10 to latest minor versions and GDAL to 3.8.4

* Mon Jan 15 2024 Devrim Gündüz <devrim@gunduz.org> - 1.0.36-1PGDG
- Update gdal38 to 3.8.3, and proj93 to 9.3.1.

* Mon Dec 4 2023 Devrim Gündüz <devrim@gunduz.org> - 1.0.35-1PGDG
- Add GDAL 3.8, remove GDAL 3.4, 3.2, 3.1 and 3.0, and remove
  Proj 9.0, 8.1, 8.0, 7.1 and 7.0.

* Wed Sep 13 2023 Devrim Gündüz <devrim@gunduz.org> - 1.0.34-1PGDG
- Update libgeotiffmajorversion to 17, add Proj 9.3, and update GDAL
  to 3.7.2

* Mon Aug 21 2023 Devrim Gündüz <devrim@gunduz.org> - 1.0.33-2PGDG
- Remove RHEL 6 bits

* Thu Aug 10 2023 Devrim Gündüz <devrim@gunduz.org> - 1.0.33-1PGDG
- Add GDAL 3.7 and GeOS 3.12.0
- Update PROJ to 9.2.1
- Add PGDG branding.

* Mon Mar 27 2023 Devrim Gündüz <devrim@gunduz.org> - 1.0.32-1
- Add libgeotiff16instdir macro, remove obsoleted llvm macro,
  update copyright year.

* Thu Mar 23 2023 Devrim Gündüz <devrim@gunduz.org> - 1.0.31-1
- Update GeOS 311 to 3.11.2

* Wed Mar 15 2023 Devrim Gündüz <devrim@gunduz.org> - 1.0.30-1
- Add Proj 9.2.0
- Update GDAL36 to 3.6.3

* Mon Dec 5 2022 Devrim Gündüz <devrim@gunduz.org> - 1.0.29-1
- Remove AT support from RHEL 7 - ppc64le
- Update Proj to 9.1.1

* Wed Nov 23 2022 Devrim Gündüz <devrim@gunduz.org> - 1.0.28-1
- Update GeOS to 3.11.1

* Mon Nov 14 2022 Devrim Gündüz <devrim@gunduz.org> - 1.0.27-1
- Add GDAL 3.6.0 and reorder some items

* Fri Sep 16 2022 Devrim Gündüz <devrim@gunduz.org> - 1.0.26-1
- Add Proj 9.1.0 and update GDAL to 3.5.2

* Fri Aug 19 2022 Devrim Gündüz <devrim@gunduz.org> - 1.0.25-1
- Add GDAL 3.5

* Tue Jul 12 2022 Devrim Gündüz <devrim@gunduz.org> - 1.0.24-1
- Add GeOS 3.11, update GeOS 3.10, GDAL 3.4 and PROJ 9.0.

* Wed Mar 2 2022 Devrim Gündüz <devrim@gunduz.org> - 1.0.23-1
- Add Proj 9.0

* Fri Jan 7 2022 Devrim Gündüz <devrim@gunduz.org> - 1.0.22-1
- Update PROJ to 8.2.1 and GDAL to 3.4.1

* Thu Dec 16 2021 Devrim Gündüz <devrim@gunduz.org> - 1.0.21-1
- Add PROJ 8.2 support

* Tue Oct 26 2021 Devrim Gündüz <devrim@gunduz.org> - 1.0.20-1
- Add GDAL 3.4.0, update GeOS 3.9 to 3.9.2

* Tue Oct 26 2021 Devrim Gündüz <devrim@gunduz.org> - 1.0.19-1
- Add GeOS 3.10

* Wed Sep 1 2021 Devrim Gündüz <devrim@gunduz.org> - 1.0.18-1
- Update GDAL and Proj versions.

* Wed Sep 1 2021 Devrim Gündüz <devrim@gunduz.org> - 1.0.17-1
- Add libgeotiff17 macros

* Thu Aug 26 2021 Devrim Gündüz <devrim@gunduz.org> - 1.0.16-1
- Add Proj 8.1 and GDAL 3.2 macros.

* Thu Jun 17 2021 Devrim Gündüz <devrim@gunduz.org> - 1.0.15-1
- Add version specific macros for gdal

* Tue May 18 2021 Devrim Gündüz <devrim@gunduz.org> - 1.0.14-1
- Update PROJ to 8.0.1 and GDAL to 3.2.3.

* Mon Mar 8 2021 Devrim Gündüz <devrim@gunduz.org> - 1.0.13-1
- Update PROJ to 8.0.0, GDAL to 3.2.2 and GeOS to 3.9.1

* Fri Jan 8 2021 Devrim Gündüz <devrim@gunduz.org> - 1.0.12-1
- Introduce pgdg_set_llvm_variables macro, to specify which
  distro/arch combinations have llvm support.

* Wed Jan 6 2021 Devrim Gündüz <devrim@gunduz.org> - 1.0.11-1
- Update GDAL to 3.2.1 and PROJ to 7.2.1

* Sun Dec 20 2020 2020 Devrim Gündüz <devrim@gunduz.org> - 1.0.10-1
- Update GeOS to 3.9.0

* Fri Nov 27 2020 Devrim Gündüz <devrim@gunduz.org> - 1.0.9-1
- Add custom macros for (supported) PROJ versions. Without this,
  all PROJ packages would install under the same directory, whatever
  the latest version is.

* Thu Nov 5 2020 Devrim Gündüz <devrim@gunduz.org> - 1.0.8-1
- Remove libspatialitemajorversion macro definition. Apparently
  conditional does not work in the macro file.
- Update Proj to 7.2.0, GDAL to 3.2.0

* Fri Oct 30 2020 Devrim Gündüz <devrim@gunduz.org> - 1.0.7-1
- Add missing libspatialitemajorversion macro.

* Thu Oct 8 2020 Devrim Gündüz <devrim@gunduz.org> - 1.0.6-1
- Add IBM Advance Toolchain 12, 13 and 14 support

* Tue Sep 29 2020 Devrim Gündüz <devrim@gunduz.org> - 1.0.5-1
- Update libgeotiff to 1.6
- Update GDAL to 3.1.3

* Mon Aug 17 2020 Devrim Gündüz <devrim@gunduz.org> - 1.0.4-1
- Update Proj to 7.1.0
- Add AT 11 support

* Mon May 11 2020 John K. Harvey <john.harvey@crunchydata.com> - 1.0.3-2
- Small fix for plpython3 macro for EL-7

* Sun May 10 2020 Devrim Gündüz <devrim@gunduz.org> - 1.0.3-1
- Make plpython3 macro consistent with the PostgreSQL spec file.
  Per John K. Harvey.

* Tue May 5 2020 Devrim Gündüz <devrim@gunduz.org> - 1.0.2-1
- Update Proj to 7.0.1

* Thu Apr 16 2020 Devrim Gündüz <devrim@gunduz.org> - 1.0.1-1
- Add CXX flags for PPC64LE. Extracted from another patch by Talha.

* Fri May 31 2019 Devrim Gündüz <devrim@gunduz.org> - 1.0.0-1
- Initial packaging for PostgreSQL RPM Repository

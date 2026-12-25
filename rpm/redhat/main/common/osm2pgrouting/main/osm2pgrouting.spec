%global sname	osm2pgrouting

Summary:	Import tool for OpenStreetMap data to pgRouting database
Name:		%{sname}
Version:	3.0.1
Release:	2PGDG%{dist}
License:	GPLv2
Source0:	https://github.com/pgRouting/%{sname}/archive/v%{version}.tar.gz
URL:		https://github.com/pgRouting/%{sname}/
BuildRequires:	gcc-c++ libpqxx-devel libpq5-devel
%if 0%{?suse_version} == 1500
BuildRequires:	libexpat-devel libboost_program_options1_66_0-devel
Requires:	libboost_program_options1_66_0 libpqxx-6_4
%endif
%if 0%{?suse_version} >= 1600
BuildRequires:	libexpat-devel libboost_program_options1_86_0-devel
Requires:	libboost_program_options1_86_0
%if 0%{?suse_version} >= 1610
Requires:	libpqxx-7_10
%else
Requires:	libpqxx-6_4
%endif
%endif
%if 0%{?fedora} || 0%{?rhel} >= 8
BuildRequires:	expat-devel
Requires:	boost-program-options libpqxx
%endif

BuildRequires:	cmake >= 3.22 boost-devel >= 1.53

# libpqxx 8 needs C++20 <format>, which GCC 11 lacks:
%if 0%{?rhel} == 9
BuildRequires:	gcc-toolset-15 gcc-toolset-15-gcc gcc-toolset-15-gcc-c++ gcc-toolset-15-gcc-plugin-annobin
%endif
%if 0%{?amzn} == 2023
BuildRequires:	gcc14 gcc14-c++
%endif
Requires:	libpq5

Obsoletes:	%{sname}_15 <= 2.3.8
Obsoletes:	%{sname}_14 <= 2.3.8
Obsoletes:	%{sname}_13 <= 2.3.8

%description
Import tool for OpenStreetMap data to pgRouting database.

%prep
%setup -q -n %{sname}-%{version}
%if 0%{?suse_version} >= 1600
# The libpqxx headers of SLES 16 (6.4 on 16.0, 7.10 on 16.1) need C++17:
sed -i 's/CMAKE_CXX_STANDARD 14/CMAKE_CXX_STANDARD 17/' CMakeLists.txt
%endif
%build
%if 0%{?rhel} == 9
export PATH=/opt/rh/gcc-toolset-15/root/usr/bin/:$PATH
%endif
%if 0%{?amzn} == 2023
export CC=/usr/bin/gcc14-gcc
export CXX=/usr/bin/gcc14-g++
%undefine _annotated_build
%endif
%{?set_build_flags}
cmake .. \
	-DCMAKE_INSTALL_PREFIX=%{_prefix} \
	-DPOSTGRESQL_INCLUDE_DIR:PATH=%{_includedir} \
	-DPOSTGRESQL_LIBRARIES:PATH=%{_libdir}/libpq.so.5 \
	-DCMAKE_BUILD_TYPE=Release \
	-H. -Bbuild

cd build/
%{__make}

%install
%{__rm} -rf %{buildroot}
%{__make} -C build install DESTDIR=%{buildroot}

%post	-p /sbin/ldconfig
%postun	-p /sbin/ldconfig

%files
%defattr(644,root,root,755)
%doc %{_datadir}/%{sname}/README.md
%license %{_datadir}/%{sname}/COPYING
%attr (755,root,root) %{_bindir}/%{sname}
%dir %{_datadir}/%{sname}/
%{_datadir}/%{sname}/mapconfig.xml
%{_datadir}/%{sname}/mapconfig_for_bicycles.xml
%{_datadir}/%{sname}/mapconfig_for_cars.xml
%{_datadir}/%{sname}/mapconfig_for_pedestrian.xml

%changelog
* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 3.0.1-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Thu Dec 24 2026 Devrim Gunduz <devrim@gunduz.org> - 3.0.1-1PGDG
- Update to 3.0.1 per changes described at:
  https://github.com/pgRouting/osm2pgrouting/releases/tag/v3.0.1
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/971
- Drop the libpqxx 8 patch, now upstream.
- Build with C++17 on SLES 16, to fix the build against libpqxx 6.4.

* Fri Nov 13 2026 Devrim Gunduz <devrim@gunduz.org> - 3.0.0-4PGDG
- Build with gcc-toolset-15 on RHEL 9 and with gcc14 on AL2023, as
  libpqxx 8 needs C++20 <format>, which GCC 11 lacks.
- Call %%set_build_flags before cmake, so that RHEL 9 builds get the
  distro compiler flags and debug info as well.

* Sat Sep 12 2026 Devrim Gunduz <devrim@gunduz.org> - 3.0.0-3PGDG
- Fix the %%cmake3 macro reference left over from the previous CMake 4
  fix.
- Revert %%build/%%install to plain make/make install.
- Add a patch to fix builds against libpqxx 8.

* Thu Mar 19 2026 Devrim Gündüz <devrim@gunduz.org> - 3.0.0-2PGDG
- Fix builds against CMake 4

* Sun Nov 2 2025 Devrim Gündüz <devrim@gunduz.org> - 3.0.0-1PGDG
- Update to 3.0.0 per changes described at:
  https://github.com/pgRouting/osm2pgrouting/releases/tag/v3.0.0
- Add SLES-16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 2.3.8-6PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Sun Feb 18 2024 Devrim Gündüz <devrim@gunduz.org> - 2.3.8-5PGDG
- Add SLES-15 support, remove RHEL 7 support.

* Fri Jul 28 2023 Devrim Gündüz <devrim@gunduz.org> - 2.3.8-4PGDG
- Rebuild against new libpqxx

* Wed Jul 26 2023 Devrim Gündüz <devrim@gunduz.org> - 2.3.8-3PGDG
- Depend on common libpq5, not a particular PostgreSQL version.
- Add PGDG branding

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 2.3.8-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Thu Jun 3 2021 Devrim Gündüz <devrim@gunduz.org> 2.3.8-1
- Update to 2.3.8
- Spec file cleanup

* Thu Sep 26 2019 Devrim Gündüz <devrim@gunduz.org> - 2.3.6-1.1
- Rebuild for PostgreSQL 12

* Fri Sep 6 2019 Devrim Gündüz <devrim@gunduz.org> 2.3.6-1
- Update to 2.3.6

* Mon Oct 15 2018 Devrim Gündüz <devrim@gunduz.org> - 2.3.5-1.1
- Rebuild against PostgreSQL 11.0

* Sun Jul 1 2018 Devrim Gündüz <devrim@gunduz.org> 2.3.5-1
- Update to 2.3.5

* Wed Dec 20 2017 Devrim Gündüz <devrim@gunduz.org> 2.3.3-1
- Update to 2.3.3

* Sat Oct 14 2017 Devrim Gündüz <devrim@gunduz.org> 2.3.0-1
- Initial packaging for PostgreSQL RPM repository.

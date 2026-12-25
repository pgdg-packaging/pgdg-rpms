%global debug_package %{nil}
%global _vpath_builddir .
%global sname osm2pgsql

%pgdg_set_gis_variables

# Override PROJ:
%if 0%{?rhel} == 8
%global	projmajorversion %proj96majorversion
%global	projfullversion %proj96fullversion
%global	projinstdir %proj96instdir
%else
%global	projmajorversion %proj98majorversion
%global	projfullversion %proj98fullversion
%global	projinstdir %proj98instdir
%endif

Summary:	Import map data from OpenStreetMap to a PostgreSQL database
Name:		%{sname}
Version:	2.3.1
Release:	5PGDG%{?dist}
License:	GPLv2
Source0:	https://github.com/%{sname}-dev/%{sname}/archive/refs/tags/%{version}.tar.gz
URL:		https://github.com/%{sname}-dev/%{sname}

BuildRequires:	make gcc-c++ cmake libtool libpq5-devel
BuildRequires:	libxml2-devel proj%{projmajorversion}-devel >= %{projfullversion}
BuildRequires:	python3-psycopg2 python3-devel
BuildRequires:	zlib-devel

# These packages are have been deprecated as of RHEL 8.7,
# so enable these features on Fedora only:
# https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/html/8.7_release_notes/deprecated_functionality#deprecated-packages
%if 0%{?fedora} >= 43
BuildRequires:	protozero-devel libosmium-devel
%endif

%if 0%{?suse_version} >= 1600
BuildRequires:	libboost_headers1_86_0-devel libbz2-devel
BuildRequires:	Catch2-2-devel clang-tools
BuildRequires:	libexpat-devel nlohmann_json-devel
BuildRequires:	lua54-devel
%endif

%if 0%{?fedora} >= 43
BuildRequires:	boost-devel bzip2-devel catch2-devel
BuildRequires:	clang-tools-extra expat-devel json-devel lua-devel
%endif
# RHEL: nlohmann_json from our package instead of the EPEL json package.
# Catch2 (EPEL) is only needed for the tests, which are not built:
%if 0%{?rhel} >= 8
BuildRequires:	boost-devel bzip2-devel
BuildRequires:	clang-tools-extra expat-devel lua-devel nlohmann_json-devel
%endif

# osm2pgsql-gen is built when OpenCV and Potrace are found. Not on Fedora: its
# OpenCV links the GDAL of Fedora, which needs the libpq of Fedora (versioned
# RHPG_* symbols), not libpq5, so osm2pgsql-gen would not link, or would link
# only when a PGDG GDAL with the same soname happens to be installed:
%if 0%{?rhel} >= 10
# OpenCV from our pgdg-opencv package, found through the rpath:
%global __requires_exclude ^libopencv_.*\\.so
BuildRequires:	pgdg-srpm-macros >= 2.1.0 pgdg-opencv-devel potrace-devel
Requires:	pgdg-opencv%{?_isa}
%endif

Requires:	libpq5

%description
osm2pgsql is a tool for loading OpenStreetMap data into a PostgreSQL /
PostGIS database suitable for applications like rendering into a map,
geocoding with Nominatim, or general analysis.

%prep
%setup -q -n %{sname}-%{version}

%build
# CMAKE_INSTALL_RPATH: find our PROJ through an RPATH, instead of relying
# on its ld.so.conf.d file.
%{__install} -d build
pushd build
cmake .. \
	-DCMAKE_INSTALL_PREFIX=%{_prefix} \
	-DCMAKE_BUILD_TYPE=Release \
	-DPROJ_LIBRARY=%{projinstdir}/lib64/libproj.so \
	-DPROJ6_INCLUDE_DIR=%{projinstdir}/include \
%if 0%{?rhel} >= 10
	-DCMAKE_INSTALL_RPATH="%{projinstdir}/lib64;%{pgdg_opencvinstdir}/lib64" \
	-DOpenCV_DIR=%{pgdg_opencvinstdir}/lib64/cmake/opencv4 \
%else
	-DCMAKE_INSTALL_RPATH=%{projinstdir}/lib64 \
%endif
%if 0%{?fedora}
	-DCMAKE_DISABLE_FIND_PACKAGE_OpenCV=ON \
%endif
	-DEXTERNAL_FMT=OFF \
%if 0%{?fedora} >= 40
	-DEXTERNAL_LIBOSMIUM=ON \
	-DEXTERNAL_PROTOZERO=ON \
%else
	-DEXTERNAL_LIBOSMIUM=OFF \
	-DEXTERNAL_PROTOZERO=OFF \
%endif
%if "%{_lib}" == "lib64"
	-DLIB_SUFFIX=64
%endif

%cmake_build
popd

%install
%{__rm} -rf %{buildroot}
%if 0%{?fedora} >= 43 || 0%{?rhel} >= 9
pushd build
%cmake_install
popd
%else
%cmake_install
%endif

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files
%defattr(755,root,root,755)
%{_bindir}/%{sname}
%{_bindir}/%{sname}-expire
%if 0%{?rhel} >= 10
%{_bindir}/%{sname}-gen
%endif
%{_bindir}/%{sname}-replication
%{_mandir}/man1/%{sname}*
%{_datadir}/%{sname}/*.style

%changelog
* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.3.1-5PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Wed Oct 21 2026 Devrim Gunduz <devrim@gunduz.org> - 2.3.1-4PGDG
- RHEL: build against our nlohmann_json package instead of the EPEL json
  package, and do not BuildRequire Catch2, which is only used by the tests.
- RHEL 10: build osm2pgsql-gen against our pgdg-opencv package instead of
  the EPEL opencv. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Mon Oct 12 2026 Devrim Gündüz <devrim@gunduz.org> - 2.3.1-3PGDG
- Link the binaries with an RPATH to PROJ, instead of relying on the
  ld.so.conf.d file of PROJ. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/359
- Do not build osm2pgsql-gen on Fedora: the OpenCV of Fedora links the
  GDAL of Fedora, which needs the libpq of Fedora instead of libpq5, so
  osm2pgsql-gen did not link in a clean build root.
- Remove SLES 15 support: osm2pgsql 2.3.1 needs the CMake package
  configuration files of Boost, which are only shipped with Boost 1.70
  and later, and SLES 15 only has Boost 1.66.

* Sun Sep 20 2026 Devrim Gündüz <devrim@gunduz.org> - 2.3.1-2PGDG
- Install osm2pgsql-gen on RHEL 10 and Fedora.

* Tue Jul 7 2026 Devrim Gündüz <devrim@gunduz.org> - 2.3.1-1PGDG
- Update to 2.3.1 per changes described at:
  https://github.com/osm2pgsql-dev/osm2pgsql/releases/tag/2.3.1

* Thu Jun 11 2026 Devrim Gündüz <devrim@gunduz.org> - 2.3.0-1PGDG
- Update to 2.3.0 per changes described at:
  https://github.com/osm2pgsql-dev/osm2pgsql/releases/tag/2.3.0

* Thu Apr 16 2026 Devrim Gündüz <devrim@gunduz.org> - 2.2.0-4PGDG
- Rebuild against PROJ 9.8 on all platforms except RHEL 8.

* Mon Mar 23 2026 Devrim Gündüz <devrim@gunduz.org> - 2.2.0-3PGDG
- Fix builds against CMake 4. Also fix SLES builds.

* Tue Oct 7 2025 Devrim Gündüz <devrim@gunduz.org> - 2.2.0-2PGDG
- Rebuild against PROJ 9.7 on all platforms except RHEL 8.
- Add SLES 16 support

* Wed Sep 17 2025 Devrim Gündüz <devrim@gunduz.org> - 2.2.0-1PGDG
- Update to 2.2.0 per changes described at:
  https://github.com/osm2pgsql-dev/osm2pgsql/releases/tag/2.2.0

* Wed Apr 16 2025 Devrim Gündüz <devrim@gunduz.org> - 2.1.1-2PGDG
- Rebuild against PROJ 9.6

* Mon Apr 14 2025 Devrim Gündüz <devrim@gunduz.org> - 2.1.1-1PGDG
- Update to 2.1.1 per changes described at:
  https://github.com/osm2pgsql-dev/osm2pgsql/releases/tag/2.1.1
- Enable osmium and generalizations support only on Fedora because
  of lack of dependent packages.

* Tue Apr 8 2025 Devrim Gündüz <devrim@gunduz.org> - 2.1.0-1PGDG
- Update to 2.1.0 per changes described at:
  https://github.com/osm2pgsql-dev/osm2pgsql/releases/tag/2.1.0
- Remove generalization support (osm2pgsql-gen binary). It is causing
  some dependency problems.

* Mon Dec 2 2024 Devrim Gündüz <devrim@gunduz.org> - 2.0.1-1PGDG
- Update to 2.0.1 per changes described at:
  https://github.com/osm2pgsql-dev/osm2pgsql/releases/tag/2.0.1

* Thu Sep 19 2024 Devrim Gündüz <devrim@gunduz.org> - 2.0.0-1PGDG
- Update to 2.0.0 per changes described at:
  https://github.com/osm2pgsql-dev/osm2pgsql/releases/tag/2.0.0
- Do not use external FMT library, per:
  https://github.com/osm2pgsql-dev/osm2pgsql/issues/2256
- Build and install osm2pgsql-gen binary.

* Sun Feb 18 2024 Devrim Gündüz <devrim@gunduz.org> - 1.11.0-1PGDG
- Update to 1.11.0
- Build against Proj 9.3.1
- Add SLES 15 support

* Mon Dec 4 2023 Devrim Gündüz <devrim@gunduz.org> - 1.10.0-1PGDG
- Update to 1.10.0

* Mon Sep 25 2023 Devrim Gündüz <devrim@gunduz.org> - 1.9.2-1PGDG
- Initial RPM packaging for the PostgreSQL RPM Repository

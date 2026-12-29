%pgdg_set_gis_variables

# Override GeOS version:
%global geosfullversion %geos315fullversion
%global geosmajorversion %geos315majorversion
%global geosinstdir %geos315instdir

Name:		librttopo
Version:	1.1.0
Release:	46PGDG%{?dist}
Summary:	Create and manage SQL/MM topologies
License:	GPLv2+
URL:		https://git.osgeo.org/gitea/rttopo/%{name}
Source0:	https://git.osgeo.org/gitea/rttopo/%{name}/archive/%{name}-%{version}.tar.gz

BuildRequires:	autoconf automake gcc libtool make
BuildRequires:	pgdg-srpm-macros >= 1.0.24
BuildRequires:	geos%{geosmajorversion}-devel >= %{geosfullversion}
Requires:	geos%{geosmajorversion} >= %{geosfullversion}

%if 0%{?suse_version} >= 1500
# SUSE ships the same library in librttopo1. Replace that package:
Provides:	librttopo1 = %{version}-%{release}
Obsoletes:	librttopo1 < %{version}-%{release}
%endif

%description
The RT Topology Library exposes an API to create and manage standard
(ISO 13249 aka SQL/MM) topologies using user-provided data stores.

%package	devel
Summary:	Development files for %{name}
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description	devel
The %{name}-devel package contains libraries and header files for
developing applications that use %{name}.

%prep
%autosetup -p1 -n %{name}

%build
CFLAGS="$CFLAGS -I%{geosinstdir}/include -g -fPIE"; export CFLAGS
autoreconf -ifv
export PATH=%{geosinstdir}/bin:$PATH
LDFLAGS="${LDFLAGS:-%{?build_ldflags}} -Wl,-rpath,%{geosinstdir}/lib64" ; export LDFLAGS
%configure --disable-static
%make_build

%install
%make_install
find %{buildroot} -name '*.la' -exec rm -f {} ';'

%files
%license COPYING
%doc CREDITS NEWS.md README.md TODO
%{_libdir}/%{name}.so.*

%files devel
%{_includedir}/%{name}.h
%{_includedir}/%{name}_geom.h
%{_libdir}/%{name}.so
%{_libdir}/pkgconfig/rttopo.pc

%changelog
* Tue Dec 29 2026 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-46PGDG
- SLES: Obsolete and provide librttopo1, as SUSE ships the same library in
  that package, so the two packages conflicted.
- Move the unversioned librttopo.so to the devel subpackage. It conflicted
  with librttopo-devel of SUSE, and is only needed for development.

* Mon Oct 12 2026 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-45PGDG
- Rebuild against GEOS 3.15. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/359

* Mon Oct 5 2026 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-44PGDG
- Embed the GeOS library path as an rpath, so that librttopo uses GeOS
  3.14 also when other GeOS versions are installed: it was
  passed in SHLIB_LINK, which configure ignores.
- Require the GeOS package that we build against.

* Thu May 7 2026 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-43PGDG
- Rebuild against GeOS 3.14

* Tue Dec 17 2024 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-42PGDG
- Beat EPEL package per report from Sagar Yedida.

* Sun Sep 22 2024 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-4PGDG
- Rebuild against GeOS 3.13

* Thu Jan 18 2024 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-3PGDG
- Rebuild against GeOS 3.12.x
- Add PGDG branding

* Wed Jul 13 2022 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-2
- Build with GeOS 3.11.x

* Mon Feb 15 2021 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-1
- Initial packaging for PostgreSQL RPM repository to satisfy
  libspatialite50 packaging, per Fedora spec file written by
  Sandro Mani (ours is a bit different then that spec file).

%global gdalmajorversion 3.8

%if 0%{?rhel} == 8
# gdal-3.8 cmake build does not work in source directory
%undefine __cmake_in_source_build
%endif

%global sname gdal

%if 0%{?fedora} == 40
%{!?gdaljava:%global gdaljava 0}
%else
%{!?gdaljava:%global gdaljava 1}
%endif

%pgdg_set_gis_variables

%if 0%{?fedora} >= 37
%{expand: %%global pyver %(echo `%{__python3} -c "import sys; sys.stdout.write(sys.version[:4])"`)}
%else
%{expand: %%global pyver %(echo `%{__python3} -c "import sys; sys.stdout.write(sys.version[:3])"`)}
%endif

%if 0%{?rhel} == 8
%global pyver 3.12
%endif

%global bashcompletiondir %(pkg-config --variable=compatdir bash-completion)

%global geosfullversion %geos315fullversion
%global geosmajorversion %geos315majorversion
%global geosinstdir %geos315instdir
%global	projmajorversion %proj96majorversion
%global	projfullversion %proj96fullversion
%global	projinstdir %proj96instdir

%global gdalinstdir /usr/%{name}
%global gdalsomajorversion	34
%global libspatialitemajorversion	50

%global sqlitepname	sqlite
%global sqlitelibdir	%{_libdir}

# RHEL: GDAL uses its bundled g2lib; g2clib is only in EPEL there:
%if 0%{?fedora} >= 37 || ( 0%{?suse_version} && 0%{?suse_version} <= 1499 )
%global g2clib_enabled 1
%else
%global g2clib_enabled 0
%endif

# Enable/disable generating refmans
# texlive currently broken deps and FTBFS in rawhide
%global build_refman 0
# https://bugzilla.redhat.com/show_bug.cgi?id=1490492
%global mysql --with-mysql
# https://bugzilla.redhat.com/show_bug.cgi?id=1490492

%global poppler --with-poppler
%global spatialite "--with-spatialite=%{libspatialiteinstdir}"

Name:		%{sname}38
Version:	%{gdalmajorversion}.5
Release:	17PGDG%{?dist}
Summary:	GIS file format library
License:	MIT
URL:		https://www.gdal.org
# Source0: https://download.osgeo.org/gdal/%%{version}/gdal-%%{version}.tar.xz
# See PROVENANCE.TXT-fedora and the cleaner script for details!

Source0:	https://download.postgresql.org/pub/repos/yum/sources/gdal/%{gdalmajorversion}/gdal-%{version}-fedora.tar.xz
Source4:	PROVENANCE.TXT-fedora

# Cleaner script for the tarball
Source5:	%{sname}-cleaner.sh

Source6:	%{name}-pgdg-libs.conf

# lz4 and bash-completion dependencies
%if 0%{?suse_version} >= 1315 && 0%{?suse_version} <= 1499
BuildRequires:	liblz4-devel bash-completion-devel
Requires:	liblz4-1
%endif
%if 0%{?rhel} || 0%{?fedora}
BuildRequires:	lz4-devel bash-completion
Requires:	lz4
%endif

BuildRequires:	cmake gcc-c++ pgdg-srpm-macros >= 1.0.37

BuildRequires:	ant
# RHEL: our pgdg-* packages under /usr/pgdg-*, instead of the EPEL ones:
%if 0%{?rhel}
BuildRequires:	pgdg-armadillo-devel pgdg-cfitsio-devel >= 4.8.0 pgdg-freexl-devel
BuildRequires:	pgdg-hdf-devel pgdg-hdf5-devel pgdg-libdeflate-devel
BuildRequires:	pgdg-libgta-devel pgdg-libkml-devel pgdg-netcdf-devel
BuildRequires:	pgdg-xerces-c-devel
%ifnarch ppc64le
BuildRequires:	pgdg-libarrow-devel
%endif
%else
BuildRequires:	armadillo-devel
BuildRequires:	cfitsio-devel
%endif
BuildRequires:	chrpath
BuildRequires:	curl-devel
BuildRequires:	doxygen
BuildRequires:	fontconfig-devel
%if ! 0%{?rhel}
BuildRequires:	freexl-devel
%endif
%if 0%{?g2clib_enabled}
BuildRequires:	g2clib-devel
%endif
BuildRequires:	geos%{geosmajorversion}-devel >= 3.9.0
BuildRequires:	ghostscript
BuildRequires:	jpackage-utils
%if 0%{?fedora} >= 38 || 0%{?rhel} >= 9 || 0%{?suse_version} >= 1499
BuildRequires:	libarchive-devel >= 3.5.0
%endif
%if ! 0%{?rhel}
%ifnarch ppc64le
%if 0%{?fedora}
BuildRequires:	libarrow-devel
%endif
BuildRequires:	libdeflate-devel
%endif
%endif
# For 'mvn_artifact' and 'mvn_install'
BuildRequires:	libgeotiff%{libgeotiffmajorversion}-devel
BuildRequires:	libjpeg-devel
BuildRequires:	libpng-devel
%if 0%{?fedora}
BuildRequires:	libkml-devel
%endif
BuildRequires:	libspatialite%{libspatialitemajorversion}-devel >= 5.1.0-16

BuildRequires:	libtiff-devel
BuildRequires:	libwebp-devel
BuildRequires:	libtool
BuildRequires:	giflib-devel
%if ! 0%{?rhel}
BuildRequires:	netcdf-devel
%endif
%if 0%{?rhel}
BuildRequires:	mariadb-devel
%endif
%if 0%{?fedora}
BuildRequires:	mariadb-connector-c-devel
%endif
BuildRequires:	libpq5-devel
BuildRequires:	pcre2-devel
BuildRequires:	openjpeg2-devel
BuildRequires:	perl(ExtUtils::MakeMaker)
BuildRequires:	%{_bindir}/pkg-config
%if 0%{?suse_version} >= 1500
BuildRequires:	libpoppler-devel
%else
BuildRequires:	poppler-devel
%endif
BuildRequires:	proj%{projmajorversion}-devel >= 7.1.0

BuildRequires:	sqlite-devel
BuildRequires:	swig
%if %{build_refman}
BuildRequires:	texlive-collection-fontsrecommended
%if 0%{?fedora}
BuildRequires:	texlive-collection-langcyrillic
BuildRequires:	texlive-collection-langportuguese
BuildRequires:	texlive-newunicodechar
%endif
BuildRequires:	texlive-epstopdf
BuildRequires:	tex(multirow.sty)
BuildRequires:	tex(sectsty.sty)
BuildRequires:	tex(tocloft.sty)
BuildRequires:	tex(xtab.sty)
%endif
BuildRequires:	unixODBC-devel

%if 0%{?suse_version}
%if 0%{?suse_version} <= 1315
BuildRequires:	java-1_8_0-openjdk-devel
%else
BuildRequires:	java-11-openjdk-devel
%endif
%endif

%if 0%{?suse_version} >= 1315
BuildRequires:	hdf hdf-devel hdf-devel-static
BuildRequires:	hdf5 hdf5-devel hdf5-devel-static
BuildRequires:	libexpat-devel libjson-c-devel
BuildRequires:	libjasper-devel
BuildRequires:	libxerces-c-devel
BuildRequires:	python3-numpy-devel
%else
%if ! 0%{?rhel}
BuildRequires:	g2clib-static
BuildRequires:	hdf-devel hdf-static hdf5-devel
%endif
BuildRequires:	expat-devel
BuildRequires:	jasper-devel
BuildRequires:	java-devel >= 1:1.6.0
BuildRequires:	json-c-devel
%if ! 0%{?rhel}
BuildRequires:	libgta-devel
BuildRequires:	librx-devel
%endif
BuildRequires:	perl-devel
BuildRequires:	perl-generators
%if ! 0%{?rhel}
BuildRequires:	xerces-c-devel
%endif
%endif
BuildRequires:	xz-devel
BuildRequires:	zlib-devel
BuildRequires:	libtirpc-devel
%if 0%{?fedora} >= 39 || 0%{?rhel} >= 9 || 0%{?suse_version} <= 1499
BuildRequires:	python3-devel
%endif
%if 0%{?rhel} == 8
BuildRequires:	python3.12-devel python3.12-numpy python3.12-setuptools
%else
BuildRequires:	python3-numpy
BuildRequires:	python3-setuptools
%endif

BuildRequires:	qhull-devel

# Run time dependencies
%if 0%{?rhel}
Requires:	pgdg-gpsbabel
%else
Requires:	gpsbabel
%endif
%if 0%{?fedora} >= 38 || 0%{?rhel} >= 9
Requires:	libarchive >= 3.5.0
%endif
%if 0%{?suse_version} >= 1499
Requires: libarchive13 >= 3.5.0
%endif
Requires:	%{name}-libs%{?_isa} = %{version}-%{release}


%description
Geospatial Data Abstraction Library (GDAL/OGR) is a cross platform
C++ translator library for raster and vector geospatial data formats.
As a library, it presents a single abstract data model to the calling
application for all supported formats. It also comes with a variety of
useful commandline utilities for data translation and processing.

It provides the primary data access engine for many applications.
GDAL/OGR is the most widely used geospatial data access library.


%package devel
Summary:	Development files for the GDAL file format library
Requires:	%{name}-libs%{?_isa} = %{version}-%{release}

%description devel
This package contains development files for GDAL.


%package libs
Summary:	GDAL file format library
# See frmts/grib/degrib/README.TXT
Provides:	bundled(g2lib) = 1.6.0
Provides:	bundled(degrib) = 2.14
Requires:	geos%{geosmajorversion} >= %{geosfullversion}
%if 0%{?rhel}
# These are found through the rpath, so require them by name (their sonames
# are filtered out below):
Requires:	pgdg-armadillo%{?_isa} pgdg-cfitsio%{?_isa} >= 4.8.0 pgdg-freexl%{?_isa}
Requires:	pgdg-hdf%{?_isa} pgdg-hdf5%{?_isa} pgdg-libdeflate%{?_isa}
Requires:	pgdg-libgta%{?_isa} pgdg-libkml%{?_isa} pgdg-netcdf%{?_isa}
Requires:	pgdg-xerces-c%{?_isa}
Requires:	pgdg-gpsbabel
%ifnarch ppc64le
Requires:	pgdg-libarrow%{?_isa}
%endif
%else
Requires:	netcdf gpsbabel
%endif
Requires:	libgeotiff%{libgeotiffmajorversion}-devel
Requires:	libspatialite%{libspatialitemajorversion}-devel >= 5.1.0-16
# Require the libpq that we build against: libpq.so.5 is also provided
# by other packages (e.g. babelfish_postgresqlNN-libs), from directories
# that are not in the linker path.
Requires:	libpq5

%if 0%{?suse_version}
%if 0%{?suse_version} <= 1499
Requires:	libarmadillo10
%endif
%endif
%if 0%{?fedora} >= 37
Requires:	armadillo
%endif

%description libs
This package contains the GDAL file format library.

%if %gdaljava
# No complete java yet in EL8
%package java
Summary:	Java modules for the GDAL file format library
Requires:	jpackage-utils
Requires:	%{name}-libs%{?_isa} = %{version}-%{release}

%description java
The GDAL Java modules provide support to handle multiple GIS file formats.


%package javadoc
Summary:	Javadocs for %{name}
Requires:	jpackage-utils
BuildArch:	noarch

%description javadoc
This package contains the API documentation for %{name}.
%endif

%package python3
%{?py_provide:%py_provide python3-gdal}
Summary:	Python modules for the GDAL file format library
%if 0%{?rhel} == 8
Requires:	python3.12-numpy
%else
Requires:	python3-numpy
%endif
Requires:	%{name}-libs%{?_isa} = %{version}-%{release}

%description python3
The GDAL Python 3 modules provide support to handle multiple GIS file formats.


%package python-tools
Summary:	Python tools for the GDAL file format library
Requires:	gdal38-python3

%description python-tools
The GDAL Python package provides number of tools for programming and
manipulating GDAL file format library

# We don't want to provide private Python extension libs
%global __provides_exclude_from ^(%{python2_sitearch}|%{python3_sitearch})/.*\.so$
%global __provides_exclude_from ^%{python3_sitearch}/.*\.so$

# RHEL: do not require the sonames of the pgdg-* libraries, which are not
# provided (they are found through the rpath); see the Requires above:
%if 0%{?rhel}
%global __requires_exclude ^lib(armadillo|arrow[a-z_]*|parquet|cfitsio|freexl|hdf|mfhdf|hdf5[a-z_]*|sz|aec|deflate|gta|kml[a-z]*|minizip|netcdf|uriparser|xerces-c[-0-9.]*|blosc|arpack|superlu)\\.so
%endif

%prep
%setup -q -n %{sname}-%{version}-fedora

# Delete bundled libraries
rm -rf frmts/png/libpng
rm -rf frmts/gif/giflib
rm -rf frmts/jpeg/libjpeg
rm -rf frmts/jpeg/libjpeg12
rm -rf frmts/gtiff/libtiff
rm -rf mrf/LERCV1

# Copy in PROVENANCE.TXT-fedora
cp -a %{SOURCE4} .


%build
%ifarch sparcv9 sparc64 s390 s390x
export CFLAGS="$RPM_OPT_FLAGS -fPIC"
%else
export CFLAGS="$RPM_OPT_FLAGS -fpic"
%endif
export CXXFLAGS="$CFLAGS -I%{projinstdir}/include -I%{libgeotiffinstdir}/include -I%{geosinstdir}/include -I%{libspatialiteinstdir}/include -I%{_includedir}/tirpc"
export CPPFLAGS="$CPPFLAGS -I%{projinstdir}/include -I%{libgeotiffinstdir}/include -I%{geosinstdir}/include -I%{libspatialiteinstdir}/include -I%{_includedir}/tirpc"
LDFLAGS="$LDFLAGS -L%{projinstdir}/lib64 -L%{libgeotiffinstdir}/lib -L%{geosinstdir}/lib64 -L%{libspatialiteinstdir}/lib -L%{sqlitelibdir} -Wl,-rpath,%{projinstdir}/lib64:%{libgeotiffinstdir}/lib:%{geosinstdir}/lib64:%{libspatialiteinstdir}/lib"; export LDFLAGS
# RHEL: our pgdg-* packages, instead of the EPEL ones:
%if 0%{?rhel}
# netCDF 4.9.3 and later do not define _FillValue anymore (NC_FillValue is
# the same attribute name), which GDAL 3.8 still uses:
export CXXFLAGS="$CXXFLAGS -D_FillValue=NC_FillValue"
export CFLAGS="$CFLAGS -D_FillValue=NC_FillValue"
for p in armadillo arpack arrow blosc cfitsio freexl hdf hdf5 libaec libdeflate libgta libkml minizip-ng netcdf superlu uriparser xerces-c; do
	PGDGPREFIXES="${PGDGPREFIXES};/usr/pgdg-$p"
	PKG_CONFIG_PATH="${PKG_CONFIG_PATH:+$PKG_CONFIG_PATH:}/usr/pgdg-$p/lib64/pkgconfig"
	LDFLAGS="$LDFLAGS -Wl,-rpath,/usr/pgdg-$p/lib64"
done
export PKG_CONFIG_PATH LDFLAGS
# GDAL 3.8 looks for the HDF4 library as "df" first, in all directories. That
# finds EPEL's libdf.so in /usr/lib64 if hdf-devel is installed, and pgdg-hdf
# ships libhdf.so:
HDF4FLAGS="-DHDF4_df_LIBRARY_RELEASE=/usr/pgdg-hdf/lib64/libhdf.so -DHDF4_mfhdf_LIBRARY_RELEASE=/usr/pgdg-hdf/lib64/libmfhdf.so"
%endif

%if 0%{?rhel} == 8
export PYTHON=/usr/bin/python3.12
%endif

%if 0%{?suse_version}
%if 0%{?suse_version} >= 1315
 %{__install} -d build
 pushd build
 cmake .. -DCMAKE_INSTALL_PREFIX:PATH=%{gdalinstdir} \
%endif
%else
 %cmake3 -DCMAKE_INSTALL_PREFIX:PATH=%{gdalinstdir} \
%endif
 -DCMAKE_INSTALL_INCLUDEDIR=include \
 -DCMAKE_INSTALL_LIBDIR=lib \
 -DBUILD_PYTHON_BINDINGS=ON \
 -DPython_ROOT=/usr \
 -DPython_LOOKUP_VERSION=%{pyver} \
 -DSPATIALITE_INCLUDE_DIR=%{libspatialiteinstdir}/include \
 -DSPATIALITE_LIBRARY=%{libspatialiteinstdir}/lib/libspatialite.so \
 -DGDAL_JAVA_INSTALL_DIR=%{_jnidir}/%{name} \
 -DCMAKE_PREFIX_PATH="%{geosinstdir};%{libgeotiffinstdir}${PGDGPREFIXES}" \
 ${HDF4FLAGS} \
 -DGDAL_USE_JPEG12_INTERNAL=OFF \
%ifarch ppc64le
 -DGDAL_USE_ARROW=OFF \
 -DGDAL_USE_PARQUET=OFF \
%endif
%if 0%{?rhel} == 8
 -DGDAL_USE_ARCHIVE=OFF \
 -DGDAL_USE_OGDI=OFF \
%endif
%if %gdaljava
 -DBUILD_JAVA_BINDINGS=ON \
%else
 -DBUILD_JAVA_BINDINGS=OFF \
%endif
 -DSWIG_REGENERATE_PYTHON=OFF

%cmake_build

%install
%cmake_install

# List of manpages for python scripts
for file in %{buildroot}%{gdalinstdir}/bin/*.py; do
  if [ -f %{buildroot}%{gdalinstdir}/share/man/man1/`basename ${file/.py/.1*}` ]; then
    echo "%{gdalinstdir}/share/man/man1/`basename ${file/.py/.1*}`" >> gdal_python_manpages.txt
    echo "%exclude %{gdalinstdir}/share/man/man1/`basename ${file/.py/.1*}`" >> gdal_python_manpages_excludes.txt
  fi
done

%{__mkdir} -p %{buildroot}/%{python3_sitearch}/
%{__mv} %{buildroot}/%{gdalinstdir}/lib64/python%{pyver}/site-packages/GDAL-%{version}-py*.egg-info/ %{buildroot}/%{python3_sitearch}/GDAL-%{version}-py*.egg-info/
%{__mv} %{buildroot}/%{gdalinstdir}/lib64/python%{pyver}/site-packages/osgeo %{buildroot}/%{python3_sitearch}/osgeo/
%{__mv} %{buildroot}/%{gdalinstdir}/lib64/python%{pyver}/site-packages/osgeo_utils %{buildroot}/%{python3_sitearch}/osgeo_utils

# Install linker config file:
%{__mkdir} -p %{buildroot}%{_sysconfdir}/ld.so.conf.d/
%{__install} %{SOURCE6} %{buildroot}%{_sysconfdir}/ld.so.conf.d/


%files -f gdal_python_manpages_excludes.txt
%{gdalinstdir}/bin/gdal_contour
%{gdalinstdir}/bin/gdal_create
%{gdalinstdir}/bin/gdal_grid
%{gdalinstdir}/bin/gdal_rasterize
%{gdalinstdir}/bin/gdal_translate
%{gdalinstdir}/bin/gdal_viewshed
%{gdalinstdir}/bin/gdaladdo
%{gdalinstdir}/bin/gdalbuildvrt
%{gdalinstdir}/bin/gdaldem
%{gdalinstdir}/bin/gdalenhance
%{gdalinstdir}/bin/gdalinfo
%{gdalinstdir}/bin/gdallocationinfo
%{gdalinstdir}/bin/gdalmanage
%{gdalinstdir}/bin/gdalmdiminfo
%{gdalinstdir}/bin/gdalmdimtranslate
%{gdalinstdir}/bin/gdalsrsinfo
%{gdalinstdir}/bin/gdaltindex
%{gdalinstdir}/bin/gdaltransform
%{gdalinstdir}/bin/gdalwarp
%{gdalinstdir}/bin/gnmanalyse
%{gdalinstdir}/bin/gnmmanage
%{gdalinstdir}/bin/nearblack
%{gdalinstdir}/bin/sozip
%{gdalinstdir}/bin/ogr_layer_algebra.py
%{gdalinstdir}/bin/ogr2ogr
%{gdalinstdir}/bin/ogrinfo
%{gdalinstdir}/bin/ogrlineref
%{gdalinstdir}/bin/ogrtindex
%{gdalinstdir}/share/bash-completion/completions/*
%exclude %{gdalinstdir}/share/bash-completion/completions/*.py
%{gdalinstdir}/share/man/man1/*
%exclude %{gdalinstdir}/share/man/man1/gdal-config.1*
# Python manpages excluded in -f gdal_python_manpages_excludes.txt

%files libs
%license LICENSE.TXT
%doc NEWS.md PROVENANCE.TXT COMMITTERS PROVENANCE.TXT-fedora
%{gdalinstdir}/lib/libgdal.so.%{gdalsomajorversion}
%{gdalinstdir}/lib/libgdal.so.%{gdalsomajorversion}.*
%{gdalinstdir}/share/%{sname}/
%{gdalinstdir}/lib/gdalplugins/
%config(noreplace) %attr (644,root,root) %{_sysconfdir}/ld.so.conf.d/%{name}-pgdg-libs.conf

%files devel
%{gdalinstdir}/bin/%{sname}-config
%dir %{gdalinstdir}/include/
%{gdalinstdir}/include/*.h
%{gdalinstdir}/lib/cmake/%{sname}/GDAL*.cmake
%{gdalinstdir}/lib/*.so
%{gdalinstdir}/lib/pkgconfig/%{sname}.pc

%files python3
%doc swig/python/README.rst
%{python3_sitearch}/GDAL-%{version}-py*.egg-info/
%{python3_sitearch}/osgeo/
%{python3_sitearch}/osgeo_utils/

%files python-tools -f gdal_python_manpages.txt
%{gdalinstdir}/bin/gdal_calc.py
%{gdalinstdir}/bin/gdal_edit.py
%{gdalinstdir}/bin/gdal_fillnodata.py
%{gdalinstdir}/bin/gdal_footprint
%{gdalinstdir}/bin/gdal_merge.py
%{gdalinstdir}/bin/gdal_pansharpen.py
%{gdalinstdir}/bin/gdal_polygonize.py
%{gdalinstdir}/bin/gdal_proximity.py
%{gdalinstdir}/bin/gdal_retile.py
%{gdalinstdir}/bin/gdal_sieve.py
%{gdalinstdir}/bin/gdal2tiles.py
%{gdalinstdir}/bin/gdal2xyz.py
%{gdalinstdir}/bin/gdalattachpct.py
%{gdalinstdir}/bin/gdalcompare.py
%{gdalinstdir}/bin/gdalmove.py
%{gdalinstdir}/bin/ogrmerge.py
%{gdalinstdir}/bin/pct2rgb.py
%{gdalinstdir}/bin/rgb2pct.py
%{gdalinstdir}/share/bash-completion/completions/*.py

%if %gdaljava
%files java
%{_jnidir}/%{name}/gdal-%{version}-javadoc.jar
%{_jnidir}/%{name}/gdal-%{version}-sources.jar
%{_jnidir}/%{name}/gdal-%{version}.jar
%{_jnidir}/%{name}/gdal-%{version}.pom
%{gdalinstdir}/lib/jni/libgdalalljni.so

%files javadoc
%{_jnidir}/%{name}/gdal-%{version}-javadoc.jar
%endif

%changelog
* Wed Dec 16 2026 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-17PGDG
- RHEL: Rebuild against pgdg-cfitsio 4.8.0, whose library soname changed
  from 10 to 11, and require at least that version. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/925

* Wed Nov 11 2026 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-16PGDG
- Remove the unused libdap-devel BuildRequires. GDAL removed the DODS
  driver, the only user of libdap, in 3.5.0.

* Tue Nov 3 2026 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-15PGDG
- RHEL ppc64le: Do not build the Arrow and Parquet drivers. pgdg-libarrow
  is not available on ppc64le, so the build picked EPEL's libarrow from
  the build hosts, and gdal38-libs needed libarrow.so.800 there without
  requiring it. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Tue Nov 3 2026 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-14PGDG
- RHEL: Link against the HDF4 libraries of pgdg-hdf. GDAL 3.8 looks for
  the HDF4 library as "df" first, and picked EPEL's libdf.so.0 from
  /usr/lib64 where hdf-devel is installed, so gdal38-libs could not be
  installed without EPEL. Pass the library paths explicitly.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Mon Nov 2 2026 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-13PGDG
- RHEL: Build against pgdg-libkml. It was not a BuildRequires on RHEL, so
  the build picked up EPEL's libkml where the builder has libkml-devel,
  and gdal38-libs could not be installed without EPEL.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Wed Oct 21 2026 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-12PGDG
- RHEL: build against our pgdg-* packages (armadillo, cfitsio, freexl,
  hdf, hdf5, libarrow, libdeflate, libgta, netcdf, xerces-c) instead of the
  EPEL ones, and require pgdg-gpsbabel. Do not BuildRequire g2clib, libdap
  and librx there, which this build does not use. Define _FillValue for
  netCDF 4.10. Require libpq5, so that dnf does not pick another libpq.so.5
  provider, like gdal313. Do not build the OGDI driver anymore, as the
  ogdi41 package is obsolete.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/422
- Fix the ppc64le conditionals: %%{ppc64le} is not defined, so %%ifnarch
  never matched and the build needed pgdg-libarrow (which is ExcludeArch
  ppc64le) there. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/422

* Fri Oct 16 2026 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-11PGDG
- Update download URL

* Mon Oct 12 2026 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-10PGDG
- Rebuild against GEOS 3.15. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/359

* Mon Oct 5 2026 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-9PGDG
- Embed the PROJ, OGDI, GeOS, libgeotiff and SpatiaLite library paths as
  rpaths, so that GDAL uses GeOS 3.14 also when other GeOS versions are
  installed: they were passed in SHLIB_LINK, which CMake ignores.
- Require the GeOS package that we build against.
- Build against and require libspatialite50 5.1.0-16 or later, which
  uses GeOS 3.14 also when other GeOS versions are installed.
- Use the numpy and setuptools of Python 3.12 on RHEL 8, which the Python
  bindings are built for.

* Tue Aug 26 2025 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-8PGDG
- Rebuild against PROJ 9.6 and GeOS 3.14
- Use Python 3.12 on RHEL 8 to match Patroni and other packages.

* Fri Jan 24 2025 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-7PGDG
- Fix long standing python3-tools subpackage bug:
  https://redmine.postgresql.org/issues/7931

* Wed Oct 30 2024 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-6PGDG
- Rebuild against libarrow 16 on Fedora 41

* Thu Sep 26 2024 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-5PGDG
- Rebuild against PROJ 9.5 and GeOS 3.13
- Disable libarchive support properly on RHEL 8
- Fix RHEL 8 Python builds.

* Tue Apr 23 2024 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-4PGDG
- Disable JAVA bindings on Fedora 40 until the build issue is resolved.

* Wed Apr 10 2024 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-2PGDG
- Build against PROJ 9.4.0

* Mon Apr 8 2024 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-2PGDG
- Disable libarchive support RHEL 8 as GDAL now requires at least 3.5.0

* Mon Apr 8 2024 Devrim Gunduz <devrim@gunduz.org> - 3.8.5-1PGDG
- Update to 3.8.5 per changes described at
  https://github.com/OSGeo/gdal/blob/v3.8.5/NEWS.md

* Tue Feb 27 2024 Devrim Gunduz <devrim@gunduz.org> - 3.8.4-2PGDG
- Build with libarchive to enable direct reading of files within
  rar and 7z archives.

* Sun Feb 18 2024 Devrim Gunduz <devrim@gunduz.org> - 3.8.4-1PGDG
- Update to 3.8.4 per changes described at
  https://github.com/OSGeo/gdal/blob/v3.8.4/NEWS.md

* Sat Feb 17 2024 Devrim Gunduz <devrim@gunduz.org> - 3.8.3-3PGDG
- Add missing BR

* Mon Jan 29 2024 Devrim Gunduz <devrim@gunduz.org> - 3.8.3-2PGDG
- Build against Proj 9.3.X

* Mon Jan 15 2024 Devrim Gunduz <devrim@gunduz.org> - 3.8.3-1PGDG
- Update to 3.8.3

* Tue Jan 2 2024 Devrim Gunduz <devrim@gunduz.org> - 3.8.2-1PGDG
- Update to 3.8.2

* Mon Dec 4 2023 Devrim Gunduz <devrim@gunduz.org> - 3.8.1-1PGDG
- Initial 3.8.x packaging.

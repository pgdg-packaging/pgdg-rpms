%global sname hdfs_fdw

%{!?llvm:%global llvm 1}

# Propagate %%llvm into the actual build: PGXS decides whether to invoke
# clang/llvm-config based on with_llvm from the installed postgresql*-devel's
# Makefile.global, not from this spec's %%llvm. Without passing with_llvm=no
# through to make, setting %%llvm 0 here only drops the llvm BuildRequires/
# subpackage/files, while the build still tries to run clang regardless.
%if %llvm
%global with_llvm_arg %{nil}
%else
%global with_llvm_arg with_llvm=no
%endif

Summary:	PostgreSQL Foreign Data Wrapper (FDW) for the hdfs
Name:		%{sname}_%{pgmajorversion}
Version:	2.4.0
Release:	4PGDG%{?dist}
%if 0%{?pgminorversion:1}
# pgminorversion is the PostgreSQL minor release that the build servers
# build against (global/Makefile.global): require at least that one, at
# build time and at runtime.
# The other postgresqlNN-* dependencies need no version here: the PostgreSQL
# subpackages require each other's exact version-release (all of them pin
# the client package, which pins -libs), so the server, contrib etc. follow
# -devel at build time and -libs at runtime.
BuildRequires:	postgresql%{pgmajorversion}-devel >= %{pgminorversion}
Requires:	postgresql%{pgmajorversion}-libs%{?_isa} >= %{pgminorversion}
%endif
License:	BSD
Source0:	https://github.com/EnterpriseDB/%{sname}/archive/v%{version}.tar.gz
URL:		https://github.com/EnterpriseDB/%{sname}
BuildRequires:	postgresql%{pgmajorversion}-devel
BuildRequires:	libxml2-devel javapackages-tools gcc-c++
# On RHEL, any of the OpenJDK 11, 17 or 21 headless runtimes is enough: the
# JVM is loaded at run time, and no X11 libraries are needed. Per
# https://github.com/pgdg-packaging/pgdg-rpms/issues/907
%if 0%{?rhel} == 8
BuildRequires:	java-11-openjdk-devel
Requires:	(java-11-openjdk-headless or java-17-openjdk-headless or java-21-openjdk-headless)
# %%javac and %%jar use %%{java_home}, which defaults to JDK 8 on RHEL 8:
%global java_home /usr/lib/jvm/java-11-openjdk
%else
%if 0%{?rhel} == 9
BuildRequires:	java-17-openjdk-devel
Requires:	(java-11-openjdk-headless or java-17-openjdk-headless or java-21-openjdk-headless)
%else
%if 0%{?rhel} == 10
BuildRequires:	java-21-openjdk-devel
Requires:	(java-11-openjdk-headless or java-17-openjdk-headless or java-21-openjdk-headless)
%else
%if 0%{?amzn} == 2023
BuildRequires:	java-25-amazon-corretto-devel
Requires:	java-25-amazon-corretto
%else
%if 0%{?suse_version} >= 1500
BuildRequires:	java-21-openjdk-devel
Requires:	java-21-openjdk
%else
BuildRequires:	java-devel
%if 0%{?fedora}
# Fedora only ships JDK 25 and java-latest: no JDK 11/17/21 to pin.
Requires:	java-headless
%else
Requires:	java
%endif
%endif
%endif
%endif
%endif
%endif

Requires:	postgresql%{pgmajorversion}-server

%description
This PostgreSQL extension implements a Foreign Data Wrapper (FDW) for
the hdfs.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for hdfs_fdw
Requires:	%{name}%{?_isa} = %{version}-%{release}
%if 0%{?suse_version} == 1500
BuildRequires:	llvm17-devel clang17-devel
Requires:	llvm17
%endif
%if 0%{?suse_version} == 1600
BuildRequires:	llvm19-devel clang19-devel
Requires:	llvm19
%endif
%if 0%{?suse_version} >= 1610
BuildRequires:	llvm21-devel clang21-devel
Requires:	llvm21
%endif
%if 0%{?amzn}
BuildRequires:	llvm-devel >= 15.0 clang-devel >= 15.0
Requires:	llvm >= 15.0
%endif
%if ( 0%{?fedora} || 0%{?rhel} >= 8 ) && !0%{?amzn}
BuildRequires:	llvm-devel >= 19.0 clang-devel >= 19.0
Requires:	llvm >= 19.0
%endif

%description llvmjit
This package provides JIT support for hdfs_fdw
%endif

%prep
%setup -q -n %{sname}-%{version}

%build
%if 0%{?rhel} == 8
export JDK_INCLUDE="/usr/lib/jvm/java-openjdk/include/"
export JRE_LIBDIR="/usr/lib/jvm/java-openjdk/lib/amd64/server/"
export JVM_LIB="/usr/lib/jvm/java-openjdk/lib/amd64/server/"
%endif
%if ( 0%{?fedora} || 0%{?rhel} >= 9 ) && !0%{?amzn}
export JDK_INCLUDE="/usr/lib/jvm/java-openjdk/include/"
export JRE_LIBDIR="/usr/lib/jvm/java-openjdk/lib/server/"
export JVM_LIB="/usr/lib/jvm/java-openjdk/lib/server/"
%endif
# Corretto does not provide the java-openjdk alternative, and its own
# java-25-amazon-corretto link only exists while Corretto 25 is the newest
# one installed. SLES 16 has no java alternatives at all. So use the
# versioned JDK directories there.
# Only JDK_INCLUDE is used: libhive dlopen()s libjvm.so from the
# hdfs_fdw.jvmpath setting at runtime.
%if 0%{?amzn}
export JDK_INCLUDE="/usr/lib/jvm/java-25-amazon-corretto.%{_arch}/include/"
export JRE_LIBDIR="/usr/lib/jvm/java-25-amazon-corretto.%{_arch}/lib/server/"
export JVM_LIB="/usr/lib/jvm/java-25-amazon-corretto.%{_arch}/lib/server/"
%endif
%if 0%{?suse_version} >= 1500
export JDK_INCLUDE="/usr/lib64/jvm/java-21-openjdk/include/"
export JRE_LIBDIR="/usr/lib64/jvm/jre-21-openjdk/lib/server/"
export JVM_LIB="/usr/lib64/jvm/jre-21-openjdk/lib/server/"
%endif

pushd libhive
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags}
popd

USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}

pushd libhive
%{__mkdir} -p %{buildroot}%{pginstdir}/lib
USE_PGXS=1 %{__make} %{?_smp_mflags} install INSTALL_DIR=%{buildroot}/%{pginstdir}/lib
popd

pushd libhive/jdbc
	# The package runs on JDK 11 and later, so target 11 even when the build
	# JDK is newer:
	%javac --release 11 MsgBuf.java
	%javac --release 11 HiveJdbcClient.java
	%jar cf HiveJdbcClient-1.0.jar *.class
	%{__cp} HiveJdbcClient-1.0.jar %{buildroot}%{pginstdir}/lib
popd

USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} install INSTALL_DIR=%{buildroot} DESTDIR=%{buildroot}

# Install README file under PostgreSQL installation directory:
%{__install} -d %{buildroot}%{pginstdir}/doc/extension
%{__install} -m 755 README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files
%defattr(755,root,root,755)
%doc %{pginstdir}/doc/extension/README-%{sname}
%{pginstdir}/lib/libhive.so
%{pginstdir}/lib/HiveJdbcClient-1.0.jar
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}--*.sql
%{pginstdir}/share/extension/%{sname}.control
%if %llvm
  %{pginstdir}/lib/bitcode/%{sname}*.bc
  %{pginstdir}/lib/bitcode/%{sname}/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 2.4.0-4PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 2.4.0-3PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Tue Dec 15 2026 Devrim Gündüz <devrim@gunduz.org> - 2.4.0-2PGDG
- Compile the Java classes for Java 11, so that they load on every JDK
  that the package accepts.
- RHEL: Require any of java-11/17/21-openjdk-headless instead of the
  pinned full JDK, so that no X11 libraries are pulled in. Fedora:
  Require java-headless instead of java, for the same reason. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/907

* Wed Nov 25 2026 Devrim Gündüz <devrim@gunduz.org> - 2.4.0-1PGDG
- Update to 2.4.0 per changes described at:
  https://github.com/EnterpriseDB/hdfs_fdw/releases/tag/v2.4.0
  Fixes CVE-2026-62156.

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 2.3.3-8PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Tue Nov 3 2026 Devrim Gunduz <devrim@gunduz.org> - 2.3.3-7PGDG
- Fix the build on Amazon Linux 2023 and SLES 16: use the JNI headers of
  the versioned JDK directories, as Corretto does not provide the
  java-openjdk alternative, and SLES 16 has no java alternatives. Pin
  Java 21 on SUSE, like the builders have.
- Add missing gcc-c++ BuildRequires: libhive is C++.
- Use JDK 11 for %%javac and %%jar on RHEL 8, which used JDK 8 and so
  failed without it, though the package requires JDK 11.

* Mon Aug 31 2026 Devrim Gunduz <devrim@gunduz.org> - 2.3.3-6PGDG
- Pin java-11/17/21-openjdk(-devel) on RHEL 8/9/10 respectively (and
  java-25-amazon-corretto on Amazon Linux 2023), instead of the
  unversioned java-devel/java, which resolves to the outdated default
  JDK 8 on RHEL 8. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/110

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 2.3.3-5PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51
- Note: the separate libhive sub-component build/install is untouched by
  this, since it's a plain client library, not a PGXS-based PG extension.

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 2.3.3-4PGDG
- Add Amazon Linux 2023 support.

* Sun Oct 5 2025 Devrim Gunduz <devrim@gunduz.org> - 2.3.3-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 2.3.3-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Tue Sep 30 2025 Devrim Gunduz <devrim@gunduz.org> - 2.3.3-1PGDG
- Update to 2.3.3 per changes described at:
  https://github.com/EnterpriseDB/hdfs_fdw/releases/tag/v2.3.3

* Mon Feb 24 2025 Devrim Gündüz <devrim@gunduz.org> - 2.3.2-5PGDG
- Add missing BR.

* Thu Jan 2 2025 Devrim Gündüz <devrim@gunduz.org> - 2.3.2-4PGDG
- Add missing Requires.
- Use better path for Java includes and libraries.
- Fix location of the README file

* Wed Aug 21 2024 Devrim Gündüz <devrim@gunduz.org> - 2.3.2-3PGDG
- Fix package description in -debuginfo subpackage.

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 2.3.2-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Fri Jul 12 2024 Devrim Gunduz <devrim@gunduz.org> - 2.3.2-1PGDG
- Update to 2.3.2 per changes described at:
  https://github.com/EnterpriseDB/hdfs_fdw/releases/tag/v2.3.2
- Remove RHEL 7 support

- Add PGDG branding
* Thu Jul 20 2023 Devrim Gunduz <devrim@gunduz.org> - 2.3.1-1PGDG
- Update to 2.3.1
- Add PGDG branding

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 2.3.0-1.1
- Rebuild against LLVM 15 on SLES 15

* Thu Dec 22 2022 - Devrim Gündüz <devrim@gunduz.org> - 2.3.0-1
- Update to 2.3.0

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 2.2.0-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Mon May 30 2022 - Devrim Gündüz <devrim@gunduz.org> - 2.2.0-1
- Update to 2.2.0

* Tue Jan 18 2022 - Devrim Gündüz <devrim@gunduz.org> - 2.1.0-1
- Update to 2.1.0

* Tue Sep 21 2021 - Devrim Gündüz <devrim@gunduz.org> - 2.0.9-2
- Fix spec file for RHEL 8 / ppc64le.

* Thu Sep 16 2021 - Devrim Gündüz <devrim@gunduz.org> - 2.0.9-1
- Update to 2.0.9

* Tue Jun 15 2021 - Devrim Gündüz <devrim@gunduz.org> - 2.0.8-1
- Update to 2.0.8

* Thu Jun 3 2021 - Devrim Gündüz <devrim@gunduz.org> 2.0.7-2
- Remove pgxs patches, and export PATH instead.

* Wed Oct 21 2020 - Devrim Gündüz <devrim@gunduz.org> 2.0.7-1
- Update to 2.0.7

* Mon Aug 3 2020 - Devrim Gündüz <devrim@gunduz.org> 2.0.6-1
- Update to 2.0.6

* Tue Oct 1 2019 - Devrim Gündüz <devrim@gunduz.org> 2.0.5-1
- Update to 2.0.5

* Thu Dec 6 2018 - Devrim Gündüz <devrim@gunduz.org> 2.0.4-1
- Update to 2.0.4

* Mon Oct 15 2018 Devrim Gündüz <devrim@gunduz.org> - 2.0.3-1.1
- Rebuild against PostgreSQL 11.0

* Wed Jan 3 2018 - Devrim Gündüz <devrim@gunduz.org> 2.0.3-1
- Update to 2.0.3

* Thu Jun 22 2017 - Devrim Gündüz <devrim@gunduz.org> 2.0.1-1
- Update to 2.0.1

* Tue Jan 17 2017 - Devrim Gündüz <devrim@gunduz.org> 2.0.0-1
- Initial RPM packaging for PostgreSQL RPM Repository

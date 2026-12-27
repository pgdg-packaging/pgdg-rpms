%global sname	jdbc_fdw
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

# The Makefile links against /etc/alternatives/java_sdk_openjdk, which
# Corretto does not provide, and which does not exist on SLES 16. Use a
# directory of the JRE package instead: it also ends up in the RUNPATH of
# jdbc_fdw.so, so it must exist without the -devel package. On AL2023, use
# the real directory: the /usr/lib/jvm/java-25-amazon-corretto link only
# exists while Corretto 25 is the newest one installed. On RHEL, the
# builders also have JDK 8 and java-latest, so java_sdk_openjdk may not be
# the JDK the package requires: use that JDK for linking and for javac too.
%if 0%{?rhel} == 8
%global rhel_jdk 11
%endif
%if 0%{?rhel} == 9
%global rhel_jdk 17
%endif
%if 0%{?rhel} == 10
%global rhel_jdk 21
%endif
%if 0%{?amzn}
%global jvm_libdir_arg LIBDIR=/usr/lib/jvm/java-25-amazon-corretto.%{_arch}/lib/server
%else
%if 0%{?suse_version} >= 1500
%global jvm_libdir_arg LIBDIR=/usr/lib64/jvm/jre-21-openjdk/lib/server
%else
%if 0%{?rhel_jdk}
%global jvm_libdir_arg LIBDIR=/usr/lib/jvm/jre-%{rhel_jdk}-openjdk/lib/server
%else
%global jvm_libdir_arg %{nil}
%endif
%endif
%endif

Summary:	JDBC Foreign Data Wrapper for PostgreSQL
Name:		%{sname}_%{pgmajorversion}
Version:	0.5.0
Release:	13PGDG%{?dist}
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
License:	PostgreSQL
URL:		https://github.com/pgspider/%{sname}
Source0:	https://github.com/pgspider/%{sname}/archive/v%{version}.tar.gz
Patch0:		%{sname}-pgdg-rpm.patch
Patch1:		%{sname}-0.5.0-pg18.patch

%if 0%{?rhel} == 8
BuildRequires:	java-11-openjdk-devel
Requires:	java-11-openjdk
%else
%if 0%{?rhel} == 9
BuildRequires:	java-17-openjdk-devel
Requires:	java-17-openjdk
%else
%if 0%{?rhel} == 10
BuildRequires:	java-21-openjdk-devel
Requires:	java-21-openjdk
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
Requires:	java
%endif
%endif
%endif
%endif
%endif
BuildRequires:	postgresql%{pgmajorversion}-devel
BuildRequires:	krb5-devel
%if 0%{?suse_version} >= 1500
Requires:	libopenssl3
BuildRequires:	libopenssl-3-devel
%endif
%if 0%{?fedora} >= 41 || 0%{?rhel} >= 8 || 0%{?amzn}
Requires:	openssl-libs >= 1.1.1k
BuildRequires:	openssl-devel
%endif

Requires:	postgresql%{pgmajorversion}-server

%description
This is a foreign data wrapper (FDW) to connect PostgreSQL to
any Java DataBase Connectivity (JDBC) data source.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for jdbc_fdw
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
This package provides JIT support for jdbc_fdw
%endif

%prep
%setup -q -n %{sname}-%{version}
%patch -P 0 -p0
%patch -P 1 -p0

%build

%if 0%{?suse_version} >= 1500
export PATH=/usr/lib64/jvm/java-21-openjdk/bin:$PATH
%endif
%if 0%{?fedora} || 0%{?rhel} >= 8
export PATH=/usr/lib/jvm/java-openjdk/bin:$PATH
%endif
%if 0%{?amzn}
export PATH=/usr/lib/jvm/java-25-amazon-corretto.%{_arch}/bin:$PATH
%endif
%if 0%{?rhel_jdk}
export PATH=/usr/lib/jvm/java-%{rhel_jdk}-openjdk/bin:$PATH
%endif

USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} %{jvm_libdir_arg}

%install
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} install DESTDIR=%{buildroot} %{with_llvm_arg} %{jvm_libdir_arg}
# Install README and howto file under PostgreSQL installation directory:
%{__install} -d %{buildroot}%{pginstdir}/doc/extension
%{__install} -m 644 README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md
%{__rm} -f %{buildroot}%{pginstdir}/doc/extension/README.md

%files
%defattr(-,root,root,-)
%{pginstdir}/lib/*.so
%{pginstdir}/share/extension/*.sql
%{pginstdir}/share/extension/*.control
%{pginstdir}/share/extension/*.class
%{pginstdir}/doc/extension/README-%{sname}.md

%if %llvm
%files llvmjit
   %{pginstdir}/lib/bitcode/%{sname}*.bc
   %{pginstdir}/lib/bitcode/%{sname}/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 0.5.0-13PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 0.5.0-12PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 0.5.0-11PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Tue Nov 3 2026 Devrim Gunduz <devrim@gunduz.org> - 0.5.0-10PGDG
- Fix the build on Amazon Linux 2023 and SLES: link against libjvm.so in
  the directories it really is, instead of the OpenJDK alternative.
- On RHEL, link against and compile with the JDK the package requires
  (11/17/21 on RHEL 8/9/10), instead of the java_sdk_openjdk alternative,
  which can point to another JDK on the builders.

* Mon Sep 14 2026 Devrim Gunduz <devrim@gunduz.org> - 0.5.0-9PGDG
- Add jdbc_fdw-0.5.0-pg18.patch, fixing three PG18 build breaks:
  (1) commands/explain.h now only forward-declares "struct ExplainState"
  (full definition moved to the new commands/explain_state.h), so
  ExplainState-typed function signatures no longer compile; (2)
  create_foreignscan_path()/create_foreign_upper_path() gained a new
  "disabled_nodes" argument; (3) jq.c declared/defined
  jdbc_destroy_jvm() with an empty, unprototyped parameter list, which
  modern GCC (defaulting towards C23 semantics) now treats as "takes no
  arguments", causing an incompatible-pointer-type error when it's
  passed to on_proc_exit() (which expects a two-argument callback) -
  this one isn't actually PG18-specific, just newly exposed by it.
  Also fixes a pre-existing bug in jdbc_fdw-pgdg-rpm.patch's own
  Makefile changes, unmasked once the above got the build past its
  first C compile errors: that patch prefixes JAVA_SOURCES with
  $(srcdir), but the "all:$(JAVA_CLASSES)" rule referencing it (via
  JAVA_CLASSES) sits *before* "include $(PGXS)" in the Makefile, which
  is what actually defines $(srcdir) - so make expanded it as empty at
  parse time, producing a bogus "/JDBCUtils.class" prerequisite with no
  matching rule ("No rule to make target '/JDBCUtils.class'"). Moved
  the "all:" rule to after the include. Hacked by Claude.
- Add the 4 compiled *.class files to %%files - they install into
  %%{pginstdir}/share/extension/ but were never referenced, since the
  Java build never actually succeeded before now.

* Mon Aug 31 2026 Devrim Gunduz <devrim@gunduz.org> - 0.5.0-8PGDG
- Pin java-11/17/21-openjdk(-devel) on RHEL 8/9/10 respectively (and
  java-25-amazon-corretto on Amazon Linux 2023), instead of the
  unversioned java-devel/java, which resolves to the outdated default
  JDK 8 on RHEL 8. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/110
- Also set PATH to the java-openjdk alternative in %%build on RHEL 8,
  matching RHEL 9/10 and Fedora; it was previously left unset there,
  so the build silently fell back to whatever java/javac was default
  on PATH.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 0.5.0-7PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Mon Aug 24 2026 Devrim Gunduz <devrim@gunduz.org> - 0.5.0-6PGDG
- Fix OpenSSL dependency for Amazon Linux 2023

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 0.5.0-5PGDG
- Add Amazon Linux 2023 support.

* Thu Nov 20 2025 Devrim Gunduz <devrim@gunduz.org> - 0.5.0-4PGDG
- Modernise OpenSSL dependencies

* Mon Oct 6 2025 Devrim Gunduz <devrim@gunduz.org> - 0.5.0-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 0.5.0-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Tue Mar 18 2025 Devrim Gündüz <devrim@gunduz.org> - 0.5.0-1PGDG
- Update to 0.5.0 per changes described at:
  https://github.com/pgspider/jdbc_fdw/releases/tag/v0.5.0

* Thu Jan 2 2025 Devrim Gündüz <devrim@gunduz.org> - 0.4.0-2PGDG
- Simplify Java dependencies and use correct path for java[c].

* Wed Aug 21 2024 Devrim Gündüz <devrim@gunduz.org> - 0.4.0-1PGDG
- Initial packaging for PostgreSQL RPM repositories. Patch taken from
  Debian sources.

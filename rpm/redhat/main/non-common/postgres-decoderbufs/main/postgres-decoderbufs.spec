%global sname postgres-decoderbufs
# Pre-release tag. The RPM version uses a tilde, so that the final release
# sorts newer; upstream tag and tarball use a dot.
%global prerel Beta1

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

Name:		%{sname}_%{pgmajorversion}
Version:	3.8.0~%{prerel}
Release:	3PGDG%{?dist}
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
Summary:	PostgreSQL Protocol Buffers logical decoder plugin

License:	MIT
URL:		https://github.com/debezium/%{sname}

Source0:	https://github.com/debezium/%{sname}/archive/refs/tags/v3.8.0.%{prerel}.tar.gz
BuildRequires:	gcc
BuildRequires:	postgresql%{pgmajorversion}-devel
%if 0%{?suse_version} >= 1500
BuildRequires:	libprotobuf-c-devel
Requires:	libprotobuf-c1
%else
%if 0%{?fedora} >= 45
# Fedora 45 ships both protobuf-c and protobuf3-c, which obsoletes it. Both
# provide protobuf-c and libprotobuf-c, so accept either: requiring
# protobuf3-c conflicted with installed protobuf-c-devel/-compiler packages.
BuildRequires:	pkgconfig(libprotobuf-c)
Requires:	protobuf-c
%else
BuildRequires:	protobuf-c-devel
Requires:	protobuf-c
%endif
%endif

%description
A PostgreSQL logical decoder output plugin to deliver data as Protocol Buffers messages.

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for postgres-decoderbufs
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
This package provides JIT support for postgres-decoderbufs
%endif


%prep
%setup -qn %{sname}-3.8.0.%{prerel}

%build
PATH=%{pginstdir}/bin/:$PATH %make_build %{with_llvm_arg}

%install
PATH=%{pginstdir}/bin/:$PATH %make_install %{with_llvm_arg}

%files
%doc README.md
%license LICENSE
%{pginstdir}/lib/decoderbufs.so
%{pginstdir}/share/extension/decoderbufs.control

%if %llvm
%files llvmjit
   %{pginstdir}/lib/bitcode/decoderbufs*.bc
   %{pginstdir}/lib/bitcode/decoderbufs/src/
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 3.8.0~Beta1-3PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 3.8.0~Beta1-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Thu Dec 10 2026 Devrim Gündüz <devrim@gunduz.org> - 3.8.0~Beta1-1PGDG
- Update to 3.8.0 Beta1 per changes described at:
  https://github.com/debezium/postgres-decoderbufs/releases/tag/v3.8.0.Beta1

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 3.6.1-4PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Wed Nov 04 2026 Devrim Gunduz <devrim@gunduz.org> - 3.6.1-3PGDG
- Fedora 45: Require protobuf-c and BuildRequire pkgconfig(libprotobuf-c),
  which both protobuf-c and protobuf3-c provide, instead of protobuf3-c.
  protobuf3-c obsoletes protobuf-c, so the package could not be installed
  next to protobuf-c-devel or protobuf-c-compiler, and blocked
  dnf system-upgrade from Fedora 44 on such systems.

* Sat Sep 19 2026 Devrim Gunduz <devrim@gunduz.org> - 3.6.1-2PGDG
- Fedora 45: protobuf-c(-devel) is now protobuf3-c(-devel). Use the new names.

* Mon Aug 31 2026 Devrim Gunduz <devrim@gunduz.org> - 3.6.1-1PGDG
- Update to 3.6.1 per changes described at:
  https://github.com/debezium/postgres-decoderbufs/releases/tag/v3.6.1.Final

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - 3.5.0-3PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 3.5.0-2PGDG
- Add Amazon Linux 2023 support.

* Tue Apr 14 2026 Devrim Gündüz <devrim@gunduz.org> - 3.5.0-1PGDG
- Update to 3.5.0 per changes described at
  https://github.com/debezium/postgres-decoderbufs/releases/tag/v3.5.0.Final

* Thu Feb 19 2026 Devrim Gündüz <devrim@gunduz.org> - 3.4.1-1PGDG
- Update to 3.4.1 per changes described at
  https://github.com/debezium/postgres-decoderbufs/releases/tag/v3.4.1.Final

* Mon Nov 3 2025 Devrim Gündüz <devrim@gunduz.org> - 3.3.1-1PGDG
- Update to 3.3.1 per changes described at
  https://github.com/debezium/postgres-decoderbufs/releases/tag/v3.3.1.Final

* Sun Oct 5 2025 Devrim Gündüz <devrim@gunduz.org> - 3.3.0-1PGDG
- Update to 3.3.0 per changes described at
  https://github.com/debezium/postgres-decoderbufs/releases/tag/v3.3.0.Final
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 3.2.0-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Sat Jul 19 2025 Devrim Gündüz <devrim@gunduz.org> - 3.2.0-1PGDG
- Update to 3.2.0 per changes described at
  https://github.com/debezium/postgres-decoderbufs/releases/tag/v3.2.0.Final

* Mon Jun 2 2025 Devrim Gündüz <devrim@gunduz.org> - 3.1.1-1PGDG
- Update to 3.1.1 per changes described at
  https://github.com/debezium/postgres-decoderbufs/releases/tag/v3.1.1.Final

* Mon Nov 18 2024 Devrim Gündüz <devrim@gunduz.org> - 3.0.2-1PGDG
- Update to 3.0.2 per changes described at
  https://github.com/debezium/postgres-decoderbufs/releases/tag/v3.0.2.Final

* Mon Oct 28 2024 Devrim Gündüz <devrim@gunduz.org> - 3.0.1-1PGDG
- Update to 3.0.1 per changes described at
  https://github.com/debezium/postgres-decoderbufs/releases/tag/v3.0.1.Final

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 2.7.0-1PGDG
- Update to 2.7.0 per changes described at
  https://github.com/debezium/postgres-decoderbufs/releases/tag/v2.7.0.Final
- Update LLVM dependencies
- Remove RHEL 7 support

* Thu Apr 25 2024 Devrim Gündüz <devrim@gunduz.org> - 2.6.1-1PGDG
- Update to 2.6.1 per changes described at
  https://github.com/debezium/postgres-decoderbufs/releases/tag/v2.6.1.Final

* Tue Mar 5 2024 Devrim Gündüz <devrim@gunduz.org> - 2.5.2-1PGDG
- Update to 2.5.2 per changes described at
  https://github.com/debezium/postgres-decoderbufs/releases/tag/v2.5.2.Final

* Mon Feb 26 2024 Devrim Gündüz <devrim@gunduz.org> - 2.5.1-1PGDG
- Update to 2.5.1

* Fri Jan 5 2024 Devrim Gündüz <devrim@gunduz.org> - 2.5.0-1PGDG
- Update to 2.5.0

* Wed Dec 6 2023 Devrim Gündüz <devrim@gunduz.org> - 2.4.1-1PGDG
- Update to 2.4.1

* Wed Oct 18 2023 Devrim Gündüz <devrim@gunduz.org> - 2.4.0-1
- Update to 2.4.0
- Add SLES 15 support

* Fri Jul 21 2023 Devrim Gündüz <devrim@gunduz.org> - 2.3.0-1
- Update to 2.3.0
- Add PGDG branding

* Thu May 25 2023 Devrim Gündüz <devrim@gunduz.org> - 2.2.1-1
- Update to 2.2.1

* Mon Apr 24 2023 Devrim Gündüz <devrim@gunduz.org> - 2.2.0-1
- Update to 2.2.0

* Wed Feb 22 2023 Devrim Gündüz <devrim@gunduz.org> - 2.1.2-1
- Update to 2.1.2

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 1.7.0-1
- Update to 1.7.0

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 1.5.2-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Wed Jun 2 2021 Devrim Gündüz <devrim@gunduz.org> - 1.5.2-1
- Update to 1.5.2
- Remove pgxs patches, and export PATH instead.

* Thu Jan 7 2021 Devrim Gündüz <devrim@gunduz.org> - 1.3.1-1
- Update to 1.3.1
- Drop PostGIS BR

* Thu Sep 26 2019 Devrim Gündüz <devrim@gunduz.org>
- Rebuild for PostgreSQL 12

* Tue May 14 2019 - Jiri Pechanec <jpechane@redhat.com> 0.9.5-1
- Initial RPM packaging

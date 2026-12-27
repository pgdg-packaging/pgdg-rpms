%global sname pg_squeeze

%global squeezemajver 1
%global squeezemidver 9
%global squeezeminver 6

%{!?llvm:%global llvm 1}
%{!?runselftest:%global runselftest 0}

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

Summary:	A PostgreSQL extension for automatic bloat cleanup
Name:		%{sname}_%{pgmajorversion}
Version:	%{squeezemajver}.%{squeezemidver}.%{squeezeminver}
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
License:	PostgreSQL
Source0:	https://github.com/cybertec-postgresql/%{sname}/archive/REL%{squeezemajver}_%{squeezemidver}_%{squeezeminver}.tar.gz
URL:		https://github.com/cybertec-postgresql/%{sname}
BuildRequires:	postgresql%{pgmajorversion}-devel
Requires:	postgresql%{pgmajorversion}-server
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server pgdg-srpm-macros >= 2.0.0
%endif

%description
pg_squeeze is an extension that removes unused space from a table and
optionally sorts tuples according to particular index (as if CLUSTER
command was executed concurrently with regular reads / writes).

%if %llvm
%package llvmjit
Summary:	Just-in-time compilation support for pg_squeeze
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
This package provides JIT support for pg_squeeze
%endif

%prep
%setup -q -n %{sname}-REL%{squeezemajver}_%{squeezemidver}_%{squeezeminver}

%build
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg}

%install
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin/:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} install DESTDIR=%{buildroot}
%{__mkdir} -p %{buildroot}%{pginstdir}/doc/extension/
%{__cp} README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%{__rm} -f %{buildroot}%{pginstdir}/doc/extension/%{sname}.md

%check
%if %runselftest
# The tests need pg_squeeze in shared_preload_libraries, and logical
# decoding. Recent PostgreSQL minor releases only allow the output plugins
# listed in output_plugin_libraries, so add pg_squeeze there when it exists.
%pgdg_check_init
opl=
if postgres --describe-config | grep -q '^output_plugin_libraries'; then
	opl="output_plugin_libraries = 'pgoutput, test_decoding, pg_squeeze'"
fi
pgdg_check_start main "shared_preload_libraries = 'pg_squeeze'" \
	"wal_level = logical" "max_replication_slots = 1" ${opl:+"$opl"}
pgdg_installcheck %{with_llvm_arg}
%endif

%files
%license LICENSE
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%defattr(644,root,root,755)
%{pginstdir}/share/extension/%{sname}*.sql
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/lib/%{sname}.so

%if %llvm
%files llvmjit
   %{pginstdir}/lib/bitcode/%{sname}*.bc
   %{pginstdir}/lib/bitcode/%{sname}/*.bc
%endif

%changelog
* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 1.9.6-3PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 1.9.6-2PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Thu Nov 19 2026 Devrim Gündüz <devrim@gunduz.org> - 1.9.6-1PGDG
- Update to 1.9.6 per changes described at:
  https://github.com/cybertec-postgresql/pg_squeeze/blob/REL1_9_6/NEWS
- Remove the pgstatapprox workaround from %%prep: upstream's Makefile
  no longer needs GNU make 4.4.

* Wed Nov 18 2026 Devrim Gündüz <devrim@gunduz.org> - 1.9.5-1PGDG
- Update to 1.9.5 per changes described at:
  https://github.com/cybertec-postgresql/pg_squeeze/blob/REL1_9_5/NEWS
- Choose the pgstatapprox source file in %%prep: upstream's Makefile
  does that with $(intcmp), which needs GNU make 4.4.

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 1.9.4-5PGDG
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Tue Sep 29 2026 Devrim Gunduz <devrim@gunduz.org> - 1.9.4-4PGDG
- Add %%check, running the regression tests with the %%check helpers
  from pgdg-srpm-macros 2.0.0. It is disabled by default; enable it
  with --define 'runselftest 1'.

* Sun Aug 30 2026 Devrim Gunduz <devrim@gunduz.org> - %{squeezemajver}.%{squeezemidver}.%{squeezeminver}-3PGDG
- Make %%llvm actually control the build, not just packaging: pass
  with_llvm=no to make when %%llvm is 0, otherwise setting %%llvm 0 only
  dropped the llvm BuildRequires/subpackage/files while the build still
  invoked clang regardless, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/51

* Fri Aug 7 2026 Devrim Gunduz <devrim@gunduz.org> - 1.9.4-2PGDG
- Add Amazon Linux 2023 support.

* Thu Jul 30 2026 Devrim Gündüz <devrim@gunduz.org> - 1.9.4-1PGDG
- Update to 1.9.4 per changes described at:
  https://github.com/cybertec-postgresql/pg_squeeze/releases/tag/REL1_9_4

* Mon Jun 22 2026 Devrim Gündüz <devrim@gunduz.org> - 1.9.3-1PGDG
- Update to 1.9.3 per changes described at:
  https://github.com/cybertec-postgresql/pg_squeeze/releases/tag/REL1_9_3

* Fri Jun 5 2026 Devrim Gündüz <devrim@gunduz.org> - 1.9.2-1PGDG
- Update to 1.9.2 per changes described at:
  https://github.com/cybertec-postgresql/pg_squeeze/releases/tag/REL1_9_2

* Wed Oct 8 2025 Devrim Gündüz <devrim@gunduz.org> - 1.9.1-3PGDG
- Add SLES 16 support

* Wed Oct 01 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com> - 1.9.1-2PGDG
- Bump release number (missed in previous commit)

* Tue Sep 30 2025 Yogesh Sharma <yogesh.sharma@catprosystems.com>
- Change => to >= in Requires and BuildRequires

* Mon Sep 15 2025 Devrim Gündüz <devrim@gunduz.org> - 1.9.1-1PGDG
- Update to 1.9.1 per changes described at:
  https://github.com/cybertec-postgresql/pg_squeeze/releases/tag/REL1_9_1

* Mon Aug 4 2025 Devrim Gündüz <devrim@gunduz.org> - 1.9.0-1PGDG
- Update to 1.9.0 per changes described at:
  https://github.com/cybertec-postgresql/pg_squeeze/releases/tag/REL1_9_0

* Sun Jan 26 2025 Devrim Gündüz <devrim@gunduz.org> - 1.8.0-1PGDG
- Update to 1.8.0 per changes described at:
  https://github.com/cybertec-postgresql/pg_squeeze/releases/tag/REL1_8_0

* Mon Jan 13 2025 Devrim Gündüz <devrim@gunduz.org> - 1.7.0-2PGDG
- Update LLVM dependencies

* Tue Sep 24 2024 Devrim Gündüz <devrim@gunduz.org> - 1.7.0-1PGDG
- Update to 1.7.0

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 1.6.2-2PGDG
- Update LLVM dependencies
- Remove RHEL 7 support

* Fri Feb 23 2024 Devrim Gunduz <devrim@gunduz.org> - 1.6.2-1PGDG
- Update to 1.6.2

* Mon Sep 11 2023 Devrim Gunduz <devrim@gunduz.org> - 1.6.1-1PGDG
- Update to 1.6.1
- Add PGDG branding

* Sat Jun 03 2023 Devrim Gunduz <devrim@gunduz.org> - 1.5.0-2.1
- Rebuild against LLVM 15 on SLES 15

* Mon Dec 05 2022 Devrim Gündüz <devrim@gunduz.org> - 1.5.0-2
- Get rid of AT and switch to GCC on RHEL 7 - ppc64le

* Thu Oct 6 2022 Devrim Gündüz <devrim@gunduz.org> - 1.5.0-1
- Update to 1.5.0
- Split llvmjit into its own subpackage.

* Fri Feb 18 2022 John Harvey <john.harvey@crunchydata.com> - 1.4.1-2
- Update license to match source code

* Fri Sep 24 2021 Devrim Gündüz <devrim@gunduz.org> - 1.4.1-1
- Update to 1.4.1

* Mon Sep 13 2021 Devrim Gündüz <devrim@gunduz.org> - 1.4.0-1
- Update to 1.4.0

* Wed Jun 2 2021 Devrim Gündüz <devrim@gunduz.org> - 1.3.1-1
- Update to 1.3.1
- Remove pgxs patches, and export PATH instead.

* Tue Oct 27 2020 Devrim Gündüz <devrim@gunduz.org> - 1.3.0-2
- Use underscore before PostgreSQL version number for consistency, per:
  https://www.postgresql.org/message-id/CAD%2BGXYMfbMnq3c-eYBRULC3nZ-W69uQ1ww8_0RQtJzoZZzp6ug%40mail.gmail.com

* Sat Sep 26 2020 Devrim Gündüz <devrim@gunduz.org> - 1.3.0-1
- Update to 1.3.0

* Thu Sep 26 2019 Devrim Gündüz <devrim@gunduz.org> - 1.2.0-1.1
- Rebuild for PostgreSQL 12

* Mon Aug 26 2019 Devrim Gündüz <devrim@gunduz.org> - 1.2.0-1
- Update to 1.2.0

* Mon Nov 5 2018 Devrim Gündüz <devrim@gunduz.org> - 1.1.0-1
- Initial RPM packaging for PostgreSQL RPM Repository

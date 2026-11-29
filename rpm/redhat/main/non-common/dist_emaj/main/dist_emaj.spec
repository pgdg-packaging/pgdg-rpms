%global sname dist_emaj

%{!?runselftest:%global runselftest 0}

Name:		%{sname}_%{pgmajorversion}
Version:	0.9.1
Release:	1PGDG%{?dist}
Summary:	Distributed E-Maj: consistent E-Maj rollbacks on several databases
License:	GPLv3+
URL:		https://github.com/dalibo/%{sname}/
Source0:	https://github.com/dalibo/%{sname}/archive/refs/tags/v%{version}.tar.gz
Source1:	%{sname}-check.sh

BuildArch:	noarch

BuildRequires:	make
BuildRequires:	postgresql%{pgmajorversion}-devel
# dblink:
Requires:	postgresql%{pgmajorversion}-contrib
# The perl modules that the clients use. RPM does not generate these
# dependencies without perl-generators:
Requires:	perl(DBI) perl(DBD::Pg) perl(Data::Dumper) perl(Getopt::Long)
# E-Maj is needed in the databases that dist_emaj manages. They may be on
# other servers, so do not require it here:
Recommends:	e-maj_%{pgmajorversion} >= 5.0.1
%if %runselftest
BuildRequires:	postgresql%{pgmajorversion}-server postgresql%{pgmajorversion}-contrib
BuildRequires:	pgdg-srpm-macros >= 2.0.0
BuildRequires:	e-maj_%{pgmajorversion} >= 5.0.1
# The tests run the perl clients of client/
BuildRequires:	perl(DBI) perl(DBD::Pg)
%endif

%description
Distributed E-Maj is an extension of the E-Maj solution. E-Maj logs the
changes performed on sets of tables, and can cancel them to reset the tables
to a predefined stable state. Distributed E-Maj performs E-Maj rollbacks on
tables spread on several databases in a consistent manner.

This package contains the dist_emaj extension, and the distEmaj.pl and
distEmajRollback.pl clients.

%prep
%setup -q -n %{sname}-%{version}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags}

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} install DESTDIR=%{buildroot}
# Install README file under PostgreSQL installation directory:
%{__install} -d %{buildroot}%{pginstdir}/doc/extension
%{__install} -m 644 README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%check
%if %runselftest
# The regression tests of upstream's tools/regress.sh, see dist_emaj-check.sh
%pgdg_check_init
PGDG_PGMAJORVERSION=%{pgmajorversion}
PGDG_DIST_EMAJ_VERSION=%{version}
. %{SOURCE1}
%endif

%files
%license LICENSE
%doc CHANGES.md docs
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%{pginstdir}/bin/distEmaj.pl
%{pginstdir}/bin/distEmajRollback.pl
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/%{sname}/

%changelog
* Sun Nov 29 2026 Devrim Gündüz <devrim@gunduz.org> - 0.9.1-1PGDG
- Initial packaging for the PostgreSQL RPM repository. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/730

%global		_pgfildir	%{_datadir}/%{name}

Summary:	Sample databases for PostgreSQL
Name:		pg_fil
Version:	2.1
Release:	1PGDG%{?dist}
License:	PostgreSQL
URL:		https://github.com/devrimgunduz/%{name}
Source0:	https://github.com/devrimgunduz/%{name}/archive/refs/tags/%{version}.tar.gz

BuildArch:	noarch

%description
pg_fil is a set of sample databases for PostgreSQL 18 and above, with
realistic schemas and data that are fun to query. Each of them shows off a
different part of modern PostgreSQL:

- streaming: a subscription video service
- stays: a short-term vacation rental marketplace
- ev-charging: an electric vehicle charging network
- ticketing: concert, sports and theatre tickets
- micromobility: shared bikes and e-scooters
- aerly: shared trip planning and live flight tracking (the schema of Aerly)

There are no data dumps: each database has an SQL script which generates its
data. The stays, ev-charging and micromobility databases need PostGIS, and
the streaming database needs pgvector. pg_partman is optional.

%prep
%setup -q -n %{name}-%{version}

%build

%install
%{__install} -d %{buildroot}%{_pgfildir}
for db in streaming stays ev-charging ticketing micromobility aerly; do
	%{__install} -d %{buildroot}%{_pgfildir}/$db
	%{__install} -p -m 644 $db/* %{buildroot}%{_pgfildir}/$db/
done
%{__install} -p -m 644 Dockerfile docker-compose.yml %{buildroot}%{_pgfildir}/
%{__install} -d %{buildroot}%{_pgfildir}/{docker,pgadmin,scripts}
%{__install} -p -m 755 docker/init.sh %{buildroot}%{_pgfildir}/docker/
%{__install} -p -m 644 pgadmin/* %{buildroot}%{_pgfildir}/pgadmin/
%{__install} -p -m 755 scripts/check.sh %{buildroot}%{_pgfildir}/scripts/

%files
%license LICENSE.txt
%doc CHANGELOG.md README.md
%{_pgfildir}/

%changelog
* Mon Nov 30 2026 Devrim Gunduz <devrim@gunduz.org> - 2.1-1PGDG
- Initial packaging for the PostgreSQL RPM repository, per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/765

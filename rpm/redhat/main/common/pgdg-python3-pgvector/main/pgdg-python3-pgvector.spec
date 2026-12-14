%pgdg_python3_setup

%global	modname pgvector

%if 0%{?suse_version} >= 1600
# SUSE only generates runtime Requires from the Python metadata when asked
# to; Fedora and RHEL do it by default.
%{?python_enable_dependency_generator}
%endif

Name:		python%{python3_pkgversion}-%{modname}
Version:	0.5.1
Release:	1PGDG%{?dist}
Summary:	pgvector support for Python
License:	MIT
URL:		https://github.com/pgvector/pgvector-python
Source0:	https://files.pythonhosted.org/packages/source/p/%{modname}/%{modname}-%{version}.tar.gz
BuildArch:	noarch

BuildRequires:	python%{python3_pkgversion}-devel
BuildRequires:	python%{python3_pkgversion}-pip
BuildRequires:	python%{python3_pkgversion}-setuptools
BuildRequires:	python%{python3_pkgversion}-wheel
%if 0%{?suse_version} >= 1500
BuildRequires:	python-rpm-macros
%if 0%{?suse_version} >= 1600
# SUSE's Python dependency generators:
BuildRequires:	python-rpm-packaging
%endif
%else
BuildRequires:	pyproject-rpm-macros
# %%pyproject_install imports packaging:
BuildRequires:	python%{python3_pkgversion}-packaging
%endif

%description
pgvector support for Python. It adds the vector, halfvec, bit and sparsevec
types of the pgvector PostgreSQL extension to Django, SQLAlchemy, SQLModel,
Psycopg 3, psycopg2, asyncpg, pg8000 and Peewee.

The database driver or ORM that you use it with has to be installed
separately. NumPy and SciPy are optional.

%prep
%setup -q -n %{modname}-%{version}

# setuptools older than 77 cannot read the PEP 639 license metadata:
%{__sed} -i -e 's/^license = "MIT"$/license = {text = "MIT"}/' pyproject.toml

%build
%pyproject_wheel

%install
%pyproject_install

%files
%license LICENSE.txt
%doc README.md
%{python3_sitelib}/%{modname}/
%{python3_sitelib}/%{modname}-%{version}.dist-info/

%changelog
* Mon Dec 14 2026 Devrim Gunduz <devrim@gunduz.org> - 0.5.1-1PGDG
- Initial packaging for the PostgreSQL RPM repository. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/888

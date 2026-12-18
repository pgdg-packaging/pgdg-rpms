%pgdg_python3_setup

%global	modname jiter

Name:		python%{python3_pkgversion}-%{modname}
Version:	0.21.0
Release:	1PGDG%{?dist}
Summary:	Fast iterable JSON parser
# jiter is MIT. The licenses of the crates that are compiled into the
# extension, checked with "cargo tree -p jiter-python -e normal" (25 crates):
License:	MIT AND (MIT OR Apache-2.0) AND (BSD-2-Clause OR Apache-2.0 OR MIT) AND Unicode-3.0
URL:		https://github.com/pydantic/%{modname}
Source0:	https://files.pythonhosted.org/packages/source/j/%{modname}/%{modname}-%{version}.tar.gz
# The crates that jiter depends on, for building without network access. Made
# with "./pgdg-python3-jiter-vendor.sh %%{version}", which runs
# cargo-vendor-filterer for the Linux architectures that we build on.
# It has to be made again for every new version. The crates of 0.21.0 are
# the same as those of 0.20.1, and the script made the same tarball (same
# sha256), so 0.21.0 uses the 0.20.1 tarball.
%global	vendorver 0.20.1
# The CDN cached a 404 for the plain URL. The query string makes it fetch
# the file again; #/ keeps the local file name unchanged.
Source1:	https://download.postgresql.org/pub/repos/yum/rust-sources/%{modname}/%{modname}-%{vendorver}-vendor.tar.xz?v=1#/%{modname}-%{vendorver}-vendor.tar.xz

BuildRequires:	python%{python3_pkgversion}-devel
BuildRequires:	python%{python3_pkgversion}-pip
%if 0%{?suse_version}
BuildRequires:	python-rpm-macros
%else
BuildRequires:	pyproject-rpm-macros
%endif
%if 0%{?rhel} && 0%{?rhel} <= 9
# pyproject_save_files runs with the non-default Python here, and needs its
# packaging module, which pyproject-rpm-macros only pulls in for the OS Python.
BuildRequires:	python%{python3_pkgversion}-packaging
%endif
%if 0%{?amzn} == 2023 || 0%{?rhel} >= 9
# pyproject.toml of this release asks for maturin >= 1.16.0:
BuildRequires:	python%{python3_pkgversion}-maturin >= 1.16.0
%endif
%if 0%{?suse_version}
# SLES 16 has maturin 1.8.7, which builds this release too:
BuildRequires:	python%{python3_pkgversion}-maturin
%endif
# Amazon Linux 2023 defines %%fedora too:
%if 0%{?fedora} && ! 0%{?amzn}
BuildRequires:	maturin >= 1.15.0
%endif
# rust-version in Cargo.toml of this release:
BuildRequires:	rust >= 1.88
BuildRequires:	cargo >= 1.88
BuildRequires:	gcc

%description
jiter is a fast iterable JSON parser, written in Rust, with Python bindings.
It is used by the anthropic and openai Python SDKs to parse partial JSON
while streaming.

%prep
%setup -q -n %{modname}-%{version} -a 1

# Use the vendored crates, and nothing from the network:
mkdir -p .cargo
cat > .cargo/config.toml <<'CARGOEOF'
[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "vendor"
CARGOEOF

%build
export CARGO_HOME="$PWD/.cargo-home"
# Keep the debug information for the debuginfo package:
export CARGO_PROFILE_RELEASE_DEBUG=2
export CARGO_PROFILE_RELEASE_STRIP=none
%{?build_rustflags:export RUSTFLAGS="%{build_rustflags}"}
# Make maturin run cargo with the locked, vendored crates only:
export MATURIN_PEP517_ARGS="--frozen"
%pyproject_wheel

%install
%pyproject_install

%files
%license LICENSE
%doc README.md
%{python3_sitearch}/%{modname}/
%{python3_sitearch}/%{modname}-%{version}.dist-info/

%changelog
* Fri Dec 18 2026 Devrim Gunduz <devrim@gunduz.org> - 0.21.0-1PGDG
- Update to 0.21.0 per changes described at:
  https://github.com/pydantic/jiter/releases/tag/v0.21.0
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/945
- The vendored crates did not change, so use the 0.20.1 vendor tarball.

* Thu Dec 17 2026 Devrim Gunduz <devrim@gunduz.org> - 0.20.1-1PGDG
- Update to 0.20.1 per changes described at:
  https://github.com/pydantic/jiter/releases/tag/v0.20.1
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/928
- Make a new tarball of the vendored crates. The licenses of the crates
  did not change.
- RHEL 9: BuildRequire python3.12-packaging: pyproject_save_files needs it,
  so clean builds failed in %%install.

* Sat Nov 7 2026 Devrim Gunduz <devrim@gunduz.org> - 0.19.0-1PGDG
- Update to 0.19.0 per changes described at:
  https://github.com/pydantic/jiter/releases/tag/v0.19.0
- The vendored crates did not change, so use the 0.18.0 vendor tarball.
- RHEL 10: BuildRequire our python3.12-maturin >= 1.16.0, which this
  release asks for, instead of the EPEL maturin.

* Wed Oct 28 2026 Devrim Gunduz <devrim@gunduz.org> - 0.18.0-2PGDG
- Use %%pgdg_python3_setup from pgdg-srpm-macros 2.5.0 instead of the
  per-distro Python block and the __ospython macro. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/462

* Sat Oct 24 2026 Devrim Gunduz <devrim@gunduz.org> - 0.18.0-1PGDG
- Update to 0.18.0, and make a new tarball of the vendored crates for it.
  The licenses of the crates did not change.
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/441

* Fri Oct 09 2026 Devrim Gunduz <devrim@gunduz.org> - 0.17.0-2PGDG
- Amazon Linux 2023 defines %%fedora too, so the Fedora maturin
  BuildRequires was also used there, and the build failed. Use it only on
  Fedora. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/249

* Wed Oct 07 2026 Devrim Gunduz <devrim@gunduz.org> - 0.17.0-1PGDG
- Initial packaging for the PostgreSQL RPM repository, to satisfy
  anthropic dependency (for pg_statviz) on RHEL 10, Amazon Linux 2023 and
  SLES 16. Per https://github.com/pgdg-packaging/pgdg-rpms/issues/249
- Add RHEL 9 support (python3.12), for pg_statviz. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/249

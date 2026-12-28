%global sname postgresql_anonymizer
# cargo-pgrx has to be the same version as the pgrx crate that the extension uses:
%global pgrx_series 0.19
# The pgrx release that it is built with (Cargo.lock of upstream may have an
# older one, which anon-vendor.sh changes):
%global pgrx_version 0.19.5

Summary:	Anonymization & Data Masking for PostgreSQL
Name:		%{sname}_%{pgmajorversion}
Version:	3.4.0
Release:	5PGDG%{?dist}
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
# The extension itself, and the licenses of the Rust crates that are compiled into
# it (245 crates), checked with "cargo metadata --filter-platform
# x86_64-unknown-linux-gnu", without the dev dependencies:
License:	PostgreSQL AND MIT AND Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND Unicode-3.0 AND ISC AND Zlib AND 0BSD AND Unlicense AND CC0-1.0
URL:		https://labs.dalibo.com/postgresql_anonymizer
Source0:	https://gitlab.com/dalibo/%{sname}/-/archive/%{version}/%{sname}-%{version}.tar.gz
# The dependencies of the crate, for building without network access. Made with
# "./anon-vendor.sh %%{version} %%{pgrx_version}", which moves the pgrx crates
# in Cargo.lock to %%{pgrx_version} and runs cargo-vendor-filterer for the Linux
# architectures that we build on, without the dev dependencies. The tarball also
# has the new Cargo.lock, which replaces the one of upstream.
# It has to be made again for every new version of anon or of cargo-pgrx019.
Source1:	https://download.postgresql.org/pub/repos/yum/rust-sources/%{sname}/%{sname}-%{version}-pgrx%{pgrx_version}-vendor.tar.xz

# pgrx 0.19 and edition 2024 need Rust 1.96:
BuildRequires:	rust >= 1.96
BuildRequires:	cargo >= 1.96
# pgrx-pg-sys runs rustfmt on the generated bindings (a separate package on
# Fedora and Amazon Linux, part of the rust package on SLES):
%if 0%{?rhel} || 0%{?fedora} || 0%{?amzn}
BuildRequires:	rustfmt
%endif
%if 0%{?suse_version} >= 1600
BuildRequires:	/usr/bin/rustfmt
%endif
BuildRequires:	cargo-pgrx019 = %{pgrx_version}
BuildRequires:	postgresql%{pgmajorversion}-devel
# "cargo pgrx init" in %%build runs initdb
BuildRequires:	postgresql%{pgmajorversion}-server
# pgrx-pg-sys generates the bindings of the PostgreSQL headers with bindgen:
%if 0%{?suse_version} == 1600
BuildRequires:	llvm19-devel clang19-devel
%endif
%if 0%{?suse_version} >= 1610
BuildRequires:	llvm21-devel clang21-devel
%endif
%if 0%{?amzn}
BuildRequires:	llvm-devel >= 15.0 clang-devel >= 15.0
%endif
%if ( 0%{?fedora} || 0%{?rhel} ) && !0%{?amzn}
BuildRequires:	llvm-devel >= 19.0 clang-devel >= 19.0
%endif

BuildRequires:	gcc
Requires:	postgresql%{pgmajorversion}-server

%description
PostgreSQL Anonymizer is an extension to mask or replace personally identifiable
information (PII) or commercially sensitive data from a PostgreSQL database.

The project has a declarative approach of anonymization. This means you can
declare the masking rules using the PostgreSQL Data Definition Language (DDL)
and specify your anonymization strategy inside the table definition itself.

This is the Rust version of the extension (3.x). It is not compatible with the
old 1.x versions that were built with C: the extension has to be created again
in the databases that used them.

%prep
%setup -q -n %{sname}-%{version} -a 1

# Cargo.toml and Cargo.lock of this release still have the version of the
# development branch. It becomes the version of the extension (anon.control and
# the name of the SQL script):
sed -i '0,/^version = /s/^version = .*/version = "%{version}"/' Cargo.toml
sed -i '/^name = "anon"$/{n;s/^version = .*/version = "%{version}"/}' Cargo.lock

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
export PGRX_HOME="$PWD/.pgrx-home"
# Keep the debug information for the debuginfo package:
export CARGO_PROFILE_RELEASE_DEBUG=2
export CARGO_PROFILE_RELEASE_STRIP=none
%{?build_rustflags:export RUSTFLAGS="%{build_rustflags}"}
export PATH=%{pginstdir}/bin:$PATH

# Point pgrx to the installed PostgreSQL. This writes $PGRX_HOME/config.toml
# and does not download or build a PostgreSQL:
cargo-pgrx-%{pgrx_series} pgrx init --pg%{pgmajorversion}=%{pginstdir}/bin/pg_config

# It builds with the features of the PostgreSQL version of pg_config:
cargo-pgrx-%{pgrx_series} pgrx package --pg-config %{pginstdir}/bin/pg_config

%install
mkdir -p %{buildroot}
cp -a target/release/anon-pg%{pgmajorversion}/* %{buildroot}/

# The data files, as in the Makefile of upstream:
install -d %{buildroot}%{pginstdir}/share/extension/anon
install -pm 0644 data/*.csv data/en_US/fake/*.csv %{buildroot}%{pginstdir}/share/extension/anon/

%files
%license LICENSE.md
%doc README.md NEWS.md CHANGELOG.md AUTHORS.md
%{pginstdir}/lib/anon.so
%{pginstdir}/share/extension/anon.control
%{pginstdir}/share/extension/anon--*.sql
%{pginstdir}/share/extension/anon/

%changelog
* Mon Dec 28 2026 Devrim Gunduz <devrim@gunduz.org> - 3.4.0-5PGDG
- SLES 16: BuildRequire /usr/bin/rustfmt instead of rust1.98, which conflicts
  with the newer Rust version that the rust package installs. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Sun Dec 27 2026 Devrim Gunduz <devrim@gunduz.org> - 3.4.0-4PGDG
- Build with LLVM 21 on SLES 16.1. SLES 16.0 still uses LLVM 19. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Fri Dec 25 2026 Devrim Gunduz <devrim@gunduz.org> - 3.4.0-3PGDG
- Add SLES 16.1 support. Per
  https://github.com/pgdg-packaging/pgdg-rpms/issues/979

* Sun Dec 6 2026 Devrim Gündüz <devrim@gunduz.org> - 3.4.0-2PGDG
- Build with pgrx 0.19.5, to match cargo-pgrx019 0.19.5. cargo-pgrx refuses
  pgrx crates that are older than itself.

* Sun Dec 6 2026 Devrim Gunduz <devrim@gunduz.org> - 3.4.0-1PGDG
- Update to 3.4.0 per changes described at:
  https://gitlab.com/dalibo/postgresql_anonymizer/-/blob/3.4.0/CHANGELOG.md
  Per https://github.com/pgdg-packaging/pgdg-rpms/issues/818
  This is a security release.

* Fri Nov 13 2026 Devrim Gündüz <devrim@gunduz.org> - 3.3.0-3PGDG
- Build with pgrx 0.19.4, to match cargo-pgrx019 0.19.4. This pgrx release
  checks the version of composite datums before reading their attributes
  (CVE-2026-6460). The check is only compiled in against the patched
  PostgreSQL headers (14.25, 15.20, 16.16, 17.12, 18.7).

* Mon Nov 9 2026 Devrim Gündüz <devrim@gunduz.org> - 3.3.0-2PGDG
- Add missing BuildRequires: postgresqlNN-server. "cargo pgrx init" in
  %%build runs initdb, so the build failed in a clean buildroot.
- Rebuild against latest PostgreSQL minor releases
- Require at least the PostgreSQL minor release that the package is
  built against (pgminorversion, set by the build server Makefiles).

* Tue Oct 27 2026 Devrim Gündüz <devrim@gunduz.org> - 3.3.0-1PGDG
- Update to 3.3.0 per changes described at:
  https://gitlab.com/dalibo/postgresql_anonymizer/-/blob/3.3.0/CHANGELOG.md
  This is a security release, fixing 12 CVEs.
- Set the version in Cargo.toml, as the 3.3.0 tag still has 3.3.0-dev.
- ALTER EXTENSION anon UPDATE is not supported by upstream: the extension
  has to be dropped and created again after the update (export the masking
  rules first). Upstream also advises to change the anon.salt parameter. See
  https://gitlab.com/dalibo/postgresql_anonymizer/-/blob/3.3.0/docs/UPGRADE.md

* Fri Oct 9 2026 Devrim Gündüz <devrim@gunduz.org> - 3.2.3-2PGDG
- Build with pgrx 0.19.3, to match cargo-pgrx019 0.19.3. cargo-pgrx refuses
  pgrx crates that are older than itself.

* Fri Sep 25 2026 Devrim Gündüz <devrim@gunduz.org> - 3.2.3-1PGDG
- Update to 3.2.3 per changes described at:
  https://gitlab.com/dalibo/postgresql_anonymizer/-/blob/3.2.3/CHANGELOG.md
  This is a security release, fixing CVE-2026-97469.

* Mon Sep 21 2026 Devrim Gündüz <devrim@gunduz.org> - 3.2.2-1PGDG
- Initial packaging of the Rust version of PostgreSQL Anonymizer for the
  PostgreSQL RPM repository. The C versions (1.x) were removed from the
  repository earlier. This is the first Rust package of the repository.

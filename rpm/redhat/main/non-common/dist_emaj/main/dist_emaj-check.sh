#  shellcheck shell=bash
#
# Runs the Distributed E-Maj regression tests in %check, as upstream's
# tools/regress.sh does, against a server from the %check helpers of
# pgdg-srpm-macros. It is sourced from %check after %pgdg_check_init, with
# PGDG_PGMAJORVERSION and PGDG_DIST_EMAJ_VERSION set, in the top directory of
# the source tree.

srcdir=$(pwd)

# The tests use PGVER in the names of their temporary files. Upstream has no
# expected output for PostgreSQL 15 and 16: use the one of 17 there.
case $PGDG_PGMAJORVERSION in
15|16)	PGVER=17 ;;
*)	PGVER=$PGDG_PGMAJORVERSION ;;
esac

# The tests connect to the databases that dist_emaj manages over TCP, with
# passwords, and as postgres without one over the unix socket. The expected
# output has the port of upstream's test clusters, 54<PG major version>.
# PGHOSTADDR makes the dblink and postgres_fdw connections to localhost use
# IPv4 only, as the error of a failed connection would list both addresses.
export PGHOSTADDR=127.0.0.1
pgdg_check_start main \
	"port = 54$PGVER" \
	"listen_addresses = '127.0.0.1'" \
	"max_prepared_transactions = 10" \
	"track_functions = all" || exit 1
unset PGHOSTADDR
export PGPORT=54$PGVER
cat >"$PGDG_CHECK_DIR/main/pg_hba.conf" <<EOF
local	all	all	trust
host	all	all	127.0.0.1/32	scram-sha-256
EOF
psql -X -q -v ON_ERROR_STOP=1 postgres <<EOF || exit 1
SELECT pg_reload_conf();
ALTER ROLE postgres PASSWORD 'postgres';
-- The expected output of install was made with the databases of a previous run
CREATE DATABASE regression_1;
CREATE DATABASE regression_2;
CREATE DATABASE regression TEMPLATE=template0 ENCODING='UTF8' LC_COLLATE='C' LC_CTYPE='C';
ALTER DATABASE regression SET lc_messages TO 'C';
ALTER DATABASE regression SET lc_monetary TO 'C';
ALTER DATABASE regression SET lc_numeric TO 'C';
ALTER DATABASE regression SET lc_time TO 'C';
ALTER DATABASE regression SET bytea_output TO 'hex';
ALTER DATABASE regression SET timezone_abbreviations TO 'Default';
EOF

# The expected output is written for the development versions of E-Maj and
# Distributed E-Maj, which report their version as <devel>. Install the
# extension scripts as version "devel" too, with only the version strings
# changed.
emajsql=$(ls "$PGDG_CHECK_INSTDIR"/share/emaj/emaj--[0-9]*.sql | grep -v -- '--.*--' | sort -V | tail -n 1)
emajver=${emajsql##*/emaj--}
emajver=${emajver%.sql}
sed -e "s/'$emajver'/'<devel>'/" -e "s/'E-Maj $emajver'/'E-Maj <devel>'/" \
	"$emajsql" >"$PGDG_CHECK_INSTDIR/share/emaj/emaj--devel.sql"
sed -e "s/'$PGDG_DIST_EMAJ_VERSION'/'<devel>'/" \
	-e "s/'dist_emaj $PGDG_DIST_EMAJ_VERSION'/'dist_emaj <devel>'/" \
	"$PGDG_CHECK_INSTDIR/share/dist_emaj/dist_emaj--$PGDG_DIST_EMAJ_VERSION.sql" \
	>"$PGDG_CHECK_INSTDIR/share/dist_emaj/dist_emaj--devel.sql"
testdir=$PGDG_CHECK_DIR/dist_emaj_test
mkdir -p "$testdir/results"
cp -pr test/sql "$testdir/sql"
cp -pr "test/$PGVER/expected" "$testdir/expected"
sed -i "s/VERSION '$PGDG_DIST_EMAJ_VERSION'/VERSION 'devel'/" "$testdir/sql/install.sql"

# The purge of misc keeps the events of the last second, and its expected
# output needs the marks that it sets before to be older than that.
sed -i '/^-- Set a 1 second delay/i \\\! sleep 2' "$testdir/sql/misc.sql" "$testdir/expected/misc.out"

# The standard test scenario of tools/regress.sh
tests="install setup create_drop start_stop rollback misc viewer adm check cleanup"

# The tests run the clients as $DIST_EMAJ_DIR/client/*.pl, and
# $DIST_EMAJ_DIR/tools/check_code.pl, which reads sql/dist_emaj--devel.sql in
# the current directory. The clients run with the libpq of the OS first:
# DBD::Pg is built against it, and the libpq of an older PGDG PostgreSQL,
# which ld.so.conf.d puts first, may lack symbols it needs. The package is
# noarch, so %{_libdir} of the build is not the one of the OS.
libdir=$(rpm --eval '%{_libdir}')
DIST_EMAJ_DIR=$PGDG_CHECK_DIR/dist_emaj_dir
mkdir -p "$DIST_EMAJ_DIR/client" "$DIST_EMAJ_DIR/sql"
ln -s "$srcdir/tools" "$DIST_EMAJ_DIR/tools"
cp -p "$PGDG_CHECK_INSTDIR/share/dist_emaj/dist_emaj--devel.sql" "$DIST_EMAJ_DIR/sql/"
for c in "$srcdir"/client/*.pl; do
	printf '#!/bin/sh\nLD_LIBRARY_PATH=%s exec /usr/bin/perl -w %s "$@"\n' \
		"$libdir" "$c" >"$DIST_EMAJ_DIR/client/${c##*/}"
	chmod 755 "$DIST_EMAJ_DIR/client/${c##*/}"
done
export PGVER DIST_EMAJ_DIR
rm -rf "/tmp/emaj_$PGVER"

failed=0
unset LC_COLLATE LC_CTYPE LC_MONETARY LC_NUMERIC LC_TIME LANG LANGUAGE LC_ALL
cd "$DIST_EMAJ_DIR" || exit 1
for t in $tests; do
	PGOPTIONS="-c intervalstyle=postgres_verbose" LC_MESSAGES=C \
		PGTZ=PST8PDT PGDATESTYLE="Postgres, MDY" psql regression -X -q --echo-all \
		<"$testdir/sql/$t.sql" >"$testdir/results/$t.out" 2>&1
	# The clients print their version
	sed -i "s/ (version $PGDG_DIST_EMAJ_VERSION)/ (version <devel>)/" "$testdir/results/$t.out"
	# The output of misc has the libpq error of a failed dblink connection,
	# which depends on the authentication setup of upstream's test clusters.
	# Replace the error in both files, and compare them without the column
	# widths of the table it is in.
	diffopts=
	if [ "$t" = misc ]; then
		for f in "$testdir/expected/$t.out" "$testdir/results/$t.out"; do
			sed -i -E -e 's/(dblink connection failed \(SQLSTATE 08001) - .*\)\. *$/\1 - <connection error>)./' \
				-e 's/^-{100,}$/<separator>/' "$f"
		done
		diffopts=-b
	fi
	if diff -a $diffopts -C3 "$testdir/expected/$t.out" "$testdir/results/$t.out" >>"$testdir/regression.diffs"; then
		echo "test $t ... ok"
	else
		echo "test $t ... FAILED"
		failed=$((failed + 1))
	fi
done
cd "$srcdir" || exit 1
rm -rf "/tmp/emaj_$PGVER"

if [ $failed -ne 0 ]; then
	echo "$failed Distributed E-Maj regression tests failed:"
	cat "$testdir/regression.diffs"
	exit 1
fi

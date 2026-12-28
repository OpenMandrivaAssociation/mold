%define _empty_manifest_terminate_build 0
%global optflags %{optflags} -Wno-error -Wno-implicit-function-declaration

Summary: Modern Linker in Rust 
Name: mold
Version: 3.1.0
Release: 1
Group:   Development
License: MIT
URL:     https://github.com/rui314/mold
Source0: https://github.com/rui314/mold/archive/refs/tags/v%{version}/%{name}-%{version}.tar.gz
Source1: vendor.tar.xz

BuildRequires: rust-packaging
BuildRequires: pkgconfig(libxxhash)
BuildRequires: pkgconfig(openssl)
BuildRequires: pkgconfig(zlib)
BuildRequires: pkgconfig(libzstd)
#BuildRequires: pkgconfig(mimalloc)
 
%description
mold is a faster drop-in replacement for existing Unix linkers.
It is several times faster than LLVM lld linker, the second-fastest
open-source linker.
mold is created for increasing developer productivity by reducing
build time especially in rapid debug-edit-rebuild cycles.

%prep
%autosetup -p1 -a1

%build
# mold embeds the wrapper library dir at compile time (default
# /usr/local/lib) but Mandriva uses lib64.
export MOLD_LIBDIR=%{_libdir}
# use system zstd
export ZSTD_SYS_USE_PKG_CONFIG=1

mkdir -p .cargo

cat >> .cargo/config.toml << EOF
[source.crates-io]
replace-with = "vendored-sources"

[source."git+https://github.com/rui314/mimalloc_rust?rev=3979460494f1cd1e7f936cb8e10f41e927c9f698"]
git = "https://github.com/rui314/mimalloc_rust"
rev = "3979460494f1cd1e7f936cb8e10f41e927c9f698"
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "vendor"
EOF

cargo build --release --offline
### FIXME
# Disable system-allocator for now. It replaces the bundled mimalloc with the system version. Version 3.5.3 is required, whereas OMV currently uses version 2.X.
# so keep disabled for now, or update system mimalloc.
#--features system-allocator

%install
export MOLD_LIBDIR=%{_libdir}
# install-mold.sh hardcodes PREFIX/share/doc, not the distro docdir, so install
# the same layout by hand into the openSUSE paths.
install -D -m 0755 target/release/mold %{buildroot}%{_bindir}/mold
ln -sf mold %{buildroot}%{_bindir}/ld.mold
install -D -m 0755 target/release/mold-wrapper.so %{buildroot}%{_libdir}/mold/mold-wrapper.so
install -d %{buildroot}%{_libexecdir}/mold
ln -sf ../../bin/mold %{buildroot}%{_libexecdir}/mold/ld
install -D -m 0644 docs/mold.1 %{buildroot}%{_mandir}/man1/mold.1
ln -sf mold.1 %{buildroot}%{_mandir}/man1/ld.mold.1
install -D -m 0644 LICENSE %{buildroot}%{_docdir}/mold/LICENSE

%files
%{_bindir}/mold
%{_bindir}/ld.mold
%dir %{_libdir}/mold
%{_libexecdir}/mold/ld
%dir %{_libexecdir}/mold
%{_libdir}/mold/mold-wrapper.so
%{_mandir}/man1/mold.1*
%{_mandir}/man1/ld.mold.1*
%dir %{_docdir}/mold
%license %{_docdir}/mold/LICENSE

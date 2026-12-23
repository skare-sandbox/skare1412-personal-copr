# openbnet — open-source Battle.net launcher, early alpha.
# No upstream tags/releases yet; this packages a snapshot of master at the
# workspace version 0.1.0 (workspace Cargo.toml). The ~ snapshot in Version
# sorts before a final 0.1.0, so the first tagged release upgrades cleanly.
# Update procedure: bump commit/date to a new HEAD, rebuild.
# The build needs network access (cargo fetch --locked); submit with
# --enable-net, like scx-scheds-git.
# openbnet-webpane (shop pages inside the launcher) is NOT built: it needs
# WPE WebKit (wpewebkit-devel), which is not in the Fedora repos. The
# launcher detects the missing helper and opens the shop in the user's
# browser instead. The sign-in window (openbnet-webview, WebKitGTK) is built.

%global forgeurl https://github.com/GloriousEggroll/openbnet
%global version0 0.1.0
%global commit 487fb5a65e0916e9cc1d58187d8fe401516c044e
%global date 20261220
%forgemeta

Name:           openbnet
Version:        %{forgeversion -p}
Release:        %autorelease
Summary:        Open-source game launcher for Battle.net titles on Linux

License:        GPL-3.0-or-later
URL:            %{forgeurl}
Source0:        %{forgesource}

# Rust 1.92 is the minimum the GUI dependencies accept (rust-version in
# the workspace Cargo.toml).
BuildRequires:  cargo
BuildRequires:  rust >= 1.92
BuildRequires:  gcc
BuildRequires:  pkgconf-pkg-config
# Sign-in window (openbnet-webview)
BuildRequires:  gtk4-devel
BuildRequires:  webkitgtk6.0-devel
# openbnet-gamelogin.exe, the Windows helper that signs games in
BuildRequires:  rust-std-static-x86_64-pc-windows-gnu
BuildRequires:  mingw64-gcc
BuildRequires:  mingw64-winpthreads-static
BuildRequires:  desktop-file-utils

# python3 runs the embedded umu-launcher zipapp when /usr/bin/umu-run is
# absent (umu-launcher itself is not packaged in Fedora).
Requires:       python3

%description
openbnet is an open-source game launcher for Battle.net titles on Linux,
written in Rust. It talks to the public content-delivery protocols directly
and runs the Windows builds through umu-launcher and Proton, without the
official desktop app.

This is an early alpha snapshot: installing and updating games is new and
has had little testing, and products with a newer install manifest
(`scor`) cannot be installed yet.

The shop's pages open in the user's web browser: the openbnet-webpane
helper is not built because WPE WebKit is not available in the Fedora
repos.

%prep
%forgeautosetup -p1

%build
export CARGO_HOME=%{_builddir}/.cargo
cargo fetch --locked
# Workspace minus openbnet-webpane (needs WPE WebKit, not in Fedora) and
# its xkbcommon-sys stub: openbattlenet plus the openbnet-webview and
# openbnet-voice helpers (openbnet-gamelogin builds as a stub on Linux).
cargo build --release --frozen --workspace \
    --exclude openbnet-webpane --exclude xkbcommon-sys
# The Windows helper that hands a Battle.net login to a game; without it
# games still start and show their own login screen.
export CARGO_TARGET_X86_64_PC_WINDOWS_GNU_LINKER=x86_64-w64-mingw32-gcc
cargo build --release --frozen -p openbnet-gamelogin --target x86_64-pc-windows-gnu

%install
# The Linux programs must stay in the same directory (README); the launcher
# also finds helpers one directory up, in ../libexec/openbnet, or on PATH.
install -Dm755 target/release/openbattlenet    %{buildroot}%{_bindir}/openbattlenet
install -Dm755 target/release/openbnet-webview %{buildroot}%{_bindir}/openbnet-webview
install -Dm755 target/release/openbnet-voice   %{buildroot}%{_bindir}/openbnet-voice
# ../libexec/openbnet relative to %{_bindir}/openbattlenet (README).
install -Dm755 target/x86_64-pc-windows-gnu/release/openbnet-gamelogin.exe \
    %{buildroot}%{_libexecdir}/openbnet/openbnet-gamelogin.exe
install -Dm644 crates/openbnet/assets/openbattlenet.desktop \
    %{buildroot}%{_datadir}/applications/openbattlenet.desktop
install -Dm644 crates/openbnet/assets/openbattlenet.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/openbattlenet.svg

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/openbattlenet.desktop

%files
%license COPYING
%doc README.md NOTICE
%{_bindir}/openbattlenet
%{_bindir}/openbnet-webview
%{_bindir}/openbnet-voice
%{_libexecdir}/openbnet/
%{_datadir}/applications/openbattlenet.desktop
%{_datadir}/icons/hicolor/scalable/apps/openbattlenet.svg

%changelog
%autochangelog

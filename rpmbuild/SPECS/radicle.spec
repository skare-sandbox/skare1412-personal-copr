# radicle — repackaged from the official upstream binary tarball
# (statically linked musl build; the same artifact the
# https://radicle.dev/install script downloads and signature-verifies).
# Update procedure: bump Version, refresh the sha256 comment, rebuild.

# Prebuilt stripped static binaries — nothing to debug-extract.
%global debug_package %{nil}

Name:           radicle
Version:        1.10.3
Release:        1%{?dist}
Summary:        Peer-to-peer code collaboration stack (rad CLI, radicle-node, git-remote-rad)

License:        MIT OR Apache-2.0
URL:            https://radicle.dev
Source0:        https://files.radicle.dev/releases/%{version}/radicle-%{version}-x86_64-unknown-linux-musl.tar.xz
# sha256(Source0) = 3d78e3ffc17f9e6eca7fcd3acc439f2252060532eb457cf17f2747fed4cc6751
# The binary tarball ships no license texts; these are taken from the
# source mirror (radicle-dev/heartwood), pinned to master commit 4802e2b.
Source1:        https://raw.githubusercontent.com/radicle-dev/heartwood/4802e2b/LICENSE-MIT
Source2:        https://raw.githubusercontent.com/radicle-dev/heartwood/4802e2b/LICENSE-APACHE

BuildArch:      x86_64

# Binaries are statically linked, so there are no ELF library
# dependencies; these are the runtime tools Radicle needs
# (git >= 2.34, OpenSSH >= 9.1 with ssh-agent for `rad auth`).
Requires:       git
Requires:       openssh-clients

%description
Radicle is a secure, decentralized peer-to-peer alternative to code
forges such as GitHub and GitLab, built on Git. This package repackages
the official upstream binary release so it can be installed and updated
with dnf instead of the curl|sh install script. It provides the `rad`
command-line interface, the `radicle-node` daemon and the
`git-remote-rad` Git remote helper, plus their man pages.

Get started by creating your Radicle key pair with `rad auth`.

%prep
%setup -q -n radicle-%{version}-x86_64-unknown-linux-musl

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{_bindir} \
         %{buildroot}%{_mandir}/man1 \
         %{buildroot}%{_licensedir}/%{name}
install -m 0755 bin/rad bin/radicle-node bin/git-remote-rad %{buildroot}%{_bindir}/
install -m 0644 man/man1/*.1 %{buildroot}%{_mandir}/man1/
install -m 0644 %{SOURCE1} %{SOURCE2} %{buildroot}%{_licensedir}/%{name}/

%files
%license %{_licensedir}/%{name}/LICENSE-MIT
%license %{_licensedir}/%{name}/LICENSE-APACHE
%{_bindir}/rad
%{_bindir}/radicle-node
%{_bindir}/git-remote-rad
%{_mandir}/man1/rad.1*
%{_mandir}/man1/rad-id.1*
%{_mandir}/man1/rad-patch.1*
%{_mandir}/man1/radicle-node.1*
%{_mandir}/man1/git-remote-rad.1*

%changelog
* Wed Dec 23 2026 Noel Knubel - 1.10.3-1
- Initial repack of the official upstream binary tarball for COPR.

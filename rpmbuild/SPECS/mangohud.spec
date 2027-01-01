# mangohud — Vulkan/OpenGL overlay for FPS, temperatures, CPU/GPU load
# (upstream: https://github.com/flightlessmango/MangoHud). Fedora repos
# carry 0.8.3~rc1; this COPR tracks the upstream prereleases.
#
# Source0 is upstream's own release "Source" asset: the tag tree with all
# meson subprojects (imgui, implot, spdlog, Vulkan-Headers, vkroots, ...)
# vendored, so a single Source0 suffices and the build needs no network.
# The `~` in Version maps the tag v0.8.5-rc2 to Fedora prerelease sorting
# (0.8.5~rc2 sorts below the 0.8.5 final but above 0.8.4), the same
# convention Fedora itself uses for 0.8.3~rc1.
# Update procedure: bump Version, refresh the sha256 comment, rebuild.

%global tarball_version %%(echo %{version} | tr '~' '-')
# Upstream tagged v0.8.5-rc2 without bumping the embedded version strings:
# the Source asset still extracts to MangoHud-v0.8.5-rc1/ and meson.build
# reports 'v0.8.5-rc1' (asset content verified identical to the rc2 tag),
# so the built binaries also identify as v0.8.5-rc1. Point %%autosetup at
# the directory the asset actually contains until upstream re-tags.
%global src_dir MangoHud-v0.8.5-rc1

Name:           mangohud
Version:        0.8.5~rc2
Release:        4%{?dist}
Summary:        Vulkan and OpenGL overlay for monitoring FPS, temperatures, CPU/GPU load

License:        MIT
URL:            https://github.com/flightlessmango/MangoHud
Source0:        %{url}/releases/download/v%{tarball_version}/MangoHud-v%{tarball_version}-Source.tar.xz
# sha256(Source0) = fb499588d1fd1c2f1beaeb364668d91c55348394d101d9c1200a27248db180de

BuildRequires:  meson >= 1.7.0
BuildRequires:  ninja-build
BuildRequires:  gcc-c++
BuildRequires:  libstdc++-static
BuildRequires:  pkgconf-pkg-config
BuildRequires:  python3-mako
BuildRequires:  git-core
BuildRequires:  glslang
# gperf is required by the bundled basu subproject (new in 0.8.5-rc2,
# used for mangohud-next's IPC) to generate its perfect-hash tables
BuildRequires:  gperf
# spdlog is bundled (vendored in Source0): 0.8.5 includes
# spdlog/fmt/bundled/format.h, which system spdlog (external fmt) lacks.
BuildRequires:  pkgconfig(glfw3)
BuildRequires:  pkgconfig(xi)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-protocols)
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(gl)
BuildRequires:  pkgconfig(wayland-egl)
BuildRequires:  pkgconfig(wayland-egl-backend)
BuildRequires:  pkgconfig(yaml-cpp)
BuildRequires:  pkgconfig(libsystemd)
BuildRequires:  vulkan-loader-devel

Requires:       hicolor-icon-theme
Requires:       vulkan-loader%{?_isa}

Recommends:     (mangohud(x86-32) if glibc(x86-32))

Suggests:       %{name}-mangoplot
Suggests:       goverlay

Provides:       bundled(imgui) = 1.92.5
Provides:       bundled(spdlog) = 1.14.1
Provides:       bundled(vulkan-headers) = 1.4.346
Provides:       bundled(basu) = 0.2.1

%description
A Vulkan and OpenGL overlay for monitoring FPS, temperatures, CPU/GPU load
and more.

%package        mangoplot
Summary:        Local visualization "mangoplot" for %{name}
BuildArch:      noarch

Requires:       %{name} = %{version}-%{release}
Requires:       python3-matplotlib
Requires:       python3-numpy

%description    mangoplot
Local visualization "mangoplot" for %{name}.

%prep
%autosetup -n %{src_dir}

%build
# Fedora's %%meson passes --auto-features=enabled, which turns basu's
# auto-default 'audit' feature into a hard libaudit requirement; disable
# it (mangohud-next already does the same for libcap) so the statically
# linked basu does not pull in audit-libs
%meson \
    -Dmangoapp=true \
    -Dmangohudctl=true \
    -Dinclude_doc=true \
    -Dwith_wayland=enabled \
    -Dwith_xnvctrl=disabled \
    -Dtests=disabled \
    -Dbasu:audit=disabled
%meson_build

%install
%meson_install

# ERROR: ambiguous python shebang
sed -i "s@#!/usr/bin/env python@#!/usr/bin/python3@" \
    %{buildroot}%{_bindir}/mangoplot

# dev files of the bundled vkroots subproject are not for system-wide use
rm -f %{buildroot}%{_includedir}/vkroots.h \
      %{buildroot}%{_libdir}/pkgconfig/vkroots.pc

# The bundled basu subproject (new in 0.8.5-rc2, statically linked into
# mangohud-next) installs its own tool, headers, static lib and pkgconfig
# file; upstream's basu.wrap references a basu-no-install.patch for this
# that the vendored Source asset ships unapplied. None of these are for
# system-wide use, so drop them like the vkroots dev files above.
rm -rf %{buildroot}%{_includedir}/basu
rm -f %{buildroot}%{_bindir}/basuctl \
      %{buildroot}%{_libdir}/libbasu.a \
      %{buildroot}%{_libdir}/pkgconfig/basu.pc

%files
%license LICENSE
%doc README.md
%{_bindir}/mangohud
%{_bindir}/mangohud-next
%{_bindir}/mangoapp
%{_bindir}/mangohudctl
%{_bindir}/mangohud-server
%{_libdir}/%{name}/
%{_datadir}/vulkan/implicit_layer.d/*Mango*.json
%{_datadir}/icons/hicolor/scalable/*/*.svg
%{_metainfodir}/*.metainfo.xml
%{_mandir}/man1/mangohud.1*
%{_mandir}/man1/mangoapp.1*
%{_docdir}/%{name}/MangoHud.conf.example
%{_docdir}/%{name}/presets.conf.example
%{_datadir}/systemd/user/mangohud-server.service
%{_datadir}/dbus-1/services/io.mangohud.socket.service

%files mangoplot
%{_bindir}/mangoplot

%changelog
* Mon Dec 28 2026 Noel Knubel - 0.8.5~rc2-4
- Remove the files the bundled basu subproject installs into the
  buildroot (basuctl, basu headers, libbasu.a, basu.pc); basu is only
  statically linked into mangohud-next and none of them are for
  system-wide use. Fixes the 'Installed (but unpackaged) file(s) found'
  COPR failure
* Mon Dec 28 2026 Noel Knubel - 0.8.5~rc2-3
- Disable basu's libaudit support (-Dbasu:audit=disabled): Fedora's
  %%meson passes --auto-features=enabled, which turned basu's auto
  'audit' feature into a hard requirement and failed the COPR build
  with 'Dependency "audit" not found'
* Mon Dec 28 2026 Noel Knubel - 0.8.5~rc2-2
- Add missing BuildRequires: gperf, required by the bundled basu
  subproject (new in rc2, used for mangohud-next's IPC); fixes the
  COPR build failure "Program 'gperf' not found or not executable"
* Mon Dec 28 2026 Noel Knubel - 0.8.5~rc2-1
- Update to the upstream v0.8.5-rc2 prerelease. Upstream tagged rc2
  without bumping the embedded version strings, so the Source asset
  still extracts to MangoHud-v0.8.5-rc1/ (%%prep adjusted accordingly)
  and the built binaries report v0.8.5-rc1. Bundled imgui 1.91.6 ->
  1.92.5, implot 0.16 -> 0.17; new bundled basu 0.2.1 (mangohud-next
  IPC).
* Fri Nov 27 2026 Noel Knubel - 0.8.5~rc1-1
- Initial package for COPR, built from the upstream v0.8.5-rc1 prerelease
  (Fedora repos carry 0.8.3~rc1). Source0 is the release's own Source
  asset with all meson subprojects vendored.

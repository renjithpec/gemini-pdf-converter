# replit.nix
{ pkgs }: {
  deps = [
    # Add all the system libraries needed for Playwright's browser
    pkgs.chromium
    pkgs.nss
    pkgs.nspr
    pkgs.fontconfig
    pkgs.freetype
    pkgs.dbus
    pkgs.at-spi2-core
    pkgs.libxkbcommon
  ];
}
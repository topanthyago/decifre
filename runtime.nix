{ pkgs ? import <nixpkgs> {} }:
pkgs.symlinkJoin {
  name = "decifre-runtime";
  paths = [
    (pkgs.python3.withPackages (ps: [ ps.numpy ps.tkinter ps.python-rtmidi ]))
    pkgs.xdotool
    pkgs.wtype
  ];
}

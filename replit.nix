{ pkgs }: {
    deps = [
        pkgs.nix-index
        pkgs.toybox
        pkgs.htop
        pkgs.python39
        pkgs.busybox
        pkgs.stdenv.cc.cc.lib
        pkgs.glib
        pkgs.xorg.libX11
    ];
    env = {
        PYTHON_LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath [
            # Needed for pandas / numpy
            pkgs.stdenv.cc.cc.lib
            pkgs.zlib
            pkgs.zbar
            pkgs.libGL
            # Needed for pygame
            pkgs.glib
            # Needed for matplotlib
            pkgs.xorg.libX11
        ];
        PYTHONBIN = "${pkgs.python39}/bin/python3.9";
        LANG = "en_US.UTF-8";
    };
}
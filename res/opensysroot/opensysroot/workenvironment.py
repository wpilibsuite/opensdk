import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Optional
from .enums.arch import Arch
from .enums.distro import Distro
from .enums.release import Release

TO_DELETE = [
    "etc",
    "var",
    "bin",
    "sbin",
    "usr/bin",
    "usr/sbin",
    "usr/share",
    "usr/lib/{tuple}/audit",
    "usr/lib/{tuple}/ldscripts",
    "usr/lib/{tuple}/perl",
    "usr/lib/{tuple}/perl-base",
    "usr/lib/{tuple}/pkgconfig",
    "usr/lib/bfd-plugins",
    "usr/lib/compat-ld",
    "usr/lib/gold-ld",
    "usr/lib/{tuple}/dri",
    "usr/libexec"
]

SYSTEMCORE_TO_DELETE = [
    "lib",
    "lib64",
    "usr/lib64",
    "usr/build",
    "usr/build-1",
    "usr/cgi-bin",
    "usr/error",
    "usr/htdocs",
    "usr/include/absl",
    "usr/include/apriltag",
    "usr/include/apr-1",
    "usr/include/bfd.h",
    "usr/include/blkid",
    "usr/include/bluetooth",
    "usr/include/boost",
    "usr/include/cairo",
    "usr/include/curses.h",
    "usr/include/datalog",
    "usr/include/dbus-1.0",
    "usr/include/eigen3",
    "usr/include/e2p",
    "usr/include/elf.h",
    "usr/include/elfutils",
    "usr/include/ext2fs",
    "usr/include/flatbuffers",
    "usr/include/flatcc",
    "usr/include/fmt",
    "usr/include/fontconfig",
    "usr/include/form.h",
    "usr/include/freetype2",
    "usr/include/fribidi",
    "usr/include/gelf.h",
    "usr/include/gio-unix-2.0",
    "usr/include/glib-2.0",
    "usr/include/gnutls",
    "usr/include/gobject-introspection-1.0",
    "usr/include/google",
    "usr/include/gstreamer-1.0",
    "usr/include/hailo",
    "usr/include/harfbuzz",
    "usr/include/jq.h",
    "usr/include/json-c",
    "usr/include/libcamera",
    "usr/include/libdvbv5",
    "usr/include/libelf.h",
    "usr/include/libfdisk",
    "usr/include/libiptc",
    "usr/include/libmount",
    "usr/include/libnl3",
    "usr/include/libpisp",
    "usr/include/libpng16",
    "usr/include/librealsense2",
    "usr/include/librtmp",
    "usr/include/libsmartcols",
    "usr/include/libtracefs",
    "usr/include/libtasn1.h",
    "usr/include/libusb-1.0",
    "usr/include/libwebsockets",
    "usr/include/libwebsockets.h",
    "usr/include/lzma",
    "usr/include/nice",
    "usr/include/nlohmann",
    "usr/include/ntcore",
    "usr/include/onnxruntime",
    "usr/include/opencv4",
    "usr/include/openssl",
    "usr/include/opus",
    "usr/include/panel.h",
    "usr/include/pango-1.0",
    "usr/include/parted",
    "usr/include/pci",
    "usr/include/pixman-1",
    "usr/include/pseudoPins.h",
    "usr/include/readline",
    "usr/include/spdlog",
    "usr/include/srtp2",
    "usr/include/ssl",
    "usr/include/stun",
    "usr/include/telemetry",
    "usr/include/tensorflow",
    "usr/include/traceevent",
    "usr/include/tunables",
    "usr/include/turbojpeg.h",
    "usr/include/upb",
    "usr/include/upb_generator",
    "usr/include/uv",
    "usr/include/uv.h",
    "usr/include/ZXing",
    "usr/include/wpiExtensions.h", # WiringPi
    "usr/include/wpinet",
    "usr/include/wpiutil",
    "usr/lib/avahi",
    "usr/lib/apriltag",
    "usr/lib/apr-util-1",
    "usr/lib/binfmt.d",
    "usr/lib/cmake",
    "usr/lib/credstore",
    "usr/lib/dbus-1.0",
    "usr/lib/environment.d/99-environment.conf",
    "usr/lib/gio",
    "usr/lib/girepository-1.0",
    "usr/lib/glib-2.0",
    "usr/lib/gobject-introspection",
    "usr/lib/gstreamer-1.0",
    "usr/lib/libdatalog.so",
    "usr/lib/libeight_bit_int_gemm.so",
    "usr/lib/libfarmhash.so",
    "usr/lib/libfw.a",
    "usr/lib/libhef_proto.a",
    "usr/lib/libntcore.so",
    "usr/lib/libprofiler_proto.a",
    "usr/lib/librsutils.a",
    "usr/lib/libscheduler_mon_proto.a",
    "usr/lib/libtelemetry.so",
    "usr/lib/libtunables.so",
    "usr/lib/libupb.a",
    "usr/lib/libwpinet.so",
    "usr/lib/libwpiutil.so",
    "usr/lib/libXNNPACK.so",
    "usr/lib/modprobe.d",
    "usr/lib/modules-load.d",
    "usr/lib/pam.d",
    "usr/lib/pkgconfig",
    "usr/lib/rpm",
    "usr/lib/security",
    "usr/lib/sysctl.d",
    "usr/lib/systemd",
    "usr/lib/sysusers.d",
    "usr/lib/terminfo",
    "usr/lib/tmpfiles.d",
    "usr/lib/udev",
    "usr/local",
    "usr/modules",
]

SYSTEMCORE_GLOBS_TO_DELETE = [
    "usr/include/archive*",
    "usr/include/expat*",
    "usr/include/ffi*",
    "usr/include/gmp*",
    "usr/include/libutf8*", # upb dep
    "usr/include/libv4l1*",
    "usr/include/ncurses*",
    "usr/include/pcre*",
    "usr/include/python*",
    "usr/include/seccomp*",
    "usr/include/sqlite*",
    "usr/include/utf8*", # upb dep
    "usr/include/wiring*",
    "usr/include/x264*",
    "usr/include/x265*",
    "usr/include/xf86drm*",
    "usr/include/xtables*",
    "usr/include/zip*",
    "usr/lib/cmake/Boost*",
    "usr/lib/cmake/boost*",
    "usr/lib/libabsl*",
    "usr/lib/libapriltag*",
    "usr/lib/libapr*",
    "usr/lib/libarchive*",
    "usr/lib/libasm*",
    "usr/lib/libasound*",
    "usr/lib/libatopology*",
    "usr/lib/libavahi*",
    "usr/lib/libbfd*",
    "usr/lib/libblkid*",
    "usr/lib/libbluetooth*",
    "usr/lib/libbz2*",
    "usr/lib/libcairo*",
    "usr/lib/libcamera*",
    "usr/lib/libcom_err*",
    "usr/lib/libcpu*",
    "usr/lib/libcrypt*",
    "usr/lib/libdatachannel*",
    "usr/lib/libdbus*",
    "usr/lib/libdvbv5*",
    "usr/lib/libdw*",
    "usr/lib/libe2p*",
    "usr/lib/libEGL*",
    "usr/lib/libelf*",
    "usr/lib/libevdev*",
    "usr/lib/libexpat*",
    "usr/lib/libext2fs*",
    "usr/lib/libfdisk*",
    "usr/lib/libffi*",
    "usr/lib/libfft2d*",
    "usr/lib/libflat*", # flatbuffers
    "usr/lib/libfmt*",
    "usr/lib/libfont*",
    "usr/lib/libform*",
    "usr/lib/libfreetype*",
    "usr/lib/libfribidi*",
    "usr/lib/libgallium*",
    "usr/lib/libgio*",
    "usr/lib/libgirepository*",
    "usr/lib/libglib*",
    "usr/lib/libgmodule*",
    "usr/lib/libgmp*",
    "usr/lib/libgnutls*",
    "usr/lib/libgobject*",
    "usr/lib/libgpiod*",
    "usr/lib/libgudev*",
    "usr/lib/libgst*",
    "usr/lib/libgthread*",
    "usr/lib/libhailort*",
    "usr/lib/libharfbuzz*",
    "usr/lib/libhistory*",
    "usr/lib/libhogweed*",
    "usr/lib/libi2c*",
    "usr/lib/libip4tc*",
    "usr/lib/libip6tc*",
    "usr/lib/libjpeg*",
    "usr/lib/libjq*",
    "usr/lib/libjson-c*",
    "usr/lib/libkmod*",
    "usr/lib/liblastlog2*",
    "usr/lib/liblzma*",
    "usr/lib/libmenu*",
    "usr/lib/libmodbus*",
    "usr/lib/libmount*",
    "usr/lib/libncurses*",
    "usr/lib/libnettle*",
    "usr/lib/libnice*",
    "usr/lib/libnl*",
    "usr/lib/libnuma*",
    "usr/lib/libonnxruntime*",
    "usr/lib/libopcodes*",
    "usr/lib/libopencv*",
    "usr/lib/libopkg*",
    "usr/lib/libopus*",
    "usr/lib/libpam*",
    "usr/lib/libpanel*",
    "usr/lib/libpango*",
    "usr/lib/libparted*",
    "usr/lib/libpci*",
    "usr/lib/libpcre*",
    "usr/lib/libpisp*",
    "usr/lib/libpixman*",
    "usr/lib/libpng*",
    "usr/lib/libpopt*",
    "usr/lib/libprotobuf*",
    "usr/lib/libprotoc*",
    "usr/lib/libpsx*",
    "usr/lib/libpython*",
    "usr/lib/libreadline*",
    "usr/lib/librealsense*",
    "usr/lib/librtmp*",
    "usr/lib/libseccomp*",
    "usr/lib/libsmartcols*",
    "usr/lib/libsocketcan*",
    "usr/lib/libspdlog*",
    "usr/lib/libsqlite*",
    "usr/lib/libsrtp2*",
    "usr/lib/libss*",
    "usr/lib/libtasn1*",
    "usr/lib/libtensorflow*",
    "usr/lib/libtraceevent*",
    "usr/lib/libtracefs*",
    "usr/lib/libturbojpeg*",
    "usr/lib/libudev*",
    "usr/lib/libunistring*",
    "usr/lib/libusb*",
    "usr/lib/libutf8*", # upb dep
    "usr/lib/libutil*",
    "usr/lib/libuuid*",
    "usr/lib/libuv*",
    "usr/lib/libv4l*",
    "usr/lib/libwebsockets*",
    "usr/lib/libwiringPi*",
    "usr/lib/libx264*", 
    "usr/lib/libx265*", 
    "usr/lib/libxtables*",
    "usr/lib/libyaml*",
    "usr/lib/libzip*",
    "usr/lib/libZXing*",
    "usr/lib/python*",
]

SYSTEMCORE_TO_RENAME = [
    "usr/include/c++/{ver}",
    "usr/lib/gcc/{tuple}/{ver}",
]

class WorkEnvironment:
    base: Path
    sysroot: Path
    downloads: Path

    def __init__(self, distro: Distro, arch: Arch, release: Release, workdir: Path, print_dest_sysroot: bool):
        self.arch = arch
        self.distro = distro
        self.base = Path(workdir, str(distro), str(release), str(arch))
        self.sysroot = Path(self.base, "sysroot")
        self.downloads = Path(self.base, "downloads")

        if print_dest_sysroot:
            print(self.sysroot.resolve())
            exit(0)

        if self.sysroot.exists():
            shutil.rmtree(self.sysroot)

        self.sysroot.mkdir(parents=True, exist_ok=True)
        self.downloads.mkdir(parents=True, exist_ok=True)

    def extract(self):
        for file in self.downloads.iterdir():
            if self.distro is Distro.SYSTEMCORE:
                subprocess.call(["tar", "--strip-components=3", "-xf", str(file.absolute()), "systemcorebeta-aarch64-toolchain/aarch64-buildroot-linux-gnu/sysroot"], cwd=self.sysroot)
                subprocess.call(["tar", "--strip-components=2", "-C", "usr", "-xf", str(file.absolute()), "systemcorebeta-aarch64-toolchain/aarch64-buildroot-linux-gnu/include"], cwd=self.sysroot)
                path = "usr/lib/gcc/aarch64-linux-gnu/{}".format(self.get_gcc_ver())
                (self.sysroot / path).mkdir(parents=True, exist_ok=True)
                subprocess.call(["tar", "--strip-components=4", "-C", "usr/lib/gcc/aarch64-linux-gnu", "-xf", str(file.absolute()), "systemcorebeta-aarch64-toolchain/lib/gcc/aarch64-buildroot-linux-gnu"], cwd=self.sysroot)
                subprocess.call(["tar", "--strip-components=3", "-C", path, "-xf", str(file.absolute()), "systemcorebeta-aarch64-toolchain/aarch64-buildroot-linux-gnu/lib64"], cwd=self.sysroot)
                continue
            subprocess.call(["dpkg", "-x", str(file), str(self.sysroot)])

    def clean(self):
        self._delete(TO_DELETE)
        if self.distro is Distro.SYSTEMCORE:
            self._major_only(SYSTEMCORE_TO_RENAME)
            self._delete(SYSTEMCORE_TO_DELETE)
            for glob in SYSTEMCORE_GLOBS_TO_DELETE:
                for file in self.sysroot.glob(glob):
                    self._delete_path(file)
        self._symlink()

    def _major_only(self, paths):
        ver = self.get_gcc_ver()
        ver_major = ver.split(".")[0]
        tuple = self.get_orig_tuple()
        for dir in paths:
            oldname = dir.format(ver=ver, tuple=tuple)
            newname = dir.format(ver=ver_major, tuple=tuple)
            oldname = Path(self.sysroot, oldname)
            newname = Path(self.sysroot, newname)
            shutil.move(oldname, newname)

    def _delete_path(self, path: Path):
            if path.is_symlink():
                path.unlink()
            elif path.exists():
                if path.is_file():
                    path.unlink()
                else:
                    shutil.rmtree(path)

    def _delete(self, paths):
        tuple = self.get_orig_tuple()
        for subpath in paths:
            self._delete_path(Path(self.sysroot, subpath.format(tuple=tuple)))


    def _symlink(self):
        for file in self.sysroot.glob("**/*"):
            if not file.is_symlink():
                continue
            if "usr/bin" in str(file):
                continue
            resolved = Path(os.readlink(file))
            if resolved.is_absolute():
                resolved = Path("{}/{}".format(self.sysroot, resolved))
            else:
                resolved = Path(
                    "{}/{}".format(file.parent.absolute(), resolved))
            resolved = resolved.resolve()
            file.unlink()
            if resolved.is_dir():
                shutil.copytree(resolved, file)
            elif resolved.exists():
                shutil.copy2(resolved, file)

    def get_orig_tuple(self):
        if self.arch is Arch.ARM64:
            return "aarch64-linux-gnu"
        if self.arch is Arch.AMD64:
            return "x86_64-linux-gnu"
        raise RuntimeError("Unknown System")

    def get_gcc_ver(self):
        assert self.distro is Distro.SYSTEMCORE, "GCC check only works on Systemcore"
        cxx_headers = Path(self.sysroot, "usr/include/c++")
        assert cxx_headers.is_dir()
        children = list(cxx_headers.iterdir())
        assert len(children) == 1
        return os.path.basename(children[0])

# Third-party components

SaveOrbit uses Python, Qt for Python (PySide6/Shiboken6), pygame-ce/SDL, PyYAML,
vdf and the official Ludusavi CLI/catalog. These components retain their own
licenses and copyrights; SaveOrbit's MIT license does not replace them.

- Ludusavi 0.31.0: https://github.com/mtkennerly/ludusavi — MIT; the official
  legal bundle includes its dependency notices in LUDUSAVI-LICENSES.txt.
- Ludusavi manifest: https://github.com/mtkennerly/ludusavi-manifest — see
  its upstream license and contributing notices.
- Qt for Python 6.8.3: LGPLv3/GPLv3/commercial as provided by upstream.
  https://www.qt.io/licensing/open-source-lgpl-obligations
  https://code.qt.io/cgit/pyside/pyside-setup.git/?h=v6.8.3
- Qt 6.8.3: https://code.qt.io/cgit/qt/qt5.git/?h=v6.8.3
- pygame-ce 2.5.6 / SDL: https://github.com/pygame-community/pygame-ce
- PyYAML: https://github.com/yaml/pyyaml
- vdf: https://github.com/ValvePython/vdf
- Python: https://www.python.org/psf/license/
- PyInstaller: https://pyinstaller.org/ — GPL with an exception for generated bundles.

The release preserves available wheel license files in licenses/ and the dynamic
Qt libraries in _internal/. Users may replace compatible LGPL libraries and
modify/rebuild SaveOrbit, including for debugging such changes. No restriction
on reverse engineering for those purposes is imposed. Build instructions and
dependency pins are in the repository. No proprietary game artwork is included.

The graphical installer uses the official AppImage type-2 runtime (MIT notice
in APPIMAGE-RUNTIME-LICENSE.txt). Runtime source and build instructions:
https://github.com/AppImage/type2-runtime/tree/fedfad51acc2860b2916a1eef32ba4a500ff31ef
The build verifies pinned SHA-256 digests and the runtime's upstream GPG signature.
The AppImage runtime bundles FUSE; it does not require a separate libfuse2 package.

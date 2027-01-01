#!/bin/bash
# Installs Blender (official bpy package) and the helper libraries. Safe to run again.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
# Software OpenGL/Vulkan, so EEVEE and Workbench run without a graphics card.
if ! ldconfig -p | grep -q libEGL.so.1 || [ ! -d /usr/share/vulkan/icd.d ]; then
  (apt-get update -qq || true) && apt-get install -y -qq libegl1 libgl1 libgl1-mesa-dri mesa-vulkan-drivers libvulkan1 >/dev/null
fi
[ -x /opt/blender/bin/python ] || python3.13 -m venv /opt/blender
/opt/blender/bin/pip install -q --disable-pip-version-check \
  bpy==5.3.1 opencv-python-headless pillow scipy trimesh yt-dlp
install -m 755 "$here/blender" /usr/local/bin/blender
blender --version

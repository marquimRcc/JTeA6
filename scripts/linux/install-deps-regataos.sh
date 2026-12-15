#!/usr/bin/env bash
set -euo pipefail

# Dependências de compilação e runtime para lobomfz/VIctory-xmem no RegataOS / openSUSE
sudo zypper install -y \
  glslang-devel \
  clang \
  lld \
  llvm \
  mingw64-cross-gcc \
  mingw64-cross-gcc-c++ \
  flex \
  bison \
  wine \
  wine-devel \
  libdrm-devel \
  libxshmfence-devel \
  wayland-protocols-devel

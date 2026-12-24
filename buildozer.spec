[app]
title = Ayam Bakar
package.name = ayambakar
package.domain = org.ayambakar
source.dir = .
source.include_exts = py,png,jpg,json
version = 1.0
requirements = python3,kivy
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True

android.skip_update = False
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1

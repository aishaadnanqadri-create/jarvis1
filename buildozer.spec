[app]
# (str) Title of your application
title = JARVIS
# (str) Package name
package.name = jarvis
# (str) Package domain (needed for android)
package.domain = org.jarvis.app
# (str) Source code where the main.py live
source.dir = .
source.include_exts = py,png,jpg,kv,txt,md,json,xml,ttf
# (str) Application versioning
version = 1.0.0
# (str) Supported orientation
orientation = portrait
# (list) Permissions
android.permissions = INTERNET, RECORD_AUDIO, WAKE_LOCK, VIBRATE
# (str) Supported architectures
android.arch = armeabi-v7a, arm64-v8a
# (list) Application requirements
requirements = python3,kivy,requests,plyer,speechrecognition,pytz
# (str) Android entry point file
android.entrypoint = org.kivy.android.PythonActivity
# (str) Presplash image
# presplash.filename = %(source.dir)s/data/presplash.png

[buildozer]
log_level = 2
warn_on_root = 0
build_dir = .buildozer

[appx]

[desktop]

[android]
# (bool) Android add adb command when using android.adb_path
android.adb_path = /path/to/adb

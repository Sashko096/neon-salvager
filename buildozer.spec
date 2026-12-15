[app]
title = NEON SALVAGER
package.name = neonsalvager
package.domain = org.openai.demo
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy
orientation = landscape
fullscreen = 1
android.permissions =
android.api = _handled_by_buildozer
android.minapi = 23
android.archs = arm64-v8a
android.allow_backup = True
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
